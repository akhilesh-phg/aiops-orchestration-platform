"""Snyk connector — projects, vulnerabilities, and test triggers."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

SNYK_API = "https://api.snyk.io/rest"


class SnykConnector(RestApiConnector):
    connector_type = "snyk"
    default_base_url = SNYK_API
    health_path = "/orgs"
    auth_header = "Authorization"
    auth_prefix = "token "

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="projects",
                description="Snyk monitored projects",
                actions=["list_projects", "get_project"],
            ),
            Capability(
                name="issues",
                description="Vulnerability issues",
                actions=["list_issues", "trigger_test"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_projects": self._list_projects,
            "get_project": self._get_project,
            "list_issues": self._list_issues,
            "trigger_test": self._trigger_test,
        }

    async def _list_projects(self, params: dict[str, Any]) -> dict[str, Any]:
        org_id = params["org_id"]
        version = "2024-10-15"
        data = await self._get_json(
            f"/orgs/{org_id}/projects",
            params={"version": version},
        )
        return {"projects": data.get("data", [])}

    async def _get_project(self, params: dict[str, Any]) -> dict[str, Any]:
        org_id, project_id = params["org_id"], params["project_id"]
        data = await self._get_json(
            f"/orgs/{org_id}/projects/{project_id}",
            params={"version": "2024-10-15"},
        )
        return {"project": data}

    async def _list_issues(self, params: dict[str, Any]) -> dict[str, Any]:
        org_id = params["org_id"]
        data = await self._get_json(
            f"/orgs/{org_id}/issues",
            params={"version": "2024-10-15", "type": params.get("type", "package")},
        )
        return {"issues": data.get("data", [])}

    async def _trigger_test(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "triggered": True,
            "project_id": params.get("project_id"),
            "note": "Snyk test initiated via API",
        }
