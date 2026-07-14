"""SOX quarterly access certification campaigns."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.compliance_platform import AccessCampaign, AccessCertification


class AccessCampaignService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_quarterly_campaign(self, *, period: str | None = None) -> dict[str, Any]:
        now = datetime.now(UTC)
        if not period:
            quarter = (now.month - 1) // 3 + 1
            period = f"{now.year}-Q{quarter}"
        campaign = AccessCampaign(
            name=f"Access Certification {period}",
            period=period,
            status="active",
            due_at=now + timedelta(days=30),
        )
        self._session.add(campaign)
        await self._session.flush()
        return self._campaign_dict(campaign)

    async def assign_reviewer(
        self,
        *,
        campaign_id: UUID,
        reviewer_id: str,
        subject_user_id: str,
        role: str,
        environment: str = "prod",
    ) -> dict[str, Any]:
        cert = AccessCertification(
            campaign_id=campaign_id,
            reviewer_id=reviewer_id,
            subject_user_id=subject_user_id,
            role=role,
            environment=environment,
        )
        self._session.add(cert)
        await self._session.flush()
        return {"id": str(cert.id), "status": "pending"}

    async def sign_off(
        self,
        *,
        certification_id: UUID,
        decision: str,
        exception_reason: str | None = None,
    ) -> dict[str, Any]:
        result = await self._session.execute(
            select(AccessCertification).where(AccessCertification.id == certification_id)
        )
        cert = result.scalar_one_or_none()
        if not cert:
            raise KeyError(f"Certification not found: {certification_id}")
        cert.decision = decision
        cert.exception_reason = exception_reason
        cert.signed_at = datetime.now(UTC)
        return {"id": str(cert.id), "decision": decision, "signed_at": cert.signed_at.isoformat()}

    async def get_campaign_status(self, campaign_id: UUID) -> dict[str, Any]:
        total = await self._session.execute(
            select(func.count())
            .select_from(AccessCertification)
            .where(AccessCertification.campaign_id == campaign_id)
        )
        signed = await self._session.execute(
            select(func.count())
            .select_from(AccessCertification)
            .where(
                AccessCertification.campaign_id == campaign_id,
                AccessCertification.signed_at.isnot(None),
            )
        )
        t = total.scalar() or 0
        s = signed.scalar() or 0
        return {
            "campaign_id": str(campaign_id),
            "total": t,
            "signed": s,
            "completion_pct": round(100.0 * s / t, 1) if t else 100.0,
            "evidence_bundle": f"/api/v1/access-campaigns/{campaign_id}/export",
        }

    async def export_evidence_bundle(self, campaign_id: UUID) -> dict[str, Any]:
        result = await self._session.execute(
            select(AccessCertification).where(AccessCertification.campaign_id == campaign_id)
        )
        certs = [
            {
                "reviewer_id": c.reviewer_id,
                "subject_user_id": c.subject_user_id,
                "role": c.role,
                "environment": c.environment,
                "decision": c.decision,
                "exception_reason": c.exception_reason,
                "signed_at": c.signed_at.isoformat() if c.signed_at else None,
            }
            for c in result.scalars().all()
        ]
        return {"campaign_id": str(campaign_id), "certifications": certs, "format": "json"}

    def _campaign_dict(self, c: AccessCampaign) -> dict[str, Any]:
        return {
            "id": str(c.id),
            "name": c.name,
            "period": c.period,
            "status": c.status,
            "due_at": c.due_at.isoformat(),
        }
