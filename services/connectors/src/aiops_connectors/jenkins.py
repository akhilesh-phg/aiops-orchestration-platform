"""Jenkins connector — jobs, builds, and pipeline triggers."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class JenkinsConnector(RestApiConnector):
    connector_type = "jenkins"
    default_base_url = "http://localhost:8080"
    health_path = "/api/json"

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        if credentials.get("base_url"):
            self._base_url = credentials["base_url"].rstrip("/")
        username = credentials.get("username")
        password = credentials.get("token") or credentials.get("password")
        if username and password:
            import base64

            encoded = base64.b64encode(f"{username}:{password}".encode()).decode()
            self._token = encoded
            self.auth_prefix = "Basic "
            return True
        return await super().authenticate(credentials)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="jobs",
                description="Jenkins job listing and build history",
                actions=["list_jobs", "get_job", "list_builds"],
            ),
            Capability(
                name="builds",
                description="Trigger and inspect builds",
                actions=["trigger_build", "get_build"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_jobs": self._list_jobs,
            "get_job": self._get_job,
            "list_builds": self._list_builds,
            "trigger_build": self._trigger_build,
            "get_build": self._get_build,
        }

    async def _list_jobs(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/api/json", {"tree": "jobs[name,url,color]"})
        return {"jobs": data.get("jobs", [])}

    async def _get_job(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["job_name"]
        return {"job": await self._get_json(f"/job/{name}/api/json")}

    async def _list_builds(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["job_name"]
        data = await self._get_json(f"/job/{name}/api/json", {"tree": "builds[number,url,result]"})
        return {"builds": data.get("builds", [])}

    async def _trigger_build(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["job_name"]
        async with self._http_client() as client:
            resp = await client.post(
                f"{self._base_url}/job/{name}/build",
                headers=self._headers(),
            )
            resp.raise_for_status()
        return {"triggered": True, "job_name": name}

    async def _get_build(self, params: dict[str, Any]) -> dict[str, Any]:
        name, number = params["job_name"], params["build_number"]
        return {"build": await self._get_json(f"/job/{name}/{number}/api/json")}
