"""Datadog connector — metrics, monitors, and incidents."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

DATADOG_API = "https://api.datadoghq.com/api/v1"
DATADOG_API_V2 = "https://api.datadoghq.com/api/v2"


class DatadogConnector(RestApiConnector):
    connector_type = "datadog"
    default_base_url = DATADOG_API
    health_path = "/validate"
    auth_header = "DD-API-KEY"
    auth_prefix = ""

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._app_key: str | None = None
        site = (config or {}).get("site", "datadoghq.com")
        self._api_v2 = f"https://api.{site}/api/v2"

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = super()._headers(extra)
        if self._app_key:
            headers["DD-APPLICATION-KEY"] = self._app_key
        return headers

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._token = credentials.get("api_key")
        self._app_key = credentials.get("app_key")
        if credentials.get("site"):
            site = credentials["site"]
            self._base_url = f"https://api.{site}/api/v1"
            self._api_v2 = f"https://api.{site}/api/v2"
        return bool(self._token) and bool(self._app_key)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="monitors",
                description="Datadog monitors",
                actions=["list_monitors", "get_monitor"],
            ),
            Capability(
                name="metrics",
                description="Metric queries",
                actions=["query_metrics"],
            ),
            Capability(
                name="incidents",
                description="Incident management",
                actions=["list_incidents"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_monitors": self._list_monitors,
            "get_monitor": self._get_monitor,
            "query_metrics": self._query_metrics,
            "list_incidents": self._list_incidents,
        }

    async def _list_monitors(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"monitors": await self._get_json("/monitor", params)}

    async def _get_monitor(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"monitor": await self._get_json(f"/monitor/{params['monitor_id']}")}

    async def _query_metrics(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "series": await self._get_json(
                "/query",
                {"from": params["from"], "to": params["to"], "query": params["query"]},
            )
        }

    async def _list_incidents(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._api_v2}/incidents",
                headers=self._headers(),
                params={"page[size]": params.get("per_page", 25)},
            )
            resp.raise_for_status()
            return {"incidents": resp.json().get("data", [])}
