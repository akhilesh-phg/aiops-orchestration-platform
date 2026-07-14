"""Notion connector — databases, pages, and documentation sync."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector

NOTION_API = "https://api.notion.com/v1"


class NotionConnector(RestApiConnector):
    connector_type = "notion"
    default_base_url = NOTION_API
    health_path = "/users/me"
    auth_header = "Authorization"
    auth_prefix = "Bearer "

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = super()._headers(extra)
        headers["Notion-Version"] = "2022-06-28"
        return headers

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="databases",
                description="Notion databases",
                actions=["list_databases", "query_database"],
            ),
            Capability(
                name="pages",
                description="Notion pages",
                actions=["get_page", "create_page", "update_page"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_databases": self._list_databases,
            "query_database": self._query_database,
            "get_page": self._get_page,
            "create_page": self._create_page,
            "update_page": self._update_page,
        }

    async def _list_databases(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._post_json("/search", {"filter": {"property": "object", "value": "database"}})
        return {"databases": data.get("results", [])}

    async def _query_database(self, params: dict[str, Any]) -> dict[str, Any]:
        db_id = params["database_id"]
        body: dict[str, Any] = {}
        if params.get("filter"):
            body["filter"] = params["filter"]
        data = await self._post_json(f"/databases/{db_id}/query", body)
        return {"results": data.get("results", [])}

    async def _get_page(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"page": await self._get_json(f"/pages/{params['page_id']}")}

    async def _create_page(self, params: dict[str, Any]) -> dict[str, Any]:
        body: dict[str, Any] = {
            "parent": params["parent"],
            "properties": params.get("properties", {}),
        }
        if params.get("children"):
            body["children"] = params["children"]
        return {"page": await self._post_json("/pages", body)}

    async def _update_page(self, params: dict[str, Any]) -> dict[str, Any]:
        page_id = params["page_id"]
        body = {"properties": params.get("properties", {})}
        return {"page": await self._patch_json(f"/pages/{page_id}", body)}

    async def _patch_json(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.patch(
                f"{self._base_url}{path}",
                headers=self._headers({"Content-Type": "application/json"}),
                json=body,
            )
            resp.raise_for_status()
            return resp.json() if resp.content else {}
