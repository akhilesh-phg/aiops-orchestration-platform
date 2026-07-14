"""US state privacy laws — CCPA/CPRA, VCDPA, CTDPA, UCPA, CDPA compatibility layer."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.compliance_platform import PrivacyPreference

STATE_LAWS = {
    "CA": {"name": "CCPA/CPRA", "gpc_required": True, "sale_opt_out": True, "sensitive_pi": True},
    "VA": {"name": "VCDPA", "gpc_required": False, "sale_opt_out": True, "sensitive_pi": True},
    "CT": {"name": "CTDPA", "gpc_required": False, "sale_opt_out": True, "sensitive_pi": True},
    "UT": {"name": "UCPA", "gpc_required": False, "sale_opt_out": True, "sensitive_pi": False},
    "CO": {"name": "CDPA", "gpc_required": False, "sale_opt_out": True, "sensitive_pi": True},
}

SENSITIVE_CATEGORIES = [
    "government_id",
    "financial_account",
    "precise_geolocation",
    "racial_ethnic_origin",
    "religious_beliefs",
    "union_membership",
    "genetic_data",
    "biometric_data",
    "health_data",
    "sex_life_orientation",
    "citizenship_immigration",
    "email_content",
    "children_data",
]


class StatePrivacyService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_preferences(
        self, *, subject_id: str, tenant_id: str = "default"
    ) -> dict[str, Any]:
        result = await self._session.execute(
            select(PrivacyPreference).where(
                PrivacyPreference.subject_id == subject_id,
                PrivacyPreference.tenant_id == tenant_id,
            )
        )
        row = result.scalar_one_or_none()
        if not row:
            return self._default_preferences(subject_id, tenant_id)
        return self._preference_dict(row)

    async def update_preferences(
        self, *, subject_id: str, updates: dict[str, Any], tenant_id: str = "default"
    ) -> dict[str, Any]:
        result = await self._session.execute(
            select(PrivacyPreference).where(
                PrivacyPreference.subject_id == subject_id,
                PrivacyPreference.tenant_id == tenant_id,
            )
        )
        row = result.scalar_one_or_none()
        if not row:
            row = PrivacyPreference(subject_id=subject_id, tenant_id=tenant_id)
            self._session.add(row)
        if "jurisdiction" in updates:
            row.jurisdiction = updates["jurisdiction"]
        if "sale_opt_out" in updates:
            row.sale_opt_out = bool(updates["sale_opt_out"])
        if "sharing_opt_out" in updates:
            row.sharing_opt_out = bool(updates["sharing_opt_out"])
        if "targeted_ad_opt_out" in updates:
            row.targeted_ad_opt_out = bool(updates["targeted_ad_opt_out"])
        if "sale_of_data" in updates:
            row.sale_of_data = bool(updates["sale_of_data"])
        if "sensitive_categories" in updates:
            row.sensitive_categories = self._normalize_sensitive(updates["sensitive_categories"])
        row.updated_at = datetime.now(UTC)
        await self._session.flush()
        return self._preference_dict(row)

    async def apply_gpc_signal(
        self, *, subject_id: str, gpc_enabled: bool, tenant_id: str = "default"
    ) -> dict[str, Any]:
        """Global Privacy Control (Sec-GPC: 1) auto-applies opt-out preferences."""
        updates: dict[str, Any] = {
            "gpc_signal": gpc_enabled,
        }
        if gpc_enabled:
            updates.update(
                {
                    "sale_opt_out": True,
                    "sharing_opt_out": True,
                    "targeted_ad_opt_out": True,
                    "sale_of_data": False,
                }
            )
        prefs = await self.update_preferences(
            subject_id=subject_id, updates=updates, tenant_id=tenant_id
        )
        prefs["gpc_applied"] = gpc_enabled
        return prefs

    def parse_gpc_header(self, header_value: str | None) -> bool:
        if not header_value:
            return False
        return header_value.strip() == "1"

    def coverage_matrix(self) -> dict[str, Any]:
        return self.coverage_matrix_static()

    @staticmethod
    def coverage_matrix_static() -> dict[str, Any]:
        return {
            "laws": STATE_LAWS,
            "sensitive_categories": SENSITIVE_CATEGORIES,
            "gpc_supported": True,
            "sale_of_data_flag": True,
            "doc": "docs/compliance/state_privacy/coverage-matrix.md",
        }

    @staticmethod
    def _normalize_sensitive(value: Any) -> dict[str, bool]:
        if isinstance(value, dict):
            return {k: bool(v) for k, v in value.items() if k in SENSITIVE_CATEGORIES}
        if isinstance(value, list):
            return {cat: cat in value for cat in SENSITIVE_CATEGORIES}
        return {}

    @staticmethod
    def _default_preferences(subject_id: str, tenant_id: str) -> dict[str, Any]:
        return {
            "subject_id": subject_id,
            "tenant_id": tenant_id,
            "jurisdiction": "US",
            "sale_opt_out": False,
            "sharing_opt_out": False,
            "targeted_ad_opt_out": False,
            "gpc_signal": False,
            "sale_of_data": True,
            "sensitive_categories": {},
            "updated_at": None,
        }

    @staticmethod
    def _preference_dict(row: PrivacyPreference) -> dict[str, Any]:
        return {
            "subject_id": row.subject_id,
            "tenant_id": row.tenant_id,
            "jurisdiction": row.jurisdiction,
            "sale_opt_out": row.sale_opt_out,
            "sharing_opt_out": row.sharing_opt_out,
            "targeted_ad_opt_out": row.targeted_ad_opt_out,
            "gpc_signal": row.gpc_signal,
            "sale_of_data": row.sale_of_data,
            "sensitive_categories": row.sensitive_categories,
            "updated_at": row.updated_at.isoformat() if row.updated_at else None,
        }
