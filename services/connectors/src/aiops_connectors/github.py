"""GitHub connector — repos, workflow runs, workflow dispatch."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)

GITHUB_API = "https://api.github.com"


class GitHubConnector(BaseConnector):
    connector_type = "github"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._token: str | None = None
        self._base_url = self.config.get("base_url", GITHUB_API)

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._token = credentials.get("token") or credentials.get("pat")
        if not self._token:
            return False
        async with self._http_client() as client:
            resp = await client.get(f"{self._base_url}/user", headers=self._headers())
            return resp.status_code == 200

    async def health_check(self) -> ConnectorHealth:
        if not self._token:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        async with self._http_client() as client:
            resp = await client.get(f"{self._base_url}/rate_limit", headers=self._headers())
            if resp.status_code == 200:
                return ConnectorHealth(status=ConnectorStatus.HEALTHY, message="GitHub API reachable")
            return ConnectorHealth(
                status=ConnectorStatus.UNHEALTHY,
                message=f"GitHub API returned {resp.status_code}",
            )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="repositories",
                description="List and inspect repositories",
                actions=["list_repos", "get_repo"],
            ),
            Capability(
                name="workflows",
                description="CI/CD workflow operations",
                actions=["list_workflow_runs", "trigger_workflow"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "list_repos": self._list_repos,
            "get_repo": self._get_repo,
            "list_workflow_runs": self._list_workflow_runs,
            "trigger_workflow": self._trigger_workflow,
        }
        handler = handlers.get(action)
        if handler is None:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            data = await handler(params)
            return ActionResult(success=True, data=data)
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _list_repos(self, params: dict[str, Any]) -> dict[str, Any]:
        org = params.get("org")
        path = f"/orgs/{org}/repos" if org else "/user/repos"
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}{path}",
                headers=self._headers(),
                params={"per_page": params.get("per_page", 30)},
            )
            resp.raise_for_status()
            return {"repos": resp.json()}

    async def _get_repo(self, params: dict[str, Any]) -> dict[str, Any]:
        owner, repo = params["owner"], params["repo"]
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}/repos/{owner}/{repo}",
                headers=self._headers(),
            )
            resp.raise_for_status()
            return {"repo": resp.json()}

    async def _list_workflow_runs(self, params: dict[str, Any]) -> dict[str, Any]:
        owner, repo = params["owner"], params["repo"]
        async with self._http_client() as client:
            resp = await client.get(
                f"{self._base_url}/repos/{owner}/{repo}/actions/runs",
                headers=self._headers(),
                params={"per_page": params.get("per_page", 10)},
            )
            resp.raise_for_status()
            return {"workflow_runs": resp.json()}

    async def _trigger_workflow(self, params: dict[str, Any]) -> dict[str, Any]:
        owner, repo = params["owner"], params["repo"]
        workflow_id = params["workflow_id"]
        ref = params.get("ref", "main")
        async with self._http_client() as client:
            resp = await client.post(
                f"{self._base_url}/repos/{owner}/{repo}/actions/workflows/{workflow_id}/dispatches",
                headers=self._headers(),
                json={"ref": ref, "inputs": params.get("inputs", {})},
            )
            resp.raise_for_status()
            return {"triggered": True, "ref": ref}
