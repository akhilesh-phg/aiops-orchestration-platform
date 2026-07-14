"""Vault-external connector — customer's existing HashiCorp Vault instance."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class VaultExternalConnector(RestApiConnector):
    """Integrates with a customer-managed Vault cluster (distinct from platform Vault)."""

    connector_type = "vault-external"
    default_base_url = "https://localhost:8200/v1"
    health_path = "/sys/health"
    auth_header = "X-Vault-Token"
    auth_prefix = ""

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._token = credentials.get("token")
        if credentials.get("addr"):
            addr = credentials["addr"].rstrip("/")
            self._base_url = f"{addr}/v1" if not addr.endswith("/v1") else addr
        return bool(self._token)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="secrets",
                description="Read secrets from KV v2 mounts",
                actions=["read_secret", "list_secrets"],
            ),
            Capability(
                name="policies",
                description="Policy inventory",
                actions=["list_policies"],
            ),
            Capability(
                name="auth",
                description="Auth method health",
                actions=["list_auth_methods"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "read_secret": self._read_secret,
            "list_secrets": self._list_secrets,
            "list_policies": self._list_policies,
            "list_auth_methods": self._list_auth,
        }

    async def _read_secret(self, params: dict[str, Any]) -> dict[str, Any]:
        mount = params.get("mount", "secret")
        path = params["path"]
        data = await self._get_json(f"/{mount}/data/{path}")
        return {"data": data.get("data", {}).get("data", {})}

    async def _list_secrets(self, params: dict[str, Any]) -> dict[str, Any]:
        mount = params.get("mount", "secret")
        prefix = params.get("prefix", "")
        data = await self._get_json(
            f"/{mount}/metadata/{prefix}",
            {"list": "true"},
        )
        return {"keys": data.get("data", {}).get("keys", [])}

    async def _list_policies(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/sys/policies/acl")
        return {"policies": data.get("data", {}).get("keys", [])}

    async def _list_auth(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/sys/auth")
        return {"auth_methods": list(data.get("data", {}).keys())}
