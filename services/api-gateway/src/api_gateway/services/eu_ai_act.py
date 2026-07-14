"""EU AI Act compliance workflows — FRIA, AI literacy, dashboard aggregation."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.audit import AuditLogEntry
from api_gateway.models.eu_ai_act import AILiteracyCompletion, ComplianceCase
from api_gateway.schemas.eu_ai_act import EUAIActDashboardResponse
from api_gateway.services.audit import AuditService
from api_gateway.services.kill_switch import KillSwitchService
from api_gateway.services.risk_classifier_service import RiskClassifierService


class EUAIActComplianceService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)

    async def record_literacy_completion(
        self, user_id: str, *, score: float | None = None
    ) -> AILiteracyCompletion:
        valid_until = datetime.now(UTC) + timedelta(days=365)
        row = AILiteracyCompletion(
            user_id=user_id,
            score=score,
            valid_until=valid_until,
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def get_literacy_status(self, user_id: str) -> dict:
        result = await self._session.execute(
            select(AILiteracyCompletion)
            .where(AILiteracyCompletion.user_id == user_id)
            .order_by(AILiteracyCompletion.completed_at.desc())
            .limit(1)
        )
        row = result.scalar_one_or_none()
        if not row:
            return {"user_id": user_id, "completed": False}
        completed = row.valid_until is None or row.valid_until > datetime.now(UTC)
        return {
            "user_id": user_id,
            "completed": completed,
            "completed_at": row.completed_at,
            "score": row.score,
            "valid_until": row.valid_until,
        }

    async def literacy_completion_rate(self) -> float:
        total_result = await self._session.execute(
            select(func.count()).select_from(AILiteracyCompletion)
        )
        total = total_result.scalar() or 0
        if total == 0:
            return 0.0
        valid_result = await self._session.execute(
            select(func.count())
            .select_from(AILiteracyCompletion)
            .where(
                (AILiteracyCompletion.valid_until.is_(None))
                | (AILiteracyCompletion.valid_until > datetime.now(UTC))
            )
        )
        valid = valid_result.scalar() or 0
        return round(100.0 * valid / max(total, 1), 1)

    async def create_fria(
        self,
        *,
        tenant_id: str,
        subject_id: str,
        payload: dict | None = None,
        sla_days: int = 30,
    ) -> ComplianceCase:
        sla_due = datetime.now(UTC) + timedelta(days=sla_days)
        row = ComplianceCase(
            case_type="fria",
            tenant_id=tenant_id,
            subject_id=subject_id,
            status="open",
            sla_due=sla_due,
            payload=payload or {},
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def open_fria_for_high_risk(
        self,
        *,
        tenant_id: str,
        agent_id: str,
        environment: str,
        justification: str,
        annex_iii_category: str | None,
    ) -> ComplianceCase | None:
        existing = await self._session.execute(
            select(ComplianceCase).where(
                ComplianceCase.case_type == "fria",
                ComplianceCase.subject_id == agent_id,
                ComplianceCase.status.in_(("open", "in_progress", "awaiting_subject")),
            )
        )
        if existing.scalar_one_or_none():
            return None
        return await self.create_fria(
            tenant_id=tenant_id,
            subject_id=agent_id,
            payload={
                "agent_id": agent_id,
                "environment": environment,
                "justification": justification,
                "annex_iii_category": annex_iii_category,
                "fundamental_rights_checklist": [
                    "dignity",
                    "privacy",
                    "non_discrimination",
                    "freedom_of_expression",
                ],
                "mitigation_measures": [],
            },
        )

    async def list_fria_cases(self, status: str | None = None) -> list[ComplianceCase]:
        query = select(ComplianceCase).where(ComplianceCase.case_type == "fria")
        if status:
            query = query.where(ComplianceCase.status == status)
        result = await self._session.execute(query.order_by(ComplianceCase.opened_at.desc()))
        return list(result.scalars().all())

    async def get_fria(self, case_id: UUID) -> ComplianceCase | None:
        result = await self._session.execute(
            select(ComplianceCase).where(
                ComplianceCase.id == case_id,
                ComplianceCase.case_type == "fria",
            )
        )
        return result.scalar_one_or_none()

    async def sign_off_fria(self, case_id: UUID, *, signed_by: str) -> ComplianceCase:
        case = await self.get_fria(case_id)
        if not case:
            raise ValueError("FRIA case not found")
        case.status = "completed"
        case.closed_at = datetime.now(UTC)
        decisions = list(case.decisions or [])
        decisions.append(
            {"action": "signed_off", "by": signed_by, "at": datetime.now(UTC).isoformat()}
        )
        case.decisions = decisions
        await self._session.flush()
        await self._audit.record(
            AuditEventCreate(
                actor_type=ActorType.USER,
                actor_id=signed_by,
                action=AuditEventType.EU_AI_ACT_FRIA_SIGNED_OFF,
                resource_type="compliance_case",
                resource_id=str(case_id),
                outcome=AuditOutcome.SUCCESS,
                metadata={"case_type": "fria"},
            )
        )
        return case

    async def deployment_blocked_by_fria(self, agent_id: str) -> bool:
        result = await self._session.execute(
            select(ComplianceCase).where(
                ComplianceCase.case_type == "fria",
                ComplianceCase.subject_id == agent_id,
                ComplianceCase.status.in_(("open", "in_progress")),
            )
        )
        return result.scalar_one_or_none() is not None

    async def get_dashboard(self, tenant_id: str = "default") -> EUAIActDashboardResponse:
        from api_gateway.schemas.eu_ai_act import ClassificationResponse, KillSwitchResponse

        risk_svc = RiskClassifierService(self._session)
        kill_svc = KillSwitchService(self._session)

        classifications = await risk_svc.list_classifications(tenant_id)
        fria_cases = await self.list_fria_cases()
        open_fria = sum(1 for c in fria_cases if c.status in ("open", "in_progress"))
        done_fria = sum(1 for c in fria_cases if c.status == "completed")
        active_switches = await kill_svc.list_active()

        since = datetime.now(UTC) - timedelta(days=30)
        oversight_result = await self._session.execute(
            select(AuditLogEntry)
            .where(
                AuditLogEntry.action.in_(
                    (
                        AuditEventType.EU_AI_ACT_OVERSIGHT_INTERVENTION,
                        "approval.granted",
                        "approval.rejected",
                        AuditEventType.EU_AI_ACT_KILL_SWITCH_TRIGGERED,
                    )
                ),
                AuditLogEntry.timestamp >= since,
            )
            .order_by(AuditLogEntry.timestamp.desc())
            .limit(20)
        )
        interventions = [
            {
                "id": str(e.id),
                "action": e.action,
                "actor_id": e.actor_id,
                "timestamp": e.timestamp.isoformat(),
                "resource_id": e.resource_id,
            }
            for e in oversight_result.scalars().all()
        ]

        disclosure_count_result = await self._session.execute(
            select(func.count())
            .select_from(AuditLogEntry)
            .where(
                AuditLogEntry.action == AuditEventType.EU_AI_ACT_TRANSPARENCY_DISCLOSURE,
                AuditLogEntry.timestamp >= since,
            )
        )
        disclosure_count = disclosure_count_result.scalar() or 0

        return EUAIActDashboardResponse(
            risk_classifications=[
                ClassificationResponse.model_validate(c) for c in classifications
            ],
            fria_open_count=open_fria,
            fria_completed_count=done_fria,
            literacy_completion_pct=await self.literacy_completion_rate(),
            kill_switch_active=len(active_switches) > 0,
            active_kill_switches=[KillSwitchResponse.model_validate(s) for s in active_switches],
            recent_oversight_interventions=interventions,
            recent_transparency_disclosures=disclosure_count,
        )
