"""Shared HTTP connector helpers for Phase 2 REST API integrations."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class RestApiConnector(BaseConnector):
    """Base class for token-authenticated REST API connectors."""

    default_base_url: str = ""
    health_path: str = "/"
    auth_header: str = "Authorization"
    auth_prefix: str = "Bearer "

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._token: str | None = None
        self._base_url = (config or {}).get("base_url", self.default_base_url).rstrip("/")

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = {"Accept": "application/json", **(extra or {})}
        if self._token:
            headers[self.auth_header] = f"{self.auth_prefix}{self._token}"
        return headers

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._token = (
            credentials.get("token")
            or credentials.get("api_key")
            or credentials.get("pat")
        )
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        if not self._token:
            return False
        health = await self.health_check()
        return health.status == ConnectorStatus.HEALTHY

    async def health_check(self) -> ConnectorHealth:
        if not self._token:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        async with self._http_client() as client:
            resp = await client.get(f"{self._base_url}{self.health_path}", headers=self._headers())
            if resp.status_code < 400:
                return ConnectorHealth(
                    status=ConnectorStatus.HEALTHY,
                    message=f"{self.connector_type} API reachable",
                )
            return ConnectorHealth(
                status=ConnectorStatus.UNHEALTHY,
                message=f"API returned {resp.status_code}",
            )

    async def _get_json(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}{path}",
                headers=self._headers(),
                params=params,
            )
            resp.raise_for_status()
            return resp.json() if resp.content else {}

    async def _post_json(
        self, path: str, body: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.post(
                f"{self._base_url}{path}",
                headers=self._headers({"Content-Type": "application/json"}),
                json=body or {},
            )
            resp.raise_for_status()
            return resp.json() if resp.content else {}

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = self._action_handlers()
        handler = handlers.get(action)
        if handler is None:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            data = await handler(params)
            return ActionResult(success=True, data=data)
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    def _action_handlers(self) -> dict[str, Any]:
        return {}
