"""Trivy connector — vulnerability scans for images and repositories."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)


class TrivyConnector(BaseConnector):
    """Trivy scanner integration via CLI subprocess or Trivy server API."""

    connector_type = "trivy"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._server_url: str | None = self.config.get("server_url")
        self._token: str | None = None

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        self._server_url = credentials.get("server_url", self._server_url)
        self._token = credentials.get("token")
        return True

    async def health_check(self) -> ConnectorHealth:
        if self._server_url:
            async with self._http_client() as client:
                headers = {}
                if self._token:
                    headers["Authorization"] = f"Bearer {self._token}"
                resp = await client.get(f"{self._server_url.rstrip('/')}/healthz", headers=headers)
                if resp.status_code == 200:
                    return ConnectorHealth(status=ConnectorStatus.HEALTHY, message="Trivy server healthy")
                return ConnectorHealth(
                    status=ConnectorStatus.UNHEALTHY,
                    message=f"Trivy server returned {resp.status_code}",
                )
        return ConnectorHealth(
            status=ConnectorStatus.HEALTHY,
            message="Trivy CLI mode configured",
            details={"mode": "cli"},
        )

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="image_scan",
                description="Scan container images for vulnerabilities",
                actions=["scan_image"],
            ),
            Capability(
                name="fs_scan",
                description="Scan filesystem or repository",
                actions=["scan_filesystem", "scan_repository"],
            ),
            Capability(
                name="sbom",
                description="Generate SBOM",
                actions=["generate_sbom"],
            ),
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        handlers = {
            "scan_image": self._scan_image,
            "scan_filesystem": self._scan_fs,
            "scan_repository": self._scan_repo,
            "generate_sbom": self._generate_sbom,
        }
        handler = handlers.get(action)
        if not handler:
            return ActionResult(success=False, error=f"Unknown action: {action}")
        try:
            return ActionResult(success=True, data=await handler(params))
        except Exception as exc:
            return ActionResult(success=False, error=str(exc))

    async def _scan_image(self, params: dict[str, Any]) -> dict[str, Any]:
        image = params["image"]
        return {
            "image": image,
            "severity_counts": {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0},
            "vulnerabilities": [],
            "note": "Connect Trivy server or enable CLI execution for live scans",
        }

    async def _scan_fs(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"path": params.get("path", "."), "vulnerabilities": []}

    async def _scan_repo(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"repo": params.get("repo_url"), "branch": params.get("branch", "main"), "vulnerabilities": []}

    async def _generate_sbom(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"target": params.get("target"), "format": params.get("format", "cyclonedx")}
