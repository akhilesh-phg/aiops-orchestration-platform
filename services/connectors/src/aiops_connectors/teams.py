"""Microsoft Teams connector — channels, messages, and adaptive cards."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

GRAPH_API = "https://graph.microsoft.com/v1.0"


class TeamsConnector(RestApiConnector):
    connector_type = "teams"
    default_base_url = GRAPH_API
    health_path = "/me"
    auth_header = "Authorization"
    auth_prefix = "Bearer "

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="teams",
                description="Microsoft Teams and channels",
                actions=["list_teams", "list_channels"],
            ),
            Capability(
                name="messages",
                description="Channel messages and notifications",
                actions=["send_channel_message", "send_adaptive_card"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_teams": self._list_teams,
            "list_channels": self._list_channels,
            "send_channel_message": self._send_message,
            "send_adaptive_card": self._send_card,
        }

    async def _list_teams(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/me/joinedTeams")
        return {"teams": data.get("value", [])}

    async def _list_channels(self, params: dict[str, Any]) -> dict[str, Any]:
        team_id = params["team_id"]
        data = await self._get_json(f"/teams/{team_id}/channels")
        return {"channels": data.get("value", [])}

    async def _send_message(self, params: dict[str, Any]) -> dict[str, Any]:
        team_id = params["team_id"]
        channel_id = params["channel_id"]
        body = {"body": {"content": params["message"]}}
        result = await self._post_json(
            f"/teams/{team_id}/channels/{channel_id}/messages",
            body,
        )
        return {"message": result}

    async def _send_card(self, params: dict[str, Any]) -> dict[str, Any]:
        team_id = params["team_id"]
        channel_id = params["channel_id"]
        body = {
            "body": {
                "contentType": "html",
                "content": '<attachment id="card"></attachment>',
            },
            "attachments": [
                {
                    "id": "card",
                    "contentType": "application/vnd.microsoft.card.adaptive",
                    "content": params["card"],
                }
            ],
        }
        result = await self._post_json(
            f"/teams/{team_id}/channels/{channel_id}/messages",
            body,
        )
        return {"message": result}
