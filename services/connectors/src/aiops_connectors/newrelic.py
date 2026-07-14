"""New Relic connector — entities, alerts, and NRQL queries."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

NRA_API = "https://api.newrelic.com/v2"
NERDGRAPH = "https://api.newrelic.com/graphql"


class NewRelicConnector(RestApiConnector):
    connector_type = "newrelic"
    default_base_url = NRA_API
    health_path = "/applications.json"
    auth_header = "Api-Key"
    auth_prefix = ""

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="applications",
                description="New Relic APM applications",
                actions=["list_applications", "get_application"],
            ),
            Capability(
                name="alerts",
                description="Alert policies and incidents",
                actions=["list_alert_policies", "list_incidents"],
            ),
            Capability(
                name="nrql",
                description="NRQL queries via NerdGraph",
                actions=["run_nrql"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_applications": self._list_apps,
            "get_application": self._get_app,
            "list_alert_policies": self._list_policies,
            "list_incidents": self._list_incidents,
            "run_nrql": self._run_nrql,
        }

    async def _list_apps(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/applications.json")
        return {"applications": data.get("applications", [])}

    async def _get_app(self, params: dict[str, Any]) -> dict[str, Any]:
        app_id = params["application_id"]
        data = await self._get_json(f"/applications/{app_id}.json")
        return {"application": data.get("application", data)}

    async def _list_policies(self, params: dict[str, Any]) -> dict[str, Any]:
        account_id = params.get("account_id")
        path = f"/alerts_policies.json"
        query_params = {"account_id": account_id} if account_id else None
        data = await self._get_json(path, params=query_params)
        return {"policies": data.get("policies", [])}

    async def _list_incidents(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/incidents.json")
        return {"incidents": data.get("incidents", [])}

    async def _run_nrql(self, params: dict[str, Any]) -> dict[str, Any]:
        account_id = params["account_id"]
        query = params["query"]
        gql = {
            "query": f"""
            {{
              actor {{
                account(id: {account_id}) {{
                  nrql(query: "{query}") {{
                    results
                  }}
                }}
              }}
            }}
            """
        }
        async with self._http_client() as client:
            resp = await client.post(
                NERDGRAPH,
                headers=self._headers({"Content-Type": "application/json"}),
                json=gql,
            )
            resp.raise_for_status()
            return {"results": resp.json()}
