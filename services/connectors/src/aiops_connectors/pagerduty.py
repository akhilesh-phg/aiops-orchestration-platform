"""PagerDuty connector — incidents and acknowledgements."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)

PAGERDUTY_API = "https://api.pagerduty.com"


class PagerDutyConnector(BaseConnector):
    connector_type = "pagerduty"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._api_token: str | None = None
        self._base_url = self.config.get("base_url", PAGERDUTY_API)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Token token={self._api_token}",
            "Accept": "application/vnd.pagerduty+json;version=2",
            "Content-Type": "application/json",
        }

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._api_token = credentials.get("api_token") or credentials.get("token")
        if not self._api_token:
            return False
        health = await self.health_check()
        return health.status == ConnectorStatus.HEALTHY

    async def health_check(self) -> ConnectorHealth:
        if not self._api_token:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        async with self._http_client() as client:
            resp = await client.get(f"{self._base_url}/abilities", headers=self._headers())
            if resp.status_code == 200:
                return ConnectorHealth(status=ConnectorStatus.HEALTHY, message="PagerDuty API reachable")
            return ConnectorHealth(
                status=ConnectorStatus.UNHEALTHY,
                message=f"PagerDuty API returned {resp.status_code}",
            )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="incidents",
                description="List and manage incidents",
                actions=["list_incidents", "get_incident", "acknowledge_incident"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "list_incidents": self._list_incidents,
            "get_incident": self._get_incident,
            "acknowledge_incident": self._acknowledge_incident,
        }
        handler = handlers.get(action)
        if handler is None:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            data = await handler(params)
            return ActionResult(success=True, data=data)
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _list_incidents(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}/incidents",
                headers=self._headers(),
                params={
                    "statuses[]": params.get("statuses", ["triggered", "acknowledged"]),
                    "limit": params.get("limit", 25),
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def _get_incident(self, params: dict[str, Any]) -> dict[str, Any]:
        incident_id = params["incident_id"]
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}/incidents/{incident_id}",
                headers=self._headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def _acknowledge_incident(self, params: dict[str, Any]) -> dict[str, Any]:
        incident_id = params["incident_id"]
        from_email = params.get("from", "aiops@platform.local")
        async with self._http_client() as client:
            resp = await client.put(
                f"{self._base_url}/incidents/{incident_id}",
                headers=self._headers(),
                json={
                    "incident": {
                        "type": "incident",
                        "status": "acknowledged",
                    }
                },
                params={"from": from_email},
            )
            resp.raise_for_status()
            return resp.json()
