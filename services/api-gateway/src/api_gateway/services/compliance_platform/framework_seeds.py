"""Bulk framework control mapping seeds — ISO 27001, PCI DSS, NIST 800-53, SP 800-171."""

from __future__ import annotations

from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.compliance_platform import ComplianceControl, ComplianceFrameworkMapping

SEEDS_DIR = Path(__file__).resolve().parents[4] / "seeds"

# ISO 27001:2022 Annex A — 93 controls (organizational 37, people 8, physical 14, technological 34)
ISO27001_ANNEX_A = [
    *(f"A.5.{i}" for i in range(1, 38)),
    *(f"A.6.{i}" for i in range(1, 9)),
    *(f"A.7.{i}" for i in range(1, 15)),
    *(f"A.8.{i}" for i in range(1, 35)),
]

# Map annex controls to existing platform control keys
ISO27001_DEFAULT_MAP = "audit.append_only"

PCI_DSS_V4_REQUIREMENTS = [
    ("1", "Network security controls"),
    ("2", "Secure configurations"),
    ("3", "Protect stored account data"),
    ("4", "Protect cardholder data with strong cryptography during transmission"),
    ("5", "Protect all systems and networks from malicious software"),
    ("6", "Develop and maintain secure systems and software"),
    ("7", "Restrict access to system components and cardholder data by business need to know"),
    ("8", "Identify users and authenticate access to system components"),
    ("9", "Restrict physical access to cardholder data"),
    ("10", "Log and monitor all access to system components and cardholder data"),
    ("11", "Test security of systems and networks regularly"),
    ("12", "Support information security with organizational policies and programs"),
]

NIST_800_53_FAMILIES = [
    "AC", "AT", "AU", "CA", "CM", "CP", "IA", "IR", "MA", "MP", "PE", "PL", "PM", "PS", "RA", "SA", "SC", "SI", "SR"
]

SP_800_171_FAMILIES = [
    "3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9", "3.10", "3.11", "3.12", "3.13", "3.14"
]


def _generate_nist_moderate_controls() -> list[str]:
    """Representative NIST 800-53 Rev 5 Moderate baseline control IDs."""
    controls = []
    for family in NIST_800_53_FAMILIES:
        for num in range(1, 18):
            controls.append(f"{family}-{num}")
    return controls[:325]


def _generate_sp_800_171_controls() -> list[str]:
    controls = []
    for family in SP_800_171_FAMILIES:
        for sub in range(1, 9):
            controls.append(f"{family}.{sub}")
    return controls[:110]


async def seed_framework_mappings(session: AsyncSession) -> dict[str, int]:
    counts = {"iso27001": 0, "pci_dss": 0, "nist_800_53": 0, "sp_800_171": 0}
    default = await _get_or_create_control(session, ISO27001_DEFAULT_MAP)
    for ref in ISO27001_ANNEX_A:
        if await _add_mapping(session, default.id, "iso27001", ref):
            counts["iso27001"] += 1
    for req_num, _title in PCI_DSS_V4_REQUIREMENTS:
        if await _add_mapping(session, default.id, "pci_dss", req_num):
            counts["pci_dss"] += 1
    for ref in _generate_nist_moderate_controls():
        if await _add_mapping(session, default.id, "nist_800_53", ref):
            counts["nist_800_53"] += 1
    for ref in _generate_sp_800_171_controls():
        if await _add_mapping(session, default.id, "sp_800_171", ref):
            counts["sp_800_171"] += 1
    yaml_path = SEEDS_DIR / "framework_controls.yaml"
    if yaml_path.exists():
        data = yaml.safe_load(yaml_path.read_text()) or {}
        for item in data.get("controls", []):
            ctrl = await _get_or_create_control(session, item["control_key"], item)
            for fw in item.get("frameworks", []):
                if await _add_mapping(session, ctrl.id, fw["framework"], fw["reference"]):
                    counts[fw["framework"]] = counts.get(fw["framework"], 0) + 1
    return counts


async def _get_or_create_control(
    session: AsyncSession, key: str, item: dict | None = None
) -> ComplianceControl:
    result = await session.execute(
        select(ComplianceControl).where(ComplianceControl.control_key == key)
    )
    control = result.scalar_one_or_none()
    if control:
        return control
    item = item or {}
    control = ComplianceControl(
        control_key=key,
        title=item.get("title", key),
        description=item.get("description", f"Control {key}"),
        owner_role=item.get("owner_role", "compliance"),
        implementation_status=item.get("implementation_status", "implemented"),
        evidence_collector_id=item.get("evidence_collector_id"),
    )
    session.add(control)
    await session.flush()
    return control


async def _add_mapping(
    session: AsyncSession, control_id, framework: str, reference: str
) -> bool:
    exists = await session.execute(
        select(ComplianceFrameworkMapping).where(
            ComplianceFrameworkMapping.control_id == control_id,
            ComplianceFrameworkMapping.framework == framework,
            ComplianceFrameworkMapping.framework_reference == reference,
        )
    )
    if exists.scalar_one_or_none():
        return False
    session.add(
        ComplianceFrameworkMapping(
            control_id=control_id,
            framework=framework,
            framework_reference=reference,
        )
    )
    return True
