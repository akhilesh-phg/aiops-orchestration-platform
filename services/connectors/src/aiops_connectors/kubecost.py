"""Kubecost connector — allocation, assets, and cost recommendations."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class KubecostConnector(RestApiConnector):
    connector_type = "kubecost"
    default_base_url = "http://kubecost-cost-analyzer.kubecost:9090"
    health_path = "/model/healthz"

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        token = credentials.get("token")
        if token:
            self._token = token
        return True

    async def health_check(self):
        from aiops_shared.connectors.types import ConnectorHealth, ConnectorStatus

        try:
            async with self._http_client() as client:
                resp = await client.get(f"{self._base_url}{self.health_path}")
                if resp.status_code < 400:
                    return ConnectorHealth(
                        status=ConnectorStatus.HEALTHY,
                        message="Kubecost API reachable",
                    )
        except Exception as exc:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message=str(exc))
        return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Kubecost unreachable")

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="allocation",
                description="Cost allocation by namespace, deployment, label",
                actions=["get_allocation", "get_assets"],
            ),
            Capability(
                name="recommendations",
                description="Rightsizing and savings recommendations",
                actions=["get_savings", "get_abandoned_workloads"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "get_allocation": self._get_allocation,
            "get_assets": self._get_assets,
            "get_savings": self._get_savings,
            "get_abandoned_workloads": self._get_abandoned,
        }

    async def _get_allocation(self, params: dict[str, Any]) -> dict[str, Any]:
        query = {
            "window": params.get("window", "7d"),
            "aggregate": params.get("aggregate", "namespace"),
        }
        data = await self._get_json("/model/allocation", params=query)
        return {"allocation": data}

    async def _get_assets(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/model/assets", params={"window": params.get("window", "7d")})
        return {"assets": data}

    async def _get_savings(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/model/savings")
        return {"savings": data}

    async def _get_abandoned(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/model/abandonedWorkloads")
        return {"abandoned_workloads": data}
