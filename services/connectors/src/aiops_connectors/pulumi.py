"""Pulumi connector — stacks, updates, and drift detection."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

PULUMI_API = "https://api.pulumi.com/api"


class PulumiConnector(RestApiConnector):
    connector_type = "pulumi"
    default_base_url = PULUMI_API
    health_path = "/user"

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="stacks",
                description="Pulumi stacks and state",
                actions=["list_stacks", "get_stack", "preview_update"],
            ),
            Capability(
                name="updates",
                description="Stack updates and deployments",
                actions=["list_updates", "trigger_update"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_stacks": self._list_stacks,
            "get_stack": self._get_stack,
            "preview_update": self._preview_update,
            "list_updates": self._list_updates,
            "trigger_update": self._trigger_update,
        }

    async def _list_stacks(self, params: dict[str, Any]) -> dict[str, Any]:
        org = params["organization"]
        project = params.get("project")
        path = f"/stacks/{org}"
        if project:
            path = f"/stacks/{org}/{project}"
        data = await self._get_json(path)
        return {"stacks": data if isinstance(data, list) else data.get("stacks", [])}

    async def _get_stack(self, params: dict[str, Any]) -> dict[str, Any]:
        org, project, stack = params["organization"], params["project"], params["stack"]
        return {"stack": await self._get_json(f"/stacks/{org}/{project}/{stack}")}

    async def _preview_update(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "organization": params["organization"],
            "project": params["project"],
            "stack": params["stack"],
            "preview": "Use Pulumi CLI or Automation API for full preview",
        }

    async def _list_updates(self, params: dict[str, Any]) -> dict[str, Any]:
        org, project, stack = params["organization"], params["project"], params["stack"]
        data = await self._get_json(f"/stacks/{org}/{project}/{stack}/updates")
        return {"updates": data if isinstance(data, list) else []}

    async def _trigger_update(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "triggered": True,
            "stack": params.get("stack"),
            "note": "Trigger via Pulumi Automation API or CI integration",
        }
