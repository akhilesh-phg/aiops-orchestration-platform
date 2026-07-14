"""DORA readiness — ICT risk management, incident reporting, resilience testing, third-party risk."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.compliance_platform import ComplianceControl, ComplianceFrameworkMapping, Vendor

SEEDS_DIR = Path(__file__).resolve().parents[4] / "seeds"
DORA_SEED = SEEDS_DIR / "dora.yaml"
READINESS_DOC = (
    Path(__file__).resolve().parents[6] / "docs" / "compliance" / "dora" / "readiness.md"
)

DORA_CATEGORIES = [
    "ict_risk_management",
    "incident_reporting",
    "resilience_testing",
    "third_party_risk",
]


class DoraReadinessService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def seed_controls(self) -> int:
        if not DORA_SEED.exists():
            return 0
        data = yaml.safe_load(DORA_SEED.read_text()) or {}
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
                    evidence_collector_id=item.get("evidence_collector_id"),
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
                            notes=fw.get("notes"),
                        )
                    )
        return count

    async def get_readiness(self) -> dict[str, Any]:
        controls = await self._list_dora_controls()
        by_category: dict[str, list[dict[str, Any]]] = {c: [] for c in DORA_CATEGORIES}
        for ctrl in controls:
            category = self._category_for_control(ctrl["control_key"])
            by_category.setdefault(category, []).append(ctrl)
        overlap = [c for c in controls if "overlap" in c["control_key"]]
        return {
            "framework": "dora",
            "effective_date": "2025-01-17",
            "categories": by_category,
            "category_coverage": {
                cat: len(items) > 0 for cat, items in by_category.items()
            },
            "all_categories_mapped": all(by_category[c] for c in DORA_CATEGORIES),
            "eu_ai_act_overlap": overlap,
            "readiness_doc": str(READINESS_DOC),
        }

    async def export_ict_supplier_register(self) -> dict[str, Any]:
        result = await self._session.execute(
            select(Vendor).where(Vendor.status == "active").order_by(Vendor.name)
        )
        suppliers = []
        for v in result.scalars().all():
            meta = v.vendor_metadata or {}
            suppliers.append(
                {
                    "id": str(v.id),
                    "name": v.name,
                    "category": v.category,
                    "risk_tier": v.risk_tier,
                    "region": v.region,
                    "contract_type": v.contract_type,
                    "is_ict_supplier": meta.get("is_ict_supplier", v.category in ("cloud", "saas", "llm")),
                    "exit_strategy": meta.get(
                        "exit_strategy",
                        "Contract termination with 90-day data export window",
                    ),
                    "last_review_at": v.last_review_at.isoformat() if v.last_review_at else None,
                    "next_review_at": v.next_review_at.isoformat(),
                }
            )
        return {
            "exported_at": datetime.now(UTC).isoformat(),
            "register_type": "ict_supplier_register",
            "supplier_count": len(suppliers),
            "suppliers": suppliers,
        }

    async def schedule_tlpt(self, *, tenant_id: str = "default") -> dict[str, Any]:
        next_due = datetime.now(UTC) + timedelta(days=365 * 3)
        return {
            "tenant_id": tenant_id,
            "test_type": "TLPT",
            "frequency_years": 3,
            "next_due": next_due.isoformat(),
            "status": "scheduled",
        }

    async def _list_dora_controls(self) -> list[dict[str, Any]]:
        result = await self._session.execute(
            select(ComplianceControl, ComplianceFrameworkMapping)
            .join(
                ComplianceFrameworkMapping,
                ComplianceFrameworkMapping.control_id == ComplianceControl.id,
            )
            .where(ComplianceFrameworkMapping.framework == "dora")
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

    @staticmethod
    def _category_for_control(control_key: str) -> str:
        if "incident" in control_key:
            return "incident_reporting"
        if "tlpt" in control_key or "resilience" in control_key or "testing" in control_key:
            return "resilience_testing"
        if "third_party" in control_key or "supplier" in control_key or "vendor" in control_key:
            return "third_party_risk"
        return "ict_risk_management"
