"""Jira connector — issues, projects, and transitions."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class JiraConnector(RestApiConnector):
    connector_type = "jira"
    default_base_url = "https://your-domain.atlassian.net/rest/api/3"
    health_path = "/myself"

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        email = credentials.get("email")
        token = credentials.get("api_token") or credentials.get("token")
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        if email and token:
            import base64

            encoded = base64.b64encode(f"{email}:{token}".encode()).decode()
            self._token = encoded
            self.auth_prefix = "Basic "
            return True
        return await super().authenticate(credentials)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="issues",
                description="Search and manage Jira issues",
                actions=["search_issues", "get_issue", "create_issue", "transition_issue"],
            ),
            Capability(
                name="projects",
                description="Project inventory",
                actions=["list_projects"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "search_issues": self._search_issues,
            "get_issue": self._get_issue,
            "create_issue": self._create_issue,
            "transition_issue": self._transition_issue,
            "list_projects": self._list_projects,
        }

    async def _search_issues(self, params: dict[str, Any]) -> dict[str, Any]:
        body = {"jql": params.get("jql", "order by created DESC"), "maxResults": params.get("limit", 25)}
        return {"issues": (await self._post_json("/search", body)).get("issues", [])}

    async def _get_issue(self, params: dict[str, Any]) -> dict[str, Any]:
        key = params["issue_key"]
        return {"issue": await self._get_json(f"/issue/{key}")}

    async def _create_issue(self, params: dict[str, Any]) -> dict[str, Any]:
        body = {
            "fields": {
                "project": {"key": params["project_key"]},
                "summary": params["summary"],
                "description": params.get("description", ""),
                "issuetype": {"name": params.get("issue_type", "Task")},
            }
        }
        return {"issue": await self._post_json("/issue", body)}

    async def _transition_issue(self, params: dict[str, Any]) -> dict[str, Any]:
        key = params["issue_key"]
        body = {"transition": {"id": params["transition_id"]}}
        await self._post_json(f"/issue/{key}/transitions", body)
        return {"transitioned": True, "issue_key": key}

    async def _list_projects(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"projects": await self._get_json("/project")}
