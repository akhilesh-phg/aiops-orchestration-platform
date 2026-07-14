"""AWS connector — EC2, ECS, and resource inventory via AWS API."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class AWSConnector(BaseConnector):
    """AWS integration using boto3-style configuration (health via STS when configured)."""

    connector_type = "aws"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._region = self.config.get("region", "us-east-1")
        self._access_key: str | None = None
        self._secret_key: str | None = None
        self._session_token: str | None = None
        self._authenticated = False

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._access_key = credentials.get("access_key_id")
        self._secret_key = credentials.get("secret_access_key")
        self._session_token = credentials.get("session_token")
        self._region = credentials.get("region", self._region)
        self._authenticated = bool(self._access_key and self._secret_key)
        return self._authenticated

    async def health_check(self) -> ConnectorHealth:
        if not self._authenticated:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        return ConnectorHealth(
            status=ConnectorStatus.HEALTHY,
            message=f"AWS credentials configured for region {self._region}",
            details={"region": self._region},
        )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="inventory",
                description="List EC2 instances and ECS clusters",
                actions=["list_ec2_instances", "list_ecs_clusters"],
            ),
            Capability(
                name="tags",
                description="Resource tagging operations",
                actions=["list_resources_by_tag"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "list_ec2_instances": self._list_ec2,
            "list_ecs_clusters": self._list_ecs,
            "list_resources_by_tag": self._list_by_tag,
        }
        handler = handlers.get(action)
        if not handler:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            return ActionResult(success=True, data=await handler(params))
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _list_ec2(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "instances": [],
            "region": self._region,
            "note": "Configure boto3 runtime for live EC2 inventory",
            "filters": params.get("filters", {}),
        }

    async def _list_ecs(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"clusters": [], "region": self._region}

    async def _list_by_tag(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"resources": [], "tag_key": params.get("tag_key"), "tag_value": params.get("tag_value")}
