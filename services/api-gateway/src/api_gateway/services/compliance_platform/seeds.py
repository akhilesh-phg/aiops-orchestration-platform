"""Idempotent seed upsert for controls, vendors, retention, and training modules."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.compliance_platform import (
    ComplianceControl,
    ComplianceFrameworkMapping,
    RetentionPolicyRow,
    TrainingModule,
    Vendor,
)

SEEDS_DIR = Path(__file__).resolve().parents[4] / "seeds"


async def seed_compliance_platform(session: AsyncSession) -> dict[str, int]:
    from api_gateway.services.compliance_platform.framework_seeds import seed_framework_mappings
    from api_gateway.services.compliance_platform.sod_checker import SodCheckerService

    counts = {"controls": 0, "vendors": 0, "retention": 0, "training": 0, "framework_mappings": 0}
    counts["controls"] = await _seed_controls(session)
    counts["controls"] += await _seed_controls(session, filename="framework_controls.yaml")
    counts["controls"] += await _seed_controls(session, filename="dora.yaml")
    counts["controls"] += await _seed_controls(session, filename="nis2.yaml")
    counts["vendors"] = await _seed_vendors(session)
    counts["retention"] = await _seed_retention(session)
    counts["training"] = await _seed_training(session)
    fw = await seed_framework_mappings(session)
    counts["framework_mappings"] = sum(fw.values())
    sod = SodCheckerService(session)
    counts["sod_rules"] = await sod.seed_default_rules()
    return counts


async def _seed_controls(session: AsyncSession, *, filename: str = "controls.yaml") -> int:
    path = SEEDS_DIR / filename
    if not path.exists():
        return 0
    data = yaml.safe_load(path.read_text()) or {}
    count = 0
    for item in data.get("controls", []):
        key = item["control_key"]
        result = await session.execute(
            select(ComplianceControl).where(ComplianceControl.control_key == key)
        )
        control = result.scalar_one_or_none()
        if not control:
            control = ComplianceControl(
                control_key=key,
                title=item["title"],
                description=item["description"],
                owner_role=item["owner_role"],
                implementation_status=item["implementation_status"],
                evidence_collector_id=item.get("evidence_collector_id"),
            )
            session.add(control)
            await session.flush()
            count += 1
        for fw in item.get("frameworks", []):
            exists = await session.execute(
                select(ComplianceFrameworkMapping).where(
                    ComplianceFrameworkMapping.control_id == control.id,
                    ComplianceFrameworkMapping.framework == fw["framework"],
                    ComplianceFrameworkMapping.framework_reference == fw["reference"],
                )
            )
            if not exists.scalar_one_or_none():
                session.add(
                    ComplianceFrameworkMapping(
                        control_id=control.id,
                        framework=fw["framework"],
                        framework_reference=fw["reference"],
                    )
                )
    return count


async def _seed_vendors(session: AsyncSession) -> int:
    path = SEEDS_DIR / "vendors.yaml"
    if not path.exists():
        return 0
    data = yaml.safe_load(path.read_text()) or {}
    count = 0
    next_review = datetime.now(UTC) + timedelta(days=365)
    for item in data.get("vendors", []):
        result = await session.execute(select(Vendor).where(Vendor.name == item["name"]))
        if result.scalar_one_or_none():
            continue
        session.add(
            Vendor(
                name=item["name"],
                category=item["category"],
                risk_tier=item["risk_tier"],
                is_subprocessor=item.get("is_subprocessor", False),
                data_categories=item.get("data_categories", []),
                region=item.get("region"),
                contract_type=item.get("contract_type"),
                next_review_at=next_review,
                status=item.get("status", "active"),
            )
        )
        count += 1
    return count


async def _seed_retention(session: AsyncSession) -> int:
    path = SEEDS_DIR / "retention_policies.yaml"
    if not path.exists():
        return 0
    data = yaml.safe_load(path.read_text()) or {}
    count = 0
    for item in data.get("policies", []):
        result = await session.execute(
            select(RetentionPolicyRow).where(RetentionPolicyRow.data_class == item["data_class"])
        )
        if result.scalar_one_or_none():
            continue
        session.add(
            RetentionPolicyRow(
                data_class=item["data_class"],
                retention_days=item["retention_days"],
                legal_basis=item["legal_basis"],
                framework_tags=item.get("framework_tags", []),
                purge_strategy=item["purge_strategy"],
            )
        )
        count += 1
    return count


async def _seed_training(session: AsyncSession) -> int:
    modules = [
        ("ai-literacy", "AI Literacy", ["eu_ai_act"], 45, True, 365),
        ("security-awareness", "Security Awareness", ["soc2", "iso27001", "hipaa"], 60, True, 365),
        ("gdpr-basics", "GDPR Privacy Basics", ["gdpr"], 30, True, 365),
        ("hipaa-privacy-security", "HIPAA Privacy & Security", ["hipaa"], 90, True, 365),
        ("aml-fundamentals", "AML Fundamentals", ["aml_kyc"], 45, False, 365),
        ("anti-bribery", "Anti-Bribery & Corruption", ["sox"], 30, False, 365),
    ]
    count = 0
    for code, title, tags, duration, mandatory, freq in modules:
        result = await session.execute(select(TrainingModule).where(TrainingModule.code == code))
        if result.scalar_one_or_none():
            continue
        session.add(
            TrainingModule(
                code=code,
                title=title,
                framework_tags=tags,
                duration_minutes=duration,
                mandatory=mandatory,
                frequency_days=freq,
            )
        )
        count += 1
    return count
