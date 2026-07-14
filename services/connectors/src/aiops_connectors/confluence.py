"""Confluence connector — spaces, pages, and documentation updates."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class ConfluenceConnector(RestApiConnector):
    connector_type = "confluence"
    default_base_url = "https://localhost.atlassian.net/wiki/rest/api"
    health_path = "/space"
    auth_header = "Authorization"
    auth_prefix = "Basic "

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        import base64

        email = credentials.get("email")
        token = credentials.get("token") or credentials.get("api_token")
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        if email and token:
            encoded = base64.b64encode(f"{email}:{token}".encode()).decode()
            self._token = encoded
            return True
        return await super().authenticate(credentials)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="spaces",
                description="Confluence spaces",
                actions=["list_spaces", "get_space"],
            ),
            Capability(
                name="pages",
                description="Page read and write",
                actions=["list_pages", "get_page", "create_page", "update_page"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_spaces": self._list_spaces,
            "get_space": self._get_space,
            "list_pages": self._list_pages,
            "get_page": self._get_page,
            "create_page": self._create_page,
            "update_page": self._update_page,
        }

    async def _list_spaces(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/space", params={"limit": params.get("limit", 25)})
        return {"spaces": data.get("results", [])}

    async def _get_space(self, params: dict[str, Any]) -> dict[str, Any]:
        key = params["space_key"]
        return {"space": await self._get_json(f"/space/{key}")}

    async def _list_pages(self, params: dict[str, Any]) -> dict[str, Any]:
        space = params["space_key"]
        cql = f"space={space} and type=page"
        data = await self._get_json("/content/search", params={"cql": cql, "limit": 25})
        return {"pages": data.get("results", [])}

    async def _get_page(self, params: dict[str, Any]) -> dict[str, Any]:
        page_id = params["page_id"]
        return {"page": await self._get_json(f"/content/{page_id}", params={"expand": "body.storage"})}

    async def _create_page(self, params: dict[str, Any]) -> dict[str, Any]:
        body = {
            "type": "page",
            "title": params["title"],
            "space": {"key": params["space_key"]},
            "body": {"storage": {"value": params["content"], "representation": "storage"}},
        }
        if params.get("parent_id"):
            body["ancestors"] = [{"id": params["parent_id"]}]
        return {"page": await self._post_json("/content", body)}

    async def _update_page(self, params: dict[str, Any]) -> dict[str, Any]:
        page_id = params["page_id"]
        body = {
            "version": {"number": params["version"]},
            "title": params.get("title"),
            "type": "page",
            "body": {"storage": {"value": params["content"], "representation": "storage"}},
        }
        return {"page": await self._put_json(f"/content/{page_id}", body)}

    async def _put_json(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        async with self._http_client() as client:
            resp = await client.put(
                f"{self._base_url}{path}",
                headers=self._headers({"Content-Type": "application/json"}),
                json=body,
            )
            resp.raise_for_status()
            return resp.json() if resp.content else {}
