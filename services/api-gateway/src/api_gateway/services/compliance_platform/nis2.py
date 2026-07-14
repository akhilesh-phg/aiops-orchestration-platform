"""NIS2 Directive readiness — risk management, incident reporting, supply chain security."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.compliance_platform import ComplianceControl, ComplianceFrameworkMapping
from api_gateway.models.eu_ai_act import ComplianceCase

SEEDS_DIR = Path(__file__).resolve().parents[4] / "seeds"
NIS2_SEED = SEEDS_DIR / "nis2.yaml"
READINESS_DOC = (
    Path(__file__).resolve().parents[6] / "docs" / "compliance" / "nis2" / "readiness.md"
)

NIS2_SLA_STAGES = {
    "early_warning": timedelta(hours=24),
    "notification": timedelta(hours=72),
    "final_report": timedelta(days=30),
}


class Nis2ReadinessService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def seed_controls(self) -> int:
        if not NIS2_SEED.exists():
            return 0
        data = yaml.safe_load(NIS2_SEED.read_text()) or {}
        count = 0
        for item in data.get("controls", []):
            key = item["control_key"]
            result = await self._session.execute(
                select(ComplianceControl).where(ComplianceControl.control_key == key)
            )
            control = result.scalar_one_or_none()
            if not control:
                control = ComplianceControl(
                    control_key=key,
                    title=item["title"],
                    description=item["description"],
                    owner_role=item.get("owner_role", "compliance"),
                    implementation_status=item.get("implementation_status", "implemented"),
                )
                self._session.add(control)
                await self._session.flush()
                count += 1
            for fw in item.get("frameworks", []):
                exists = await self._session.execute(
                    select(ComplianceFrameworkMapping).where(
                        ComplianceFrameworkMapping.control_id == control.id,
                        ComplianceFrameworkMapping.framework == fw["framework"],
                        ComplianceFrameworkMapping.framework_reference == fw["reference"],
                    )
                )
                if not exists.scalar_one_or_none():
                    self._session.add(
                        ComplianceFrameworkMapping(
                            control_id=control.id,
                            framework=fw["framework"],
                            framework_reference=fw["reference"],
                        )
                    )
        return count

    async def get_readiness(self) -> dict[str, Any]:
        controls = await self._list_nis2_controls()
        categories = {
            "risk_management": [],
            "incident_reporting": [],
            "supply_chain_security": [],
            "management_accountability": [],
        }
        for ctrl in controls:
            key = ctrl["control_key"]
            if "incident" in key:
                categories["incident_reporting"].append(ctrl)
            elif "supply_chain" in key:
                categories["supply_chain_security"].append(ctrl)
            elif "management" in key:
                categories["management_accountability"].append(ctrl)
            else:
                categories["risk_management"].append(ctrl)
        return {
            "framework": "nis2",
            "categories": categories,
            "category_coverage": {cat: len(items) > 0 for cat, items in categories.items()},
            "all_controls_mapped": all(len(items) > 0 for items in categories.values()),
            "incident_sla_stages": list(NIS2_SLA_STAGES.keys()),
            "supply_chain": self.supply_chain_checklist_static(),
            "readiness_doc": str(READINESS_DOC),
        }

    async def _list_nis2_controls(self) -> list[dict[str, Any]]:
        result = await self._session.execute(
            select(ComplianceControl, ComplianceFrameworkMapping)
            .join(
                ComplianceFrameworkMapping,
                ComplianceFrameworkMapping.control_id == ComplianceControl.id,
            )
            .where(ComplianceFrameworkMapping.framework == "nis2")
            .order_by(ComplianceControl.control_key)
        )
        seen: set[str] = set()
        items: list[dict[str, Any]] = []
        for control, mapping in result.all():
            if control.control_key in seen:
                continue
            seen.add(control.control_key)
            items.append(
                {
                    "control_key": control.control_key,
                    "title": control.title,
                    "implementation_status": control.implementation_status,
                    "reference": mapping.framework_reference,
                }
            )
        return items

    async def open_significant_incident(self, data: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(UTC)
        stages = []
        for stage, delta in NIS2_SLA_STAGES.items():
            due = now + delta
            stages.append(
                {
                    "stage": stage,
                    "sla_due": due.isoformat(),
                    "status": "pending",
                    "draft": self._draft_for_stage(stage, data),
                }
            )
        case = ComplianceCase(
            case_type="nis2_incident",
            tenant_id=data.get("tenant_id", "default"),
            subject_id=data.get("incident_id", data["title"]),
            status="open",
            sla_due=now + NIS2_SLA_STAGES["early_warning"],
            payload={
                "title": data["title"],
                "description": data["description"],
                "severity": data.get("severity", "significant"),
                "stages": stages,
                "supply_chain_impact": data.get("supply_chain_impact", False),
            },
        )
        self._session.add(case)
        await self._session.flush()
        return {
            "case_id": str(case.id),
            "case_type": "nis2_incident",
            "stages": stages,
            "next_action": stages[0],
        }

    async def get_incident_status(self, case_id: str) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(ComplianceCase).where(ComplianceCase.id == UUID(case_id))
        )
        case = result.scalar_one_or_none()
        if not case:
            raise KeyError(f"NIS2 case not found: {case_id}")
        payload = case.payload or {}
        now = datetime.now(UTC)
        stages = payload.get("stages", [])
        for stage in stages:
            due = datetime.fromisoformat(stage["sla_due"])
            if stage["status"] == "pending" and now > due:
                stage["status"] = "overdue"
        return {
            "case_id": str(case.id),
            "status": case.status,
            "title": payload.get("title"),
            "stages": stages,
        }

    async def complete_stage(
        self, case_id: str, *, stage: str, submitted_by: str
    ) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(ComplianceCase).where(ComplianceCase.id == UUID(case_id))
        )
        case = result.scalar_one_or_none()
        if not case:
            raise KeyError(f"NIS2 case not found: {case_id}")
        payload = case.payload or {}
        stages = payload.get("stages", [])
        found = False
        for item in stages:
            if item["stage"] == stage:
                item["status"] = "submitted"
                item["submitted_by"] = submitted_by
                item["submitted_at"] = datetime.now(UTC).isoformat()
                found = True
                break
        if not found:
            raise ValueError(f"Unknown stage: {stage}")
        case.payload = {**payload, "stages": stages}
        pending = [s for s in stages if s["status"] == "pending"]
        if pending:
            case.sla_due = datetime.fromisoformat(pending[0]["sla_due"])
        else:
            case.status = "closed"
            case.closed_at = datetime.now(UTC)
        return await self.get_incident_status(case_id)

    def supply_chain_checklist(self) -> dict[str, Any]:
        return self.supply_chain_checklist_static()

    @staticmethod
    def supply_chain_checklist_static() -> dict[str, Any]:
        checklist_path = (
            Path(__file__).resolve().parents[6]
            / "docs"
            / "compliance"
            / "nis2"
            / "supply-chain-checklist.md"
        )
        content = (
            checklist_path.read_text()
            if checklist_path.exists()
            else "NIS2 supply chain security checklist"
        )
        return {"checklist": content, "items_count": content.count("- [")}

    @staticmethod
    def _draft_for_stage(stage: str, data: dict[str, Any]) -> str:
        title = data["title"]
        description = data["description"]
        if stage == "early_warning":
            return (
                f"NIS2 Early Warning (24h)\n"
                f"Incident: {title}\n"
                f"Summary: {description[:500]}\n"
                f"Initial assessment: significant incident under NIS2 Art. 23"
            )
        if stage == "notification":
            return (
                f"NIS2 Incident Notification (72h)\n"
                f"Incident: {title}\n"
                f"Impact: {description}\n"
                f"Cross-border impact: {data.get('cross_border', 'under assessment')}"
            )
        return (
            f"NIS2 Final Report (1 month)\n"
            f"Incident: {title}\n"
            f"Root cause analysis: pending\n"
            f"Remediation measures: pending\n"
            f"Lessons learned: pending"
        )
