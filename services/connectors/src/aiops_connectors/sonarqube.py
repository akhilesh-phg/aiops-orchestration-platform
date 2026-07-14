"""SonarQube connector — projects, quality gates, and measures."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class SonarQubeConnector(RestApiConnector):
    connector_type = "sonarqube"
    default_base_url = "http://localhost:9000/api"
    health_path = "/system/health"
    auth_header = "Authorization"
    auth_prefix = "Bearer "

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="projects",
                description="SonarQube projects",
                actions=["list_projects", "get_project", "search_projects"],
            ),
            Capability(
                name="quality",
                description="Quality gates and measures",
                actions=["get_quality_gate_status", "get_measures"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_projects": self._list_projects,
            "get_project": self._get_project,
            "search_projects": self._search_projects,
            "get_quality_gate_status": self._qg_status,
            "get_measures": self._get_measures,
        }

    async def _list_projects(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/projects/search", params={"ps": params.get("page_size", 50)})
        return {"projects": data.get("components", [])}

    async def _search_projects(self, params: dict[str, Any]) -> dict[str, Any]:
        return await self._list_projects(params)

    async def _get_project(self, params: dict[str, Any]) -> dict[str, Any]:
        key = params["project_key"]
        data = await self._get_json("/projects/search", params={"projects": key})
        components = data.get("components", [])
        return {"project": components[0] if components else None}

    async def _qg_status(self, params: dict[str, Any]) -> dict[str, Any]:
        key = params["project_key"]
        data = await self._get_json("/qualitygates/project_status", params={"projectKey": key})
        return {"status": data}

    async def _get_measures(self, params: dict[str, Any]) -> dict[str, Any]:
        key = params["project_key"]
        metrics = params.get("metrics", "bugs,vulnerabilities,code_smells,coverage")
        data = await self._get_json(
            "/measures/component",
            params={"component": key, "metricKeys": metrics},
        )
        return {"measures": data}
