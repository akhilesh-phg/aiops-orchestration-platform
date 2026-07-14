"""Human-in-the-loop approval engine."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from uuid import UUID

from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from aiops_shared.compliance import SeparationOfDutiesChecker
from aiops_orchestrator import AgentMode, TaskStatus
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent, AgentTask
from api_gateway.services.activity import ActivityService
from api_gateway.services.agent_runtime import AgentRuntimeService
from api_gateway.services.audit import AuditService

logger = logging.getLogger(__name__)


class ApprovalEngine:
    """Manages the human approval queue for agent actions."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._runtime = AgentRuntimeService(session)
        self._audit = AuditService(session)
        self._activity = ActivityService(session)

    async def list_pending(self, *, limit: int = 50, offset: int = 0) -> list[AgentTask]:
        result = await self._session.execute(
            select(AgentTask)
            .where(AgentTask.requires_approval.is_(True))
            .where(AgentTask.status == TaskStatus.AWAITING_APPROVAL)
            .order_by(AgentTask.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_pending_task(self, task_id: UUID) -> AgentTask | None:
        result = await self._session.execute(
            select(AgentTask).where(
                AgentTask.id == task_id,
                AgentTask.requires_approval.is_(True),
            )
        )
        return result.scalar_one_or_none()

    async def approve(
        self,
        task_id: UUID,
        *,
        approved_by: str,
        session_id: str | None = None,
        ip_address: str | None = None,
    ) -> AgentTask:
        task = await self.get_pending_task(task_id)
        if not task:
            raise ValueError("Approval task not found or already resolved")

        agent = await self._runtime.get_agent(task.agent_id)
        if not agent:
            raise ValueError("Agent not found")

        requester_id = (task.input or {}).get("requested_by", task.input.get("actor_id", ""))
        sod = SeparationOfDutiesChecker()
        violation = sod.check_approval(
            requester_id=str(requester_id),
            approver_id=approved_by,
        )
        if violation:
            raise ValueError(f"Separation of duties violation: {violation.message}")

        task = await self._runtime.approve_task(task, agent, approved_by=approved_by)

        await self._audit.record(
            AuditEventCreate(
                actor_type=ActorType.USER,
                actor_id=approved_by,
                action="approval.granted",
                resource_type="agent_task",
                resource_id=str(task_id),
                outcome=AuditOutcome.SUCCESS,
                metadata={"agent_id": str(agent.id), "agent_type": agent.agent_type},
                confidence_score=task.confidence_score,
                session_id=session_id,
                ip_address=ip_address,
            )
        )

        await self._activity.publish(
            event_type="approval.granted",
            title=f"Approval granted for {agent.name}",
            actor_type="user",
            actor_id=approved_by,
            agent_id=agent.id,
            task_id=task.id,
        )
        return task

    async def reject(
        self,
        task_id: UUID,
        *,
        rejected_by: str,
        reason: str | None = None,
        session_id: str | None = None,
        ip_address: str | None = None,
    ) -> AgentTask:
        task = await self.get_pending_task(task_id)
        if not task:
            raise ValueError("Approval task not found or already resolved")

        agent_result = await self._session.execute(select(Agent).where(Agent.id == task.agent_id))
        agent = agent_result.scalar_one_or_none()

        task.status = TaskStatus.REJECTED
        task.requires_approval = False
        task.approved_by = rejected_by
        task.approved_at = datetime.now(UTC)
        task.completed_at = datetime.now(UTC)
        task.error = reason or "Rejected by human reviewer"
        if agent:
            agent.status = "idle"

        await self._audit.record(
            AuditEventCreate(
                actor_type=ActorType.USER,
                actor_id=rejected_by,
                action="approval.rejected",
                resource_type="agent_task",
                resource_id=str(task_id),
                outcome=AuditOutcome.DENIED,
                metadata={"reason": reason, "agent_id": str(task.agent_id)},
                confidence_score=task.confidence_score,
                session_id=session_id,
                ip_address=ip_address,
            )
        )

        await self._activity.publish(
            event_type="approval.rejected",
            title=f"Approval rejected for task {task_id}",
            actor_type="user",
            actor_id=rejected_by,
            severity="warning",
            agent_id=task.agent_id,
            task_id=task.id,
            metadata={"reason": reason},
        )
        await self._session.flush()
        return task
