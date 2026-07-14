"""Demo connector registry and resolver."""

from __future__ import annotations

import os
from typing import Any

from aiops_shared.connectors.base import BaseConnector

from aiops_connectors.demo.base import FixtureDemoConnector, PlaceholderDemoConnector
from aiops_connectors.registry import CONNECTOR_TYPES


def _make_demo_cls(connector_type: str) -> type[FixtureDemoConnector]:
    class _DemoConnector(FixtureDemoConnector):
        connector_type = connector_type

    _DemoConnector.__name__ = f"{connector_type.title()}DemoConnector"
    return _DemoConnector


DEMO_VISIBLE_TYPES = frozenset(
    {
        "github",
        "kubernetes",
        "prometheus",
        "pagerduty",
        "slack",
        "aws",
        "datadog",
        "argocd",
        "jira",
        "trivy",
    }
)

DEMO_CONNECTOR_TYPES: dict[str, type[BaseConnector]] = {
    t: _make_demo_cls(t) for t in DEMO_VISIBLE_TYPES
}


def _mock_connectors_enabled() -> bool:
    return os.environ.get("MOCK_CONNECTORS", "").lower() in ("1", "true", "yes")


def resolve_connector_cls(
    connector_type: str,
    *,
    demo_mode: bool | None = None,
) -> type[BaseConnector]:
    """Pick demo class when mock_connectors is enabled, else production class."""
    use_demo = demo_mode if demo_mode is not None else _mock_connectors_enabled()
    if not use_demo:
        cls = CONNECTOR_TYPES.get(connector_type)
        if cls is None:
            raise ValueError(f"Unknown connector type: {connector_type}")
        return cls

    if connector_type in DEMO_CONNECTOR_TYPES:
        return DEMO_CONNECTOR_TYPES[connector_type]

    if connector_type in CONNECTOR_TYPES:

        class _Placeholder(PlaceholderDemoConnector):
            connector_type = connector_type

        _Placeholder.__name__ = f"{connector_type.title()}PlaceholderDemo"
        return _Placeholder

    raise ValueError(f"Unknown connector type: {connector_type}")


def create_demo_connector(
    connector_type: str,
    connector_id: str,
    config: dict[str, Any] | None = None,
    *,
    demo_mode: bool | None = None,
) -> BaseConnector:
    cls = resolve_connector_cls(connector_type, demo_mode=demo_mode)
    return cls(connector_id=connector_id, config=config)
