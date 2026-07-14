"""HHS Breach Notification Rule (45 CFR 164.400-414) workflow."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.eu_ai_act import ComplianceCase

BREACH_SLA_DAYS = 60
TEMPLATES_DIR = (
    Path(__file__).resolve().parents[6] / "docs" / "compliance" / "hipaa" / "breach-notification"
)


class HipaaBreachService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def open_breach_case(self, *, incident: dict[str, Any]) -> dict[str, Any]:
        sla_due = datetime.now(UTC) + timedelta(days=BREACH_SLA_DAYS)
        metadata = {
            "individuals_affected": incident.get("individuals_affected", 0),
            "phi_types": incident.get("phi_types", []),
            "discovery_date": incident.get("discovery_date", datetime.now(UTC).isoformat()),
        }
        case = ComplianceCase(
            case_type="hipaa_breach",
            tenant_id=incident.get("tenant_id", "default"),
            subject_id=incident.get("incident_id", "breach"),
            status="open",
            sla_due=sla_due,
            payload={
                "templates": self._template_paths(),
                "drafts": self._render_drafts(incident, metadata),
                **metadata,
            },
        )
        self._session.add(case)
        case.hipaa_breach_metadata = metadata
        await self._session.flush()
        return {
            "case_id": str(case.id),
            "sla_due": sla_due.isoformat(),
            "drafts": case.payload.get("drafts", {}),
            "ocr_workflow": "/docs/compliance/hipaa/breach-notification/ocr-submission.md",
        }

    def _template_paths(self) -> dict[str, str]:
        return {
            "individual": str(TEMPLATES_DIR / "individual.md.j2"),
            "hhs": str(TEMPLATES_DIR / "hhs.md.j2"),
            "media": str(TEMPLATES_DIR / "media.md.j2"),
        }

    def _render_drafts(self, incident: dict[str, Any], metadata: dict[str, Any]) -> dict[str, str]:
        title = incident.get("title", "PHI Security Incident")
        affected = metadata.get("individuals_affected", 0)
        return {
            "individual": (
                f"Notice of Breach of Unsecured Protected Health Information\n\n"
                f"Incident: {title}\n"
                f"Individuals potentially affected: {affected}\n"
                f"Discovery date: {metadata.get('discovery_date')}\n"
                f"You have the right to request a copy of your medical records."
            ),
            "hhs": (
                f"HHS OCR Breach Report\n"
                f"Covered Entity: AIOps Platform Customer\n"
                f"Incident: {title}\n"
                f"Individuals affected: {affected}\n"
                f"Types of PHI: {', '.join(metadata.get('phi_types', ['demographics']))}\n"
            ),
            "media": (
                f"Media Notice (≥500 individuals in state)\n"
                f"Incident: {title}\n"
                f"Contact: privacy@customer.example.com\n"
            ),
        }

    async def mark_hhs_notified(self, case_id: str) -> dict[str, Any]:
        from uuid import UUID

        from sqlalchemy import select

        result = await self._session.execute(
            select(ComplianceCase).where(ComplianceCase.id == UUID(case_id))
        )
        case = result.scalar_one_or_none()
        if not case:
            raise KeyError(f"Case not found: {case_id}")
        case.hhs_notified_at = datetime.now(UTC)  # type: ignore[attr-defined]
        return {"case_id": case_id, "hhs_notified_at": case.hhs_notified_at.isoformat()}
