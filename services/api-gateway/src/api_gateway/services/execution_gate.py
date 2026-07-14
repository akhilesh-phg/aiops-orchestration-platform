"""Pre-execution gate combining kill switch, risk classification, and OPA prohibitions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aiops_orchestrator import AgentMode
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from api_gateway.services.eu_ai_act import EUAIActComplianceService
from api_gateway.services.kill_switch import KillSwitchService
from api_gateway.services.opa import OPAService
from api_gateway.services.risk_classifier_service import RiskClassifierService


@dataclass
class ExecutionGateResult:
    allowed: bool
    reason: str | None = None
    force_supervised: bool = False
    effective_mode: AgentMode | None = None


class ExecutionGate:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._risk = RiskClassifierService(session)
        self._kill = KillSwitchService(session)
        self._eu = EUAIActComplianceService(session)
        self._opa = OPAService()

    async def check(
        self,
        agent: Agent,
        task_input: dict[str, Any],
        *,
        user_roles: list[str] | None = None,
        user_id: str = "system",
    ) -> ExecutionGateResult:
        tenant_id = agent.tenant_id or "default"
        agent_id = str(agent.id)
        environment = agent.environment or "staging"

        blocked, kill_reason = await self._kill.is_blocked(
            agent_id=agent_id,
            environment=environment,
        )
        if blocked:
            return ExecutionGateResult(allowed=False, reason=f"Kill switch active: {kill_reason}")

        if await self._eu.deployment_blocked_by_fria(agent_id):
            return ExecutionGateResult(
                allowed=False,
                reason="Deployment blocked until FRIA is signed off (Article 27)",
            )

        intent_tags = list(task_input.get("intent_tags") or [])
        if agent.config:
            intent_tags.extend(agent.config.get("intent_tags") or [])

        classification = await self._risk.check(
            tenant_id=tenant_id,
            agent_id=agent_id,
            environment=environment,
            agent_type=agent.agent_type,
            intent_tags=intent_tags,
        )
        if not classification.allowed:
            return ExecutionGateResult(
                allowed=False,
                reason=classification.justification,
            )

        prohibited, opa_reason = await self._opa.check_eu_ai_act_prohibitions(
            agent_type=agent.agent_type,
            action_type=task_input.get("action_type", "execute"),
            intent_tags=intent_tags,
            target_resource=task_input.get("target"),
        )
        if prohibited:
            return ExecutionGateResult(allowed=False, reason=opa_reason)

        mode = AgentMode(agent.mode)
        if classification.force_supervised and mode == AgentMode.AUTONOMOUS:
            return ExecutionGateResult(
                allowed=True,
                force_supervised=True,
                effective_mode=AgentMode.SUPERVISED,
            )

        return ExecutionGateResult(allowed=True, effective_mode=mode)
