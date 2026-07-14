"""Annex III high-risk use-case categories (EU AI Act)."""

from __future__ import annotations

from enum import StrEnum


class AnnexIIICategory(StrEnum):
    BIOMETRIC = "annex_iii_1_biometric"
    CRITICAL_INFRASTRUCTURE = "annex_iii_2_critical_infrastructure"
    EDUCATION = "annex_iii_3_education"
    EMPLOYMENT = "annex_iii_4_employment"
    ESSENTIAL_SERVICES = "annex_iii_5_essential_services"
    LAW_ENFORCEMENT = "annex_iii_6_law_enforcement"
    MIGRATION = "annex_iii_7_migration"
    JUSTICE = "annex_iii_8_justice"


# Agent types that map to Annex III critical infrastructure (water, energy, transport, digital)
CRITICAL_INFRA_AGENT_TYPES = frozenset(
    {
        "infrastructure",
        "monitoring",
        "release",
        "cicd",
        "cost",
    }
)

ANNEX_III_LABELS: dict[AnnexIIICategory, str] = {
    AnnexIIICategory.BIOMETRIC: "Biometric identification and categorisation",
    AnnexIIICategory.CRITICAL_INFRASTRUCTURE: "Critical infrastructure (energy, water, transport, digital)",
    AnnexIIICategory.EDUCATION: "Education and vocational training",
    AnnexIIICategory.EMPLOYMENT: "Employment and workers management",
    AnnexIIICategory.ESSENTIAL_SERVICES: "Access to essential private/public services",
    AnnexIIICategory.LAW_ENFORCEMENT: "Law enforcement",
    AnnexIIICategory.MIGRATION: "Migration, asylum and border control",
    AnnexIIICategory.JUSTICE: "Administration of justice and democratic processes",
}
