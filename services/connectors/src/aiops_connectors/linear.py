"""Linear connector — issues, teams, and cycles via GraphQL API."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

LINEAR_API = "https://api.linear.app/graphql"


class LinearConnector(RestApiConnector):
    connector_type = "linear"
    default_base_url = LINEAR_API
    health_path = ""

    async def health_check(self):
        from aiops_shared.connectors.types import ConnectorHealth, ConnectorStatus

        if not self._token:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        try:
            await self._graphql("{ viewer { id name } }")
            return ConnectorHealth(status=ConnectorStatus.HEALTHY, message="Linear API reachable")
        except Exception as exc:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message=str(exc))

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="issues",
                description="Linear issue operations",
                actions=["list_issues", "create_issue", "update_issue"],
            ),
            Capability(
                name="teams",
                description="Team inventory",
                actions=["list_teams"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_issues": self._list_issues,
            "create_issue": self._create_issue,
            "update_issue": self._update_issue,
            "list_teams": self._list_teams,
        }

    async def _graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.post(
                self._base_url,
                headers=self._headers({"Content-Type": "application/json"}),
                json={"query": query, "variables": variables or {}},
            )
            resp.raise_for_status()
            payload = resp.json()
            if payload.get("errors"):
                raise RuntimeError(str(payload["errors"]))
            return payload.get("data", {})

    async def _list_issues(self, params: dict[str, Any]) -> dict[str, Any]:
        team_id = params.get("team_id")
        filter_clause = f', filter: {{ team: {{ id: {{ eq: "{team_id}" }} }} }}' if team_id else ""
        query = f"{{ issues(first: {params.get('limit', 25)}{filter_clause}) {{ nodes {{ id title state {{ name }} }} }} }}"
        data = await self._graphql(query)
        return {"issues": data.get("issues", {}).get("nodes", [])}

    async def _create_issue(self, params: dict[str, Any]) -> dict[str, Any]:
        mutation = """
        mutation($title: String!, $teamId: String!, $description: String) {
          issueCreate(input: { title: $title, teamId: $teamId, description: $description }) {
            issue { id title }
          }
        }
        """
        data = await self._graphql(
            mutation,
            {
                "title": params["title"],
                "teamId": params["team_id"],
                "description": params.get("description", ""),
            },
        )
        return {"issue": data.get("issueCreate", {}).get("issue")}

    async def _update_issue(self, params: dict[str, Any]) -> dict[str, Any]:
        mutation = """
        mutation($id: String!, $title: String) {
          issueUpdate(id: $id, input: { title: $title }) {
            issue { id title }
          }
        }
        """
        data = await self._graphql(mutation, {"id": params["issue_id"], "title": params.get("title")})
        return {"issue": data.get("issueUpdate", {}).get("issue")}

    async def _list_teams(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._graphql("{ teams { nodes { id name key } } }")
        return {"teams": data.get("teams", {}).get("nodes", [])}
