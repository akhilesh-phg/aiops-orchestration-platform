"""Module marketplace — installable optional platform extensions."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class ModuleInstallStatus(str, Enum):
    AVAILABLE = "available"
    INSTALLED = "installed"
    UPDATING = "updating"
    FAILED = "failed"


@dataclass
class MarketplaceModule:
    id: str
    name: str
    version: str
    description: str
    author: str
    tier_required: str
    category: str
    status: ModuleInstallStatus = ModuleInstallStatus.AVAILABLE
    installed_at: datetime | None = None
    config_schema: dict[str, Any] = field(default_factory=dict)


MARKETPLACE_CATALOG: list[MarketplaceModule] = [
    MarketplaceModule(
        id="connector-pack-phase3",
        name="Phase 3 Connector Pack",
        version="1.0.0",
        description="Pulumi, Flux, CircleCI, Snyk, Confluence, Notion, Kubecost, SonarQube, Teams, Spinnaker, New Relic",
        author="AIOps Platform",
        tier_required="pro",
        category="connectors",
    ),
    MarketplaceModule(
        id="soc2-evidence-automation",
        name="SOC 2 Evidence Automation",
        version="1.0.0",
        description="Automated evidence collection and export for SOC 2 Type II audits",
        author="AIOps Platform",
        tier_required="enterprise",
        category="compliance",
    ),
    MarketplaceModule(
        id="hipaa-phi-mode",
        name="HIPAA PHI Isolation Mode",
        version="1.0.0",
        description="Enhanced PHI isolation, audit logging, and BAA readiness controls",
        author="AIOps Platform",
        tier_required="enterprise",
        category="compliance",
    ),
    MarketplaceModule(
        id="fips-crypto-profile",
        name="FIPS 140-2 Crypto Profile",
        version="1.0.0",
        description="FIPS-validated cipher suites for FedRAMP deployments",
        author="AIOps Platform",
        tier_required="enterprise",
        category="security",
    ),
    MarketplaceModule(
        id="fine-tuning-pipeline",
        name="Fine-Tuning Pipeline",
        version="1.0.0",
        description="Per-customer model fine-tuning on agent action logs (on-prem only)",
        author="AIOps Platform",
        tier_required="enterprise",
        category="ai",
    ),
]


class ModuleMarketplace:
    """Catalog and installation state for optional modules."""

    def __init__(self) -> None:
        self._installed: dict[str, MarketplaceModule] = {}

    def list_catalog(self, *, tier: str = "starter") -> list[dict[str, Any]]:
        tier_order = ("starter", "pro", "enterprise")
        tier_idx = tier_order.index(tier) if tier in tier_order else 0
        result = []
        for mod in MARKETPLACE_CATALOG:
            required_idx = tier_order.index(mod.tier_required)
            result.append(
                {
                    "id": mod.id,
                    "name": mod.name,
                    "version": mod.version,
                    "description": mod.description,
                    "author": mod.author,
                    "tier_required": mod.tier_required,
                    "category": mod.category,
                    "available": tier_idx >= required_idx,
                    "status": (
                        ModuleInstallStatus.INSTALLED.value
                        if mod.id in self._installed
                        else ModuleInstallStatus.AVAILABLE.value
                    ),
                    "installed_at": (
                        self._installed[mod.id].installed_at.isoformat()
                        if mod.id in self._installed and self._installed[mod.id].installed_at
                        else None
                    ),
                }
            )
        return result

    def install(self, module_id: str) -> MarketplaceModule:
        catalog = {m.id: m for m in MARKETPLACE_CATALOG}
        if module_id not in catalog:
            raise ValueError(f"Module not found in marketplace: {module_id}")
        mod = catalog[module_id]
        installed = MarketplaceModule(
            id=mod.id,
            name=mod.name,
            version=mod.version,
            description=mod.description,
            author=mod.author,
            tier_required=mod.tier_required,
            category=mod.category,
            status=ModuleInstallStatus.INSTALLED,
            installed_at=datetime.now(UTC),
            config_schema=mod.config_schema,
        )
        self._installed[module_id] = installed
        return installed

    def uninstall(self, module_id: str) -> None:
        self._installed.pop(module_id, None)

    def list_installed(self) -> list[MarketplaceModule]:
        return list(self._installed.values())
