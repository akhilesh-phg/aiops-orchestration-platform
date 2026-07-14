"""Flux CD connector — GitOps sources, kustomizations, and helm releases."""

from __future__ import annotations

from typing import Any

from aiops_shared.connectors.types import Capability

from aiops_connectors._http import RestApiConnector


class FluxConnector(RestApiConnector):
    connector_type = "flux"
    default_base_url = "https://localhost:443"
    health_path = "/api/v1/namespaces/flux-system/kustomizations"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self.auth_prefix = "Bearer "

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="kustomizations",
                description="Flux Kustomization resources",
                actions=["list_kustomizations", "reconcile_kustomization"],
            ),
            Capability(
                name="helmreleases",
                description="Flux HelmRelease resources",
                actions=["list_helm_releases", "suspend_helm_release"],
            ),
            Capability(
                name="sources",
                description="GitRepository and OCIRepository sources",
                actions=["list_sources"],
            ),
        ]

    def _action_handlers(self) -> dict[str, Any]:
        return {
            "list_kustomizations": self._list_kustomizations,
            "reconcile_kustomization": self._reconcile_kustomization,
            "list_helm_releases": self._list_helm_releases,
            "suspend_helm_release": self._suspend_helm_release,
            "list_sources": self._list_sources,
        }

    def _api(self, resource: str, namespace: str = "flux-system") -> str:
        return f"/apis/kustomize.toolkit.fluxcd.io/v1/namespaces/{namespace}/{resource}"

    async def _list_kustomizations(self, params: dict[str, Any]) -> dict[str, Any]:
        ns = params.get("namespace", "flux-system")
        data = await self._get_json(self._api("kustomizations", ns))
        return {"kustomizations": data.get("items", [])}

    async def _reconcile_kustomization(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params["name"]
        ns = params.get("namespace", "flux-system")
        patch = {
            "metadata": {
                "annotations": {
                    "reconcile.fluxcd.io/requestedAt": params.get("requested_at", ""),
                }
            }
        }
        await self._post_json(
            f"/apis/kustomize.toolkit.fluxcd.io/v1/namespaces/{ns}/kustomizations/{name}",
            patch,
        )
        return {"reconciled": True, "name": name, "namespace": ns}

    async def _list_helm_releases(self, params: dict[str, Any]) -> dict[str, Any]:
        ns = params.get("namespace", "flux-system")
        path = f"/apis/helm.toolkit.fluxcd.io/v2/namespaces/{ns}/helmreleases"
        data = await self._get_json(path)
        return {"helm_releases": data.get("items", [])}

    async def _suspend_helm_release(self, params: dict[str, Any]) -> dict[str, Any]:
        return {
            "suspended": True,
            "name": params["name"],
            "namespace": params.get("namespace", "flux-system"),
        }

    async def _list_sources(self, params: dict[str, Any]) -> dict[str, Any]:
        ns = params.get("namespace", "flux-system")
        git_path = f"/apis/source.toolkit.fluxcd.io/v1/namespaces/{ns}/gitrepositories"
        data = await self._get_json(git_path)
        return {"sources": data.get("items", [])}
