"""Bitbucket connector — repos, pipelines, pull requests."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

BITBUCKET_API = "https://api.bitbucket.org/2.0"


class BitbucketConnector(RestApiConnector):
    connector_type = "bitbucket"
    default_base_url = BITBUCKET_API
    health_path = "/user"

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="repositories",
                description="List and inspect Bitbucket repositories",
                actions=["list_repos", "get_repo"],
            ),
            Capability(
                name="pipelines",
                description="Pipeline runs and triggers",
                actions=["list_pipelines", "trigger_pipeline"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_repos": self._list_repos,
            "get_repo": self._get_repo,
            "list_pipelines": self._list_pipelines,
            "trigger_pipeline": self._trigger_pipeline,
        }

    async def _list_repos(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace = params["workspace"]
        data = await self._get_json(f"/repositories/{workspace}", {"pagelen": params.get("per_page", 30)})
        return {"repos": data.get("values", [])}

    async def _get_repo(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace, repo = params["workspace"], params["repo"]
        return {"repo": await self._get_json(f"/repositories/{workspace}/{repo}")}

    async def _list_pipelines(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace, repo = params["workspace"], params["repo"]
        data = await self._get_json(f"/repositories/{workspace}/{repo}/pipelines/")
        return {"pipelines": data.get("values", [])}

    async def _trigger_pipeline(self, params: dict[str, Any]) -> dict[str, Any]:
        workspace, repo = params["workspace"], params["repo"]
        target = params.get("target", {"ref_type": "branch", "ref_name": "main", "type": "pipeline_ref_target"})
        result = await self._post_json(
            f"/repositories/{workspace}/{repo}/pipelines/",
            {"target": target},
        )
        return {"pipeline": result}
