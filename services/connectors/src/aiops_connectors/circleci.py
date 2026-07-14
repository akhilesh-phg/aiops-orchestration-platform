"""CircleCI connector — pipelines, workflows, and build triggers."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

CIRCLECI_API = "https://circleci.com/api/v2"


class CircleCIConnector(RestApiConnector):
    connector_type = "circleci"
    default_base_url = CIRCLECI_API
    health_path = "/me"
    auth_header = "Circle-Token"
    auth_prefix = ""

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="projects",
                description="CircleCI projects",
                actions=["list_projects", "get_project"],
            ),
            Capability(
                name="pipelines",
                description="Pipeline runs and workflows",
                actions=["list_pipelines", "trigger_pipeline"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_projects": self._list_projects,
            "get_project": self._get_project,
            "list_pipelines": self._list_pipelines,
            "trigger_pipeline": self._trigger_pipeline,
        }

    async def _list_projects(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/project", params={"owner": params.get("owner")})
        return {"projects": data.get("items", [])}

    async def _get_project(self, params: dict[str, Any]) -> dict[str, Any]:
        slug = params["project_slug"]
        return {"project": await self._get_json(f"/project/{slug}")}

    async def _list_pipelines(self, params: dict[str, Any]) -> dict[str, Any]:
        slug = params["project_slug"]
        data = await self._get_json(f"/project/{slug}/pipeline")
        return {"pipelines": data.get("items", [])}

    async def _trigger_pipeline(self, params: dict[str, Any]) -> dict[str, Any]:
        slug = params["project_slug"]
        branch = params.get("branch", "main")
        body = {"branch": branch, "parameters": params.get("parameters", {})}
        return {"pipeline": await self._post_json(f"/project/{slug}/pipeline", body)}
