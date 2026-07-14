"""Agent runtime integration — wraps LangGraph orchestrator with persistence and audit."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from aiops_orchestrator import AgentMode, AgentRuntimeEngine, TaskStatus
from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent, AgentTask
from api_gateway.services.activity import ActivityService
from api_gateway.services.audit import AuditService
from api_gateway.services.execution_gate import ExecutionGate
from api_gateway.services.knowledge_graph import get_knowledge_graph_service
from api_gateway.services.risk_classifier_service import RiskClassifierService

logger = logging.getLogger(__name__)


class AgentRuntimeService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._engine = AgentRuntimeEngine()
        self._activity = ActivityService(session)
        self._audit = AuditService(session)

    async def list_agents(self) -> list[Agent]:
        result = await self._session.execute(select(Agent).order_by(Agent.name))
        return list(result.scalars().all())

    async def list_tasks(
        self,
        agent_id: UUID | None = None,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AgentTask]:
        query = select(AgentTask).order_by(AgentTask.created_at.desc())
        if agent_id:
            query = query.where(AgentTask.agent_id == agent_id)
        query = query.offset(offset).limit(limit)
        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def get_agent(self, agent_id: UUID) -> Agent | None:
        result = await self._session.execute(select(Agent).where(Agent.id == agent_id))
        return result.scalar_one_or_none()

    async def update_agent(
        self,
        agent: Agent,
        *,
        mode: str | None = None,
        environment: str | None = None,
        config: dict[str, Any] | None = None,
        connector_ids: list[UUID] | None = None,
        actor_id: str = "system",
        session_id: str | None = None,
        ip_address: str | None = None,
    ) -> Agent:
        before = {
            "mode": agent.mode,
            "environment": agent.environment,
            "config": dict(agent.config or {}),
        }
        if mode is not None:
            agent.mode = mode
        if environment is not None:
            agent.environment = environment
        if config is not None:
            agent.config = {**(agent.config or {}), **config}
        if connector_ids is not None:
            agent.connector_ids = connector_ids
        agent.updated_at = datetime.now(UTC)

        await self._record_audit(
            actor_type=ActorType.USER,
            actor_id=actor_id,
            action="agent.config.updated",
            resource_type="agent",
            resource_id=str(agent.id),
            outcome=AuditOutcome.SUCCESS,
            metadata={"before": before, "after": {"mode": agent.mode, "environment": agent.environment}},
            session_id=session_id,
            ip_address=ip_address,
        )
        await self._activity.publish(
            event_type="agent.config.updated",
            title=f"Configuration updated for agent '{agent.name}'",
            actor_type="user",
            actor_id=actor_id,
            agent_id=agent.id,
        )
        await self._session.flush()
        return agent

    async def set_agent_status(
        self,
        agent: Agent,
        status: str,
        *,
        actor_id: str = "system",
        session_id: str | None = None,
        ip_address: str | None = None,
    ) -> Agent:
        previous = agent.status
        agent.status = status
        agent.updated_at = datetime.now(UTC)
        action = "agent.started" if status == "running" else "agent.stopped"
        await self._record_audit(
            actor_type=ActorType.USER,
            actor_id=actor_id,
            action=action,
            resource_type="agent",
            resource_id=str(agent.id),
            outcome=AuditOutcome.SUCCESS,
            metadata={"previous_status": previous, "status": status},
            session_id=session_id,
            ip_address=ip_address,
        )
        await self._activity.publish(
            event_type=action,
            title=f"Agent '{agent.name}' {status}",
            actor_type="user",
            actor_id=actor_id,
            agent_id=agent.id,
            metadata={"status": status},
        )
        await self._session.flush()
        return agent

    async def get_task(self, task_id: UUID) -> AgentTask | None:
        result = await self._session.execute(select(AgentTask).where(AgentTask.id == task_id))
        return result.scalar_one_or_none()

    async def create_agent(
        self,
        *,
        name: str,
        agent_type: str,
        mode: AgentMode = AgentMode.ADVISORY,
        environment: str = "staging",
        config: dict[str, Any] | None = None,
        connector_ids: list[UUID] | None = None,
    ) -> Agent:
        agent = Agent(
            name=name,
            agent_type=agent_type,
            mode=mode.value,
            environment=environment,
            config=config or {},
            connector_ids=connector_ids,
        )
        self._session.add(agent)
        await self._session.flush()

        await self._record_audit(
            actor_type=ActorType.SYSTEM,
            actor_id="api-gateway",
            action="agent.created",
            resource_type="agent",
            resource_id=str(agent.id),
            outcome=AuditOutcome.SUCCESS,
            metadata={"agent_type": agent_type, "mode": mode.value},
        )

        await self._activity.publish(
            event_type="agent.created",
            title=f"Agent '{name}' created",
            actor_type="system",
            actor_id="api-gateway",
            agent_id=agent.id,
            metadata={"agent_type": agent_type, "mode": mode.value},
        )
        risk_svc = RiskClassifierService(self._session)
        await risk_svc.ensure_default_for_agent(
            tenant_id=agent.tenant_id or "default",
            agent_id=agent.id,
            agent_type=agent_type,
            environment=environment,
        )
        return agent

    async def run_task(
        self,
        agent: Agent,
        task_input: dict[str, Any],
        *,
        actor_id: str = "system",
        approved: bool = False,
        session_id: str | None = None,
        ip_address: str | None = None,
        user_roles: list[str] | None = None,
    ) -> AgentTask:
        gate = ExecutionGate(self._session)
        gate_result = await gate.check(
            agent, task_input, user_roles=user_roles, user_id=actor_id
        )
        if not gate_result.allowed:
            task = AgentTask(
                agent_id=agent.id,
                status=TaskStatus.REJECTED,
                mode=agent.mode,
                input=task_input,
                error=gate_result.reason,
            )
            self._session.add(task)
            await self._session.flush()
            await self._record_audit(
                actor_type=ActorType.SYSTEM,
                actor_id="execution-gate",
                action=AuditEventType.EU_AI_ACT_OVERSIGHT_INTERVENTION,
                resource_type="agent_task",
                resource_id=str(task.id),
                outcome=AuditOutcome.DENIED,
                metadata={"reason": gate_result.reason},
                session_id=session_id,
                ip_address=ip_address,
            )
            return task

        mode = gate_result.effective_mode or AgentMode(agent.mode)
        task_input = {**task_input, "environment": agent.environment}

        task = AgentTask(
            agent_id=agent.id,
            status=TaskStatus.PENDING,
            mode=mode.value,
            input=task_input,
        )
        self._session.add(task)
        await self._session.flush()

        await self._record_audit(
            actor_type=ActorType.AGENT if actor_id == str(agent.id) else ActorType.USER,
            actor_id=actor_id,
            action="agent.task.started",
            resource_type="agent_task",
            resource_id=str(task.id),
            outcome=AuditOutcome.SUCCESS,
            metadata={"agent_type": agent.agent_type, "mode": mode.value},
            session_id=session_id,
            ip_address=ip_address,
        )

        agent.status = "running"
        result_state = await self._engine.run_task(
            agent_id=str(agent.id),
            agent_type=agent.agent_type,
            mode=mode,
            task_input=task_input,
            task_id=str(task.id),
            approved=approved,
        )

        task.status = result_state.get("status", TaskStatus.COMPLETED)
        task.confidence_score = result_state.get("confidence_score")
        task.recommendation = result_state.get("recommendation")
        task.result = result_state.get("result")
        task.error = result_state.get("error")
        task.requires_approval = result_state.get("requires_approval", False)

        if task.status in (TaskStatus.COMPLETED, TaskStatus.RECOMMENDING, TaskStatus.REJECTED):
            task.completed_at = datetime.now(UTC)
            agent.status = "idle"

        outcome = AuditOutcome.SUCCESS
        if task.status == TaskStatus.REJECTED:
            outcome = AuditOutcome.DENIED
        elif task.status == TaskStatus.AWAITING_APPROVAL:
            outcome = AuditOutcome.SUCCESS

        await self._record_audit(
            actor_type=ActorType.AGENT,
            actor_id=str(agent.id),
            action="agent.task.completed"
            if not task.requires_approval
            else "agent.task.pending_approval",
            resource_type="agent_task",
            resource_id=str(task.id),
            outcome=outcome,
            metadata={
                "status": task.status,
                "mode": mode.value,
                "requires_approval": task.requires_approval,
            },
            confidence_score=task.confidence_score,
            session_id=session_id,
            ip_address=ip_address,
        )

        await self._activity.publish(
            event_type="agent.task.completed" if not task.requires_approval else "agent.task.pending_approval",
            title=f"Agent '{agent.name}' task {task.status}",
            actor_type="agent",
            actor_id=str(agent.id),
            severity="info" if task.status != TaskStatus.REJECTED else "warning",
            agent_id=agent.id,
            task_id=task.id,
            metadata={
                "mode": mode.value,
                "confidence_score": task.confidence_score,
                "requires_approval": task.requires_approval,
            },
        )

        await self._update_knowledge_graph(agent, task, task_input)

        await self._session.flush()
        return task

    async def approve_task(
        self,
        task: AgentTask,
        agent: Agent,
        approved_by: str,
    ) -> AgentTask:
        if not task.requires_approval:
            return task

        state = {
            "task_id": str(task.id),
            "agent_id": str(agent.id),
            "agent_type": agent.agent_type,
            "mode": agent.mode,
            "plan": task.recommendation or {},
            "status": TaskStatus.AWAITING_APPROVAL,
        }
        result_state = await self._engine.resume_approved_task(state)

        task.status = result_state.get("status", TaskStatus.COMPLETED)
        task.result = result_state.get("result")
        task.approved_by = approved_by
        task.approved_at = datetime.now(UTC)
        task.requires_approval = False
        task.completed_at = datetime.now(UTC)
        agent.status = "idle"

        await self._record_audit(
            actor_type=ActorType.USER,
            actor_id=approved_by,
            action="agent.task.executed",
            resource_type="agent_task",
            resource_id=str(task.id),
            outcome=AuditOutcome.SUCCESS,
            metadata={"agent_id": str(agent.id)},
            confidence_score=task.confidence_score,
        )

        await self._activity.publish(
            event_type="agent.task.approved",
            title=f"Task approved and executed for agent '{agent.name}'",
            actor_type="user",
            actor_id=approved_by,
            agent_id=agent.id,
            task_id=task.id,
        )

        await self._update_knowledge_graph(agent, task, task.input or {})

        await self._session.flush()
        return task

    async def _update_knowledge_graph(
        self,
        agent: Agent,
        task: AgentTask,
        task_input: dict[str, Any],
    ) -> None:
        kg = get_knowledge_graph_service()
        if not kg.enabled:
            return
        service_name = (
            task_input.get("service")
            or task_input.get("repo")
            or task_input.get("target", "unknown")
        )
        if isinstance(service_name, str) and "/" in service_name:
            service_name = service_name.split("/")[-1]
        outcome = "success" if task.status in ("completed", "recommending") else task.status
        try:
            await kg.record_agent_action(
                agent_name=agent.name,
                agent_type=agent.agent_type,
                service=str(service_name),
                outcome=outcome,
                environment=agent.environment,
            )
            if agent.agent_type == "cicd":
                pipeline = task_input.get("workflow_id", "ci.yml")
                status = "success" if task.result and task.result.get("executed") else "failed"
                await kg.record_deployment(
                    service=str(service_name),
                    pipeline=str(pipeline),
                    status=status,
                    environment=agent.environment,
                )
            if agent.agent_type == "monitoring" and task_input.get("severity") in (
                "critical",
                "warning",
            ):
                await kg.record_incident(
                    title=task_input.get("title", f"Incident on {service_name}"),
                    service=str(service_name),
                    severity=task_input.get("severity", "warning"),
                    environment=agent.environment,
                )
        except Exception:
            logger.exception("Failed to update knowledge graph for task %s", task.id)

    async def _record_audit(
        self,
        *,
        actor_type: ActorType,
        actor_id: str,
        action: str,
        resource_type: str,
        resource_id: str,
        outcome: AuditOutcome,
        metadata: dict[str, Any] | None = None,
        confidence_score: float | None = None,
        session_id: str | None = None,
        ip_address: str | None = None,
    ) -> None:
        await self._audit.record(
            AuditEventCreate(
                actor_type=actor_type,
                actor_id=actor_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                outcome=outcome,
                metadata=metadata or {},
                confidence_score=confidence_score,
                session_id=session_id,
                ip_address=ip_address,
            )
        )
