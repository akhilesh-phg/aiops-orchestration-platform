"""OPA policy engine integration with RBAC fallback."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from aiops_shared.auth.roles import ENDPOINT_PERMISSIONS, UserRole, role_at_least
from api_gateway.config import settings

logger = logging.getLogger(__name__)


class OPAService:
    """Evaluates authorization via OPA; falls back to in-code RBAC when OPA is unavailable."""

    def __init__(self) -> None:
        self._enabled = settings.opa_enabled
        self._url = settings.opa_url.rstrip("/")

    async def authorize(
        self,
        *,
        user_id: str,
        roles: list[str],
        method: str,
        path: str,
        resource: dict[str, Any] | None = None,
    ) -> tuple[bool, str]:
        if self._enabled:
            allowed, reason = await self._query_opa(
                user_id=user_id,
                roles=roles,
                method=method,
                path=path,
                resource=resource or {},
            )
            if allowed is not None:
                return allowed, reason

        return self._rbac_fallback(method, path, roles)

    async def _query_opa(
        self,
        user_id: str,
        roles: list[str],
        method: str,
        path: str,
        resource: dict[str, Any],
    ) -> tuple[bool | None, str]:
        input_data = {
            "input": {
                "user": {"id": user_id, "roles": roles},
                "method": method,
                "path": path,
                "resource": resource,
            }
        }
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.post(
                    f"{self._url}/v1/data/aiops/authz/allow",
                    json=input_data,
                )
                if resp.status_code != 200:
                    logger.warning("OPA returned %s, using RBAC fallback", resp.status_code)
                    return None, "opa_error"
                result = resp.json()
                allowed = result.get("result", False)
                return allowed, "opa" if allowed else "denied_by_opa"
        except Exception:
            logger.exception("OPA query failed, using RBAC fallback")
            return None, "opa_unavailable"

    def _rbac_fallback(self, method: str, path: str, roles: list[str]) -> tuple[bool, str]:
        route_key = self._match_route_key(method, path)
        if route_key is None:
            return True, "no_policy"

        required = ENDPOINT_PERMISSIONS.get(route_key)
        if required is None:
            return True, "no_policy"

        if role_at_least(roles, required):
            return True, "rbac"
        return False, f"requires_{required.value}"

    @staticmethod
    def _match_route_key(method: str, path: str) -> str | None:
        """Match request path to permission map key (supports {id} placeholders)."""
        key = f"{method}:{path}"
        if key in ENDPOINT_PERMISSIONS:
            return key

        parts = path.strip("/").split("/")
        for perm_key in ENDPOINT_PERMISSIONS:
            perm_method, perm_path = perm_key.split(":", 1)
            if perm_method != method:
                continue
            perm_parts = perm_path.strip("/").split("/")
            if len(perm_parts) != len(parts):
                continue
            if all(
                pp == p or (pp.startswith("{") and pp.endswith("}"))
                for pp, p in zip(perm_parts, parts, strict=True)
            ):
                return perm_key
        return None

    async def authorize_agent_action(
        self,
        *,
        user_id: str,
        roles: list[str],
        agent_mode: str,
        agent_environment: str,
        task_confidence: float | None = None,
        task_approved: bool = False,
    ) -> tuple[bool, str]:
        """Evaluate agent-specific policies via OPA agent_authz package."""
        if not self._enabled:
            if agent_mode == "autonomous" and "super_admin" not in roles and "admin" not in roles:
                return False, "autonomous_requires_admin"
            return True, "rbac_fallback"

        input_data = {
            "input": {
                "user": {
                    "id": user_id,
                    "roles": roles,
                    "allowed_environments": [],
                },
                "agent": {"mode": agent_mode, "environment": agent_environment},
                "task": {
                    "approved": task_approved,
                    "confidence_score": task_confidence or 0.0,
                },
            }
        }
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.post(
                    f"{self._url}/v1/data/aiops/agent_authz/allow",
                    json=input_data,
                )
                if resp.status_code != 200:
                    return True, "opa_agent_fallback"
                allowed = resp.json().get("result", False)
                return allowed, "opa_agent" if allowed else "denied_by_opa_agent"
        except Exception:
            logger.exception("OPA agent authz query failed")
            return True, "opa_agent_unavailable"

    async def check_eu_ai_act_prohibitions(
        self,
        *,
        agent_type: str,
        action_type: str,
        intent_tags: list[str] | None = None,
        target_resource: str | None = None,
        context: str = "general",
    ) -> tuple[bool, str]:
        """Return (is_prohibited, reason). Uses Article 5 OPA package."""
        tags = list(intent_tags or [])
        input_data = {
            "input": {
                "intent_tags": tags,
                "action_type": action_type,
                "agent": {"agent_type": agent_type, "intent_tags": tags},
                "context": context,
                "target": target_resource,
                "targeted": target_resource is not None,
                "real_time": False,
                "public_space": False,
                "human_review_required": False,
            }
        }
        if not self._enabled:
            if "social_scoring" in tags or "manipulative_ai" in tags:
                return True, "Article 5: prohibited practice (RBAC fallback)"
            return False, ""

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.post(
                    f"{self._url}/v1/data/aiops/eu_ai_act_prohibitions",
                    json=input_data,
                )
                if resp.status_code != 200:
                    return _fallback_prohibitions(tags)
                result = resp.json().get("result", {})
                if result.get("deny"):
                    reason = result.get("deny_reason") or "Article 5: prohibited practice"
                    return True, reason
                if result.get("allow") is False:
                    return True, result.get("deny_reason") or "Article 5: prohibited practice"
                return False, ""
        except Exception:
            logger.exception("OPA EU AI Act prohibitions query failed")
            return _fallback_prohibitions(tags)


def _fallback_prohibitions(tags: list[str]) -> tuple[bool, str]:
    blocked = {"social_scoring", "manipulative_ai", "emotion_recognition", "predictive_policing"}
    for tag in tags:
        if tag in blocked:
            return True, f"Article 5: {tag} prohibited (fallback)"
    return False, ""
