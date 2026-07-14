"""Azure connector — subscriptions, resource groups, and AKS clusters."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class AzureConnector(BaseConnector):
    connector_type = "azure"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._subscription_id: str | None = self.config.get("subscription_id")
        self._tenant_id: str | None = None
        self._client_id: str | None = None
        self._client_secret: str | None = None
        self._authenticated = False

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._tenant_id = credentials.get("tenant_id")
        self._client_id = credentials.get("client_id")
        self._client_secret = credentials.get("client_secret")
        self._subscription_id = credentials.get("subscription_id", self._subscription_id)
        self._authenticated = bool(self._tenant_id and self._client_id and self._client_secret)
        return self._authenticated

    async def health_check(self) -> ConnectorHealth:
        if not self._authenticated:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        return ConnectorHealth(
            status=ConnectorStatus.HEALTHY,
            message="Azure service principal configured",
            details={"subscription_id": self._subscription_id},
        )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="resources",
                description="Resource groups and VMs",
                actions=["list_resource_groups", "list_vms"],
            ),
            Capability(
                name="kubernetes",
                description="AKS cluster inventory",
                actions=["list_aks_clusters"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "list_resource_groups": self._list_rgs,
            "list_vms": self._list_vms,
            "list_aks_clusters": self._list_aks,
        }
        handler = handlers.get(action)
        if not handler:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            return ActionResult(success=True, data=await handler(params))
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _list_rgs(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"resource_groups": [], "subscription_id": self._subscription_id}

    async def _list_vms(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"vms": [], "resource_group": params.get("resource_group")}

    async def _list_aks(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"clusters": [], "resource_group": params.get("resource_group")}
