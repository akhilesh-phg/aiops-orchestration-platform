"""Enterprise services — SSO, theming, feature gates, marketplace, fine-tuning."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from aiops_shared.enterprise import (
    CustomerTheme,
    FeatureGateService,
    ModuleMarketplace,
    ThemeService,
)

_feature_gates = FeatureGateService(subscription_tier="enterprise")
_theme = ThemeService()
_marketplace = ModuleMarketplace()
_fine_tuning_jobs: dict[str, dict[str, Any]] = {}


class EnterpriseService:
    """Enterprise-tier platform capabilities."""

    def __init__(self) -> None:
        self.feature_gates = _feature_gates
        self.theme = _theme
        self.marketplace = _marketplace

    # --- SSO / SAML ---

    def get_sso_config(self) -> dict[str, Any]:
        return {
            "enabled": self.feature_gates.is_enabled("sso_saml"),
            "provider": "keycloak",
            "protocols": ["saml2", "oidc"],
            "saml_entity_id": "aiops-platform",
            "saml_acs_url": "/auth/realms/aiops/broker/saml/endpoint",
            "idp_metadata_url": None,
            "enforce_sso": False,
            "mfa_required": True,
        }

    def get_sso_login_url(self, *, redirect_uri: str) -> dict[str, Any]:
        if not self.feature_gates.is_enabled("sso_saml"):
            return {"enabled": False, "login_url": None}
        return {
            "enabled": True,
            "login_url": f"/auth/realms/aiops/protocol/saml/clients/aiops-web?redirect_uri={redirect_uri}",
            "protocol": "saml2",
        }

    # --- Theming ---

    def get_theme(self) -> dict[str, Any]:
        return {
            "theme": self.theme.theme.to_dict(),
            "css_variables": self.theme.theme.to_css_variables(),
            "css_injection": self.theme.get_css_injection(),
            "presets": self.theme.list_presets(),
        }

    def update_theme(self, updates: dict[str, Any]) -> dict[str, Any]:
        if not self.feature_gates.is_enabled("custom_theming"):
            raise PermissionError("Custom theming requires enterprise tier")
        theme = self.theme.update(updates)
        return {"theme": theme.to_dict(), "css_variables": theme.to_css_variables()}

    # --- Feature gates ---

    def list_modules(self) -> list[dict[str, Any]]:
        return self.feature_gates.list_modules()

    def set_module(self, module_id: str, enabled: bool) -> dict[str, Any]:
        self.feature_gates.set_override(module_id, enabled)
        return {"id": module_id, "enabled": enabled}

    # --- Marketplace ---

    def list_marketplace(self) -> list[dict[str, Any]]:
        return self.marketplace.list_catalog(tier=self.feature_gates.subscription_tier)

    def install_module(self, module_id: str) -> dict[str, Any]:
        mod = self.marketplace.install(module_id)
        return {
            "id": mod.id,
            "name": mod.name,
            "version": mod.version,
            "status": mod.status.value,
            "installed_at": mod.installed_at.isoformat() if mod.installed_at else None,
        }

    # --- Fine-tuning pipeline ---

    def create_fine_tuning_job(
        self,
        *,
        base_model: str,
        dataset_uri: str,
        hyperparameters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not self.feature_gates.is_enabled("fine_tuning"):
            if self.feature_gates.subscription_tier != "enterprise":
                raise PermissionError("Fine-tuning requires enterprise tier")
            self.feature_gates.set_override("fine_tuning", True)
        job_id = str(uuid.uuid4())
        job = {
            "id": job_id,
            "base_model": base_model,
            "dataset_uri": dataset_uri,
            "hyperparameters": hyperparameters or {"epochs": 3, "learning_rate": 1e-5},
            "status": "queued",
            "created_at": datetime.now(UTC).isoformat(),
            "isolation": "per-customer",
            "egress": "none",
        }
        _fine_tuning_jobs[job_id] = job
        return job

    def list_fine_tuning_jobs(self) -> list[dict[str, Any]]:
        return list(_fine_tuning_jobs.values())

    def get_certification_readiness(self) -> dict[str, Any]:
        return {
            "soc2_type2": {
                "status": "audit_prep",
                "controls_documented": 64,
                "controls_implemented": 58,
                "evidence_automation": True,
            },
            "iso27001": {
                "status": "isms_in_progress",
                "controls_mapped": 93,
                "soa_complete": False,
            },
            "hipaa": {
                "status": "baa_ready",
                "phi_isolation_mode": self.feature_gates.is_enabled("hipaa-phi-mode")
                or False,
                "baa_template_available": True,
            },
            "fips1402": {
                "status": "configured",
                "profile": "fips-crypto-profile",
            },
            "pentest": {
                "status": "scheduled",
                "last_assessment": None,
                "remediation_open": 0,
            },
        }

    def get_upgrade_strategy(self) -> dict[str, Any]:
        return {
            "version": "1.0.0",
            "strategy": "canary",
            "channels": ["stable", "beta"],
            "current_channel": "stable",
            "auto_upgrade": False,
            "rollback_supported": True,
            "release_notes_url": "/docs/operations/upgrade-guide.md",
        }
