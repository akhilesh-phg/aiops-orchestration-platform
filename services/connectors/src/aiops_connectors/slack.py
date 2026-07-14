"""Slack connector — messaging and channel operations."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)

SLACK_API = "https://slack.com/api"


class SlackConnector(BaseConnector):
    connector_type = "slack"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._bot_token: str | None = None

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._bot_token}",
            "Content-Type": "application/json; charset=utf-8",
        }

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._bot_token = credentials.get("bot_token") or credentials.get("token")
        if not self._bot_token:
            return False
        health = await self.health_check()
        return health.status == ConnectorStatus.HEALTHY

    async def health_check(self) -> ConnectorHealth:
        if not self._bot_token:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        async with self._http_client() as client:
            resp = await client.post(f"{SLACK_API}/auth.test", headers=self._headers())
            data = resp.json()
            if data.get("ok"):
                return ConnectorHealth(
                    status=ConnectorStatus.HEALTHY,
                    message=f"Connected as {data.get('user')}",
                    details={"team": data.get("team")},
                )
            return ConnectorHealth(
                status=ConnectorStatus.UNHEALTHY,
                message=data.get("error", "auth.test failed"),
            )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="messaging",
                description="Post messages to channels",
                actions=["post_message", "list_channels"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "post_message": self._post_message,
            "list_channels": self._list_channels,
        }
        handler = handlers.get(action)
        if handler is None:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            data = await handler(params)
            return ActionResult(success=True, data=data)
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _post_message(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.post(
                f"{SLACK_API}/chat.postMessage",
                headers=self._headers(),
                json={
                    "channel": params["channel"],
                    "text": params["text"],
                    "blocks": params.get("blocks"),
                },
            )
            data = resp.json()
            if not data.get("ok"):
                raise RuntimeError(data.get("error", "post_message failed"))
            return data

    async def _list_channels(self, params: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.get(
                f"{SLACK_API}/conversations.list",
                headers=self._headers(),
                params={
                    "types": params.get("types", "public_channel,private_channel"),
                    "limit": params.get("limit", 100),
                },
            )
            data = resp.json()
            if not data.get("ok"):
                raise RuntimeError(data.get("error", "conversations.list failed"))
            return data
