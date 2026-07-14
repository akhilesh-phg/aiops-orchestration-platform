"""Feature gate / module manager — per-customer module toggles."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any  # noqa: TC003 — used by CE_MARKING_METADATA


@dataclass(frozen=True)
class ModuleDefinition:
    id: str
    name: str
    tier: str
    default_enabled: bool
    description: str


MODULES: dict[str, ModuleDefinition] = {
    "cicd_agent": ModuleDefinition("cicd_agent", "CI/CD Agent", "starter", True, "Pipeline automation"),
    "infra_agent": ModuleDefinition("infra_agent", "Infrastructure Agent", "pro", False, "IaC and drift"),
    "monitoring_agent": ModuleDefinition(
        "monitoring_agent", "Monitoring Agent", "starter", True, "Incident response"
    ),
    "security_agent": ModuleDefinition(
        "security_agent", "Security Agent", "enterprise", False, "Vulnerability scanning"
    ),
    "cost_agent": ModuleDefinition("cost_agent", "Cost Agent", "pro", False, "Cost optimization"),
    "knowledge_graph": ModuleDefinition(
        "knowledge_graph", "Knowledge Graph", "pro", False, "Service dependency graph"
    ),
    "slack_app": ModuleDefinition("slack_app", "Slack App", "starter", True, "Slack integration"),
    "report_engine": ModuleDefinition("report_engine", "Report Engine", "pro", False, "PDF/CSV reports"),
    "custom_theming": ModuleDefinition(
        "custom_theming", "Custom Theming", "enterprise", False, "Brand customization"
    ),
    "sso_saml": ModuleDefinition("sso_saml", "SSO / SAML", "enterprise", False, "Enterprise IdP login"),
    "compliance_dashboard": ModuleDefinition(
        "compliance_dashboard", "Compliance Dashboard", "pro", False, "Audit evidence and DSR"
    ),
    "module_marketplace": ModuleDefinition(
        "module_marketplace", "Module Marketplace", "enterprise", False, "Install optional modules"
    ),
    "air_gapped_mode": ModuleDefinition(
        "air_gapped_mode", "Air-Gapped Mode", "enterprise", False, "Offline deployment profile"
    ),
    "fine_tuning": ModuleDefinition(
        "fine_tuning", "Fine-Tuning Pipeline", "enterprise", False, "Customer-specific model tuning"
    ),
    "eu_ai_act_conformity": ModuleDefinition(
        "eu_ai_act_conformity",
        "EU AI Act Conformity Assessment",
        "enterprise",
        False,
        "Annex VI internal assessment, CE marking metadata, declaration of conformity",
    ),
}


# CE marking metadata for high-risk AI systems (EU AI Act Annex VI)
CE_MARKING_METADATA: dict[str, Any] = {
    "conformity_module": "A",
    "notified_body_required": False,
    "standard_reference": "EN 18286 (pending harmonised standard)",
    "declaration_of_conformity_version": "1.0-draft",
    "ce_marking_eligible": False,
    "ce_marking_prerequisites": [
        "Complete Annex VI internal assessment",
        "Post-market monitoring pipeline operational",
        "Serious incident reporting workflow tested",
        "QMS documentation current",
    ],
}


class FeatureGateService:
    """Checks module availability at API and UI levels."""

    def __init__(
        self,
        subscription_tier: str = "starter",
        overrides: dict[str, bool] | None = None,
    ) -> None:
        self.subscription_tier = subscription_tier
        self.overrides = overrides or {}

    def _tier_allows(self, module_tier: str) -> bool:
        order = ("starter", "pro", "enterprise")
        return order.index(self.subscription_tier) >= order.index(module_tier)

    def is_enabled(self, module_id: str) -> bool:
        if module_id in self.overrides:
            return self.overrides[module_id]
        mod = MODULES.get(module_id)
        if not mod:
            return False
        if not self._tier_allows(mod.tier):
            return False
        return mod.default_enabled

    def list_modules(self) -> list[dict[str, Any]]:
        return [
            {
                "id": m.id,
                "name": m.name,
                "tier": m.tier,
                "enabled": self.is_enabled(m.id),
                "default_enabled": m.default_enabled,
                "description": m.description,
                "available": self._tier_allows(m.tier),
            }
            for m in MODULES.values()
        ]

    def set_override(self, module_id: str, enabled: bool) -> None:
        if module_id not in MODULES:
            raise ValueError(f"Unknown module: {module_id}")
        self.overrides[module_id] = enabled
