"""Grafana connector — dashboards, alerts, and datasources."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class GrafanaConnector(RestApiConnector):
    connector_type = "grafana"
    default_base_url = "http://localhost:3000/api"
    health_path = "/health"

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="dashboards",
                description="Dashboard search and retrieval",
                actions=["search_dashboards", "get_dashboard"],
            ),
            Capability(
                name="alerts",
                description="Alert rules and firing alerts",
                actions=["list_alert_rules", "list_firing_alerts"],
            ),
            Capability(
                name="datasources",
                description="Datasource inventory",
                actions=["list_datasources"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "search_dashboards": self._search_dashboards,
            "get_dashboard": self._get_dashboard,
            "list_alert_rules": self._list_alert_rules,
            "list_firing_alerts": self._list_firing,
            "list_datasources": self._list_datasources,
        }

    async def _search_dashboards(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"dashboards": await self._get_json("/search", {"query": params.get("query", "")})}

    async def _get_dashboard(self, params: dict[str, Any]) -> dict[str, Any]:
        uid = params["uid"]
        return {"dashboard": await self._get_json(f"/dashboards/uid/{uid}")}

    async def _list_alert_rules(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"rules": await self._get_json("/v1/provisioning/alert-rules")}

    async def _list_firing(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"alerts": await self._get_json("/alertmanager/grafana/api/v2/alerts")}

    async def _list_datasources(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"datasources": await self._get_json("/datasources")}
