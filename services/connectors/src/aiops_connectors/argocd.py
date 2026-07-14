"""ArgoCD connector — applications, sync status, and rollbacks."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class ArgoCDConnector(RestApiConnector):
    connector_type = "argocd"
    default_base_url = "https://localhost:8080/api/v1"
    health_path = "/session"

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        token = credentials.get("token")
        if token:
            self._token = token
            return True
        username = credentials.get("username")
        password = credentials.get("password")
        if username and password:
            result = await self._post_json("/session", {"username": username, "password": password})
            self._token = result.get("token")
            return bool(self._token)
        return False

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="applications",
                description="ArgoCD application inventory and sync",
                actions=["list_applications", "get_application", "sync_application"],
            ),
            Capability(
                name="rollback",
                description="Application rollback",
                actions=["rollback_application"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_applications": self._list_apps,
            "get_application": self._get_app,
            "sync_application": self._sync_app,
            "rollback_application": self._rollback_app,
        }

    async def _list_apps(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/applications")
        return {"applications": data.get("items", [])}

    async def _get_app(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["name"]
        return {"application": await self._get_json(f"/applications/{name}")}

    async def _sync_app(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["name"]
        await self._post_json(f"/applications/{name}/sync", params.get("sync_options", {}))
        return {"synced": True, "application": name}

    async def _rollback_app(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["name"]
        revision = params.get("revision")
        body = {"id": revision} if revision else {}
        await self._post_json(f"/applications/{name}/rollback", body)
        return {"rolled_back": True, "application": name, "revision": revision}
