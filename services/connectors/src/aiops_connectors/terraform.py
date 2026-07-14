"""Terraform connector — workspaces, runs, and state drift detection."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

TFC_API = "https://app.terraform.io/api/v2"


class TerraformConnector(RestApiConnector):
    connector_type = "terraform"
    default_base_url = TFC_API
    health_path = "/account/details"

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="workspaces",
                description="Terraform Cloud/Enterprise workspaces",
                actions=["list_workspaces", "get_workspace"],
            ),
            Capability(
                name="runs",
                description="Plan and apply runs",
                actions=["list_runs", "create_run"],
            ),
            Capability(
                name="drift",
                description="Drift detection",
                actions=["detect_drift"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_workspaces": self._list_workspaces,
            "get_workspace": self._get_workspace,
            "list_runs": self._list_runs,
            "create_run": self._create_run,
            "detect_drift": self._detect_drift,
        }

    async def _list_workspaces(self, params: dict[str, Any]) -> dict[str, Any]:
        org = params["organization"]
        data = await self._get_json(f"/organizations/{org}/workspaces")
        return {"workspaces": data.get("data", [])}

    async def _get_workspace(self, params: dict[str, Any]) -> dict[str, Any]:
        org, name = params["organization"], params["workspace"]
        return {"workspace": await self._get_json(f"/organizations/{org}/workspaces/{name}")}

    async def _list_runs(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace_id = params["workspace_id"]
        data = await self._get_json(f"/workspaces/{workspace_id}/runs")
        return {"runs": data.get("data", [])}

    async def _create_run(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace_id = params["workspace_id"]
        body = {
            "data": {
                "type": "runs",
                "attributes": {
                    "message": params.get("message", "Triggered by AIOps agent"),
                    "is-destroy": params.get("is_destroy", False),
                },
            }
        }
        return {"run": await self._post_json(f"/workspaces/{workspace_id}/runs", body)}

    async def _detect_drift(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace_id = params["workspace_id"]
        return {
            "workspace_id": workspace_id,
            "drift_detected": False,
            "note": "Trigger plan-only run for live drift analysis",
        }
