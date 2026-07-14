"""Kubernetes connector — pods, deployments, events."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class KubernetesConnector(BaseConnector):
    connector_type = "kubernetes"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._kubeconfig: str | None = None
        self._namespace: str = self.config.get("default_namespace", "default")

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._kubeconfig = credentials.get("kubeconfig")
        if not self._kubeconfig:
            return False
        try:
            await self._list_pods({"namespace": self._namespace, "limit": 1})
            return True
        except Exception:
            return False

    def _write_kubeconfig(self) -> str:
        if not self._kubeconfig:
            raise RuntimeError("Not authenticated")
        fd, path = tempfile.mkstemp(suffix=".kubeconfig")
        Path(path).write_text(self._kubeconfig)
        return path

    async def _get_api_client(self):
        from kubernetes_asyncio import client, config

        kubeconfig_path = self._write_kubeconfig()
        await config.load_kube_config(config_file=kubeconfig_path)
        return client.CoreV1Api(), client.AppsV1Api()

    async def health_check(self) -> ConnectorHealth:
        if not self._kubeconfig:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message="Not authenticated")
        try:
            core, _ = await self._get_api_client()
            await core.list_namespace(limit=1)
            return ConnectorHealth(status=ConnectorStatus.HEALTHY, message="Kubernetes API reachable")
        except Exception as exc:
            return ConnectorHealth(status=ConnectorStatus.UNHEALTHY, message=str(exc))

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="workloads",
                description="Inspect pods and deployments",
                actions=["list_pods", "list_deployments", "get_events"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "list_pods": self._list_pods,
            "list_deployments": self._list_deployments,
            "get_events": self._get_events,
        }
        handler = handlers.get(action)
        if handler is None:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            data = await handler(params)
            return ActionResult(success=True, data=data)
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _list_pods(self, params: dict[str, Any]) -> dict[str, Any]:
        namespace = params.get("namespace", self._namespace)
        core, _ = await self._get_api_client()
        result = await core.list_namespaced_pod(
            namespace=namespace,
            limit=params.get("limit", 50),
        )
        pods = [
            {
                "name": p.metadata.name,
                "namespace": p.metadata.namespace,
                "phase": p.status.phase,
                "ready": sum(1 for c in (p.status.container_statuses or []) if c.ready),
            }
            for p in result.items
        ]
        return {"pods": pods}

    async def _list_deployments(self, params: dict[str, Any]) -> dict[str, Any]:
        namespace = params.get("namespace", self._namespace)
        _, apps = await self._get_api_client()
        result = await apps.list_namespaced_deployment(
            namespace=namespace,
            limit=params.get("limit", 50),
        )
        deployments = [
            {
                "name": d.metadata.name,
                "namespace": d.metadata.namespace,
                "replicas": d.spec.replicas,
                "ready_replicas": d.status.ready_replicas or 0,
            }
            for d in result.items
        ]
        return {"deployments": deployments}

    async def _get_events(self, params: dict[str, Any]) -> dict[str, Any]:
        namespace = params.get("namespace", self._namespace)
        core, _ = await self._get_api_client()
        result = await core.list_namespaced_event(
            namespace=namespace,
            limit=params.get("limit", 50),
        )
        events = [
            {
                "type": e.type,
                "reason": e.reason,
                "message": e.message,
                "involved_object": e.involved_object.name if e.involved_object else None,
            }
            for e in result.items
        ]
        return {"events": events}
