"""SOX Segregation of Duties — matrix, conflict detection, attestation."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome

from api_gateway.models.compliance_platform import SodConflict, SodRule
from api_gateway.models.eu_ai_act import ComplianceCase
from api_gateway.services.audit import AuditService

# Default SoD rules: role x action conflicts
DEFAULT_SOD_RULES = [
    ("approver", "approve_change", "requester", "request_change", "high"),
    ("deployer", "deploy_prod", "developer", "commit_code", "high"),
    ("auditor", "sign_attestation", "operator", "execute_change", "critical"),
    ("finance_approver", "approve_invoice", "finance_creator", "create_invoice", "high"),
]


class SodCheckerService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)

    async def seed_default_rules(self) -> int:
        count = 0
        for role_a, action_a, role_b, action_b, severity in DEFAULT_SOD_RULES:
            exists = await self._session.execute(
                select(SodRule).where(
                    SodRule.role_a == role_a,
                    SodRule.action_a == action_a,
                    SodRule.role_b == role_b,
                    SodRule.action_b == action_b,
                )
            )
            if exists.scalar_one_or_none():
                continue
            self._session.add(
                SodRule(
                    role_a=role_a,
                    action_a=action_a,
                    role_b=role_b,
                    action_b=action_b,
                    severity=severity,
                )
            )
            count += 1
        await self._session.flush()
        return count

    async def list_rules(self) -> list[dict[str, Any]]:
        result = await self._session.execute(select(SodRule).where(SodRule.enabled.is_(True)))
        return [
            {
                "id": str(r.id),
                "role_a": r.role_a,
                "action_a": r.action_a,
                "role_b": r.role_b,
                "action_b": r.action_b,
                "severity": r.severity,
                "environment": r.environment,
                "agent_id": r.agent_id,
            }
            for r in result.scalars().all()
        ]

    async def detect_conflicts(
        self, *, user_roles: dict[str, list[str]], user_actions: dict[str, list[str]]
    ) -> list[dict[str, Any]]:
        """Evaluate user role assignments against SoD rules."""
        rules = await self.list_rules()
        conflicts: list[dict[str, Any]] = []
        for user_id, roles in user_roles.items():
            actions = user_actions.get(user_id, [])
            for rule in rules:
                has_a = rule["role_a"] in roles and rule["action_a"] in actions
                has_b = rule["role_b"] in roles and rule["action_b"] in actions
                if has_a and has_b:
                    conflict = await self._record_conflict(user_id, UUID(rule["id"]))
                    conflicts.append(conflict)
        return conflicts

    async def _record_conflict(self, user_id: str, rule_id: UUID) -> dict[str, Any]:
        row = SodConflict(user_id=user_id, rule_id=rule_id, status="open")
        self._session.add(row)
        await self._session.flush()
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.SOX_SOD_CONFLICT,
                actor_type=ActorType.SYSTEM,
                actor_id="sod-checker",
                resource_type="user",
                resource_id=user_id,
                outcome=AuditOutcome.FAILURE,
                metadata={"rule_id": str(rule_id)},
            )
        )
        return {"user_id": user_id, "rule_id": str(rule_id), "status": "open"}

    async def create_attestation_case(self, *, period: str) -> dict[str, Any]:
        case = ComplianceCase(
            case_type="sox_attestation",
            tenant_id="default",
            subject_id=period,
            status="open",
            sla_due=datetime.now(UTC),
            payload={"period": period, "type": "sod_quarterly"},
        )
        self._session.add(case)
        await self._session.flush()
        return {"case_id": str(case.id), "period": period}

    async def list_open_conflicts(self) -> list[dict[str, Any]]:
        result = await self._session.execute(
            select(SodConflict).where(SodConflict.status == "open")
        )
        return [
            {
                "id": str(c.id),
                "user_id": c.user_id,
                "rule_id": str(c.rule_id),
                "detected_at": c.detected_at.isoformat(),
            }
            for c in result.scalars().all()
        ]
