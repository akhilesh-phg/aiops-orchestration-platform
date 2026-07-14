"""Spinnaker connector — applications, pipelines, and executions."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class SpinnakerConnector(RestApiConnector):
    connector_type = "spinnaker"
    default_base_url = "http://localhost:8084"
    health_path = "/applications"

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="applications",
                description="Spinnaker applications",
                actions=["list_applications", "get_application"],
            ),
            Capability(
                name="pipelines",
                description="Pipeline definitions and executions",
                actions=["list_pipelines", "trigger_pipeline", "get_execution"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_applications": self._list_apps,
            "get_application": self._get_app,
            "list_pipelines": self._list_pipelines,
            "trigger_pipeline": self._trigger_pipeline,
            "get_execution": self._get_execution,
        }

    async def _list_apps(self, params: dict[str, Any]) -> dict[str, Any]:
        data = await self._get_json("/applications")
        return {"applications": data if isinstance(data, list) else []}

    async def _get_app(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["application"]
        return {"application": await self._get_json(f"/applications/{name}")}

    async def _list_pipelines(self, params: dict[str, Any]) -> dict[str, Any]:
        app = params["application"]
        data = await self._get_json(f"/applications/{app}/pipelineConfigs")
        return {"pipelines": data if isinstance(data, list) else []}

    async def _trigger_pipeline(self, params: dict[str, Any]) -> dict[str, Any]:
        app = params["application"]
        pipeline = params["pipeline"]
        body = {
            "type": "manual",
            "parameters": params.get("parameters", {}),
        }
        result = await self._post_json(
            f"/pipelines/{app}/{pipeline}",
            body,
        )
        return {"execution": result}

    async def _get_execution(self, params: dict[str, Any]) -> dict[str, Any]:
        execution_id = params["execution_id"]
        return {"execution": await self._get_json(f"/executions/{execution_id}")}
