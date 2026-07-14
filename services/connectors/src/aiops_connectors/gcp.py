"""GCP connector — GCE, GKE, and project resource inventory."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class GCPConnector(BaseConnector):
    connector_type = "gcp"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._project_id: str | None = self.config.get("project_id")
        self._service_account_json: dict[str, Any] | None = None
        self._authenticated = False

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._project_id = credentials.get("project_id", self._project_id)
        self._service_account_json = credentials.get("service_account_json")
        self._authenticated = bool(self._project_id)
        return self._authenticated

    async def health_check(self) -> ConnectorHealth:
        if not self._authenticated:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        return ConnectorHealth(
            status=ConnectorStatus.HEALTHY,
            message=f"GCP project {self._project_id} configured",
            details={"project_id": self._project_id},
        )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="compute",
                description="GCE instances and GKE clusters",
                actions=["list_instances", "list_gke_clusters"],
            ),
            Capability(
                name="billing",
                description="Billing export summaries",
                actions=["get_billing_summary"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "list_instances": self._list_instances,
            "list_gke_clusters": self._list_gke,
            "get_billing_summary": self._billing_summary,
        }
        handler = handlers.get(action)
        if not handler:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            return ActionResult(success=True, data=await handler(params))
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _list_instances(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"instances": [], "project_id": self._project_id, "zone": params.get("zone")}

    async def _list_gke(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"clusters": [], "project_id": self._project_id, "location": params.get("location")}

    async def _billing_summary(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"project_id": self._project_id, "period_days": params.get("period_days", 30)}
