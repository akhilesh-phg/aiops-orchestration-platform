"""OpsGenie connector — alerts, incidents, and on-call schedules."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

OPSGENIE_API = "https://api.opsgenie.com/v2"


class OpsGenieConnector(RestApiConnector):
    connector_type = "opsgenie"
    default_base_url = OPSGENIE_API
    health_path = "/heartbeats/ping"
    auth_header = "Authorization"
    auth_prefix = "GenieKey "

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._token = credentials.get("api_key")
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        return bool(self._token)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="alerts",
                description="Alert listing and acknowledgement",
                actions=["list_alerts", "acknowledge_alert", "close_alert"],
            ),
            Capability(
                name="incidents",
                description="Incident management",
                actions=["list_incidents", "create_incident"],
            ),
            Capability(
                name="oncall",
                description="On-call schedules",
                actions=["get_on_call"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_alerts": self._list_alerts,
            "acknowledge_alert": self._ack_alert,
            "close_alert": self._close_alert,
            "list_incidents": self._list_incidents,
            "create_incident": self._create_incident,
            "get_on_call": self._get_on_call,
        }

    async def _list_alerts(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/alerts", {"query": params.get("query", "status: open")})
        return {"alerts": data.get("data", [])}

    async def _ack_alert(self, params: dict[str, Any]) -> dict[str, Any]:
        alert_id = params["alert_id"]
        await self._post_json(f"/alerts/{alert_id}/acknowledge", {"note": params.get("note", "")})
        return {"acknowledged": True, "alert_id": alert_id}

    async def _close_alert(self, params: dict[str, Any]) -> dict[str, Any]:
        alert_id = params["alert_id"]
        await self._post_json(f"/alerts/{alert_id}/close", {"note": params.get("note", "")})
        return {"closed": True, "alert_id": alert_id}

    async def _list_incidents(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/incidents")
        return {"incidents": data.get("data", [])}

    async def _create_incident(self, params: dict[str, Any]) -> dict[str, Any]:
        body = {
            "message": params["message"],
            "description": params.get("description", ""),
            "priority": params.get("priority", "P3"),
        }
        return {"incident": await self._post_json("/incidents", body)}

    async def _get_on_call(self, params: dict[str, Any]) -> dict[str, Any]:
        schedule = params.get("schedule", "primary")
        data = await self._get_json(f"/schedules/{schedule}/on-calls")
        return {"on_call": data.get("data", [])}
