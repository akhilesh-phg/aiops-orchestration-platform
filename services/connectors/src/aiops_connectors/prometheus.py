"""Prometheus connector — PromQL queries and alerts."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class PrometheusConnector(BaseConnector):
    connector_type = "prometheus"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._base_url: str = self.config.get("url", "http://localhost:9090")
        self._username: str | None = None
        self._password: str | None = None

    def _auth(self) -> tuple[str, str] | None:
        if self._username and self._password:
            return (self._username, self._password)
        return None

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._username = credentials.get("username")
        self._password = credentials.get("password")
        if credentials.get("url"):
            self._base_url = credentials["url"].rstrip("/")
        health = await self.health_check()
        return health.status == ConnectorStatus.HEALTHY

    async def health_check(self) -> ConnectorHealth:
        async with self._http_client() as client:
            resp = await client.get(f"{self._base_url}/-/healthy", auth=self._auth())
            if resp.status_code == 200:
                return ConnectorHealth(status=ConnectorStatus.HEALTHY, message="Prometheus healthy")
            return ConnectorHealth(
                status=ConnectorStatus.UNHEALTHY,
                message=f"Prometheus returned {resp.status_code}",
            )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="metrics",
                description="PromQL instant and range queries",
                actions=["query", "query_range"],
            ),
            Capability(
                name="alerts",
                description="Active alerts from Prometheus",
                actions=["alerts"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "query": self._query,
            "query_range": self._query_range,
            "alerts": self._alerts,
        }
        handler = handlers.get(action)
        if handler is None:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            data = await handler(params)
            return ActionResult(success=True, data=data)
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _query(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}/api/v1/query",
                params={"query": params["query"]},
                auth=self._auth(),
            )
            resp.raise_for_status()
            return resp.json()

    async def _query_range(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}/api/v1/query_range",
                params={
                    "query": params["query"],
                    "start": params["start"],
                    "end": params["end"],
                    "step": params.get("step", "15s"),
                },
                auth=self._auth(),
            )
            resp.raise_for_status()
            return resp.json()

    async def _alerts(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(f"{self._base_url}/api/v1/alerts", auth=self._auth())
            resp.raise_for_status()
            return resp.json()
