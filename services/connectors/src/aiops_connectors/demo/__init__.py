"""Demo connector variants — fixture-driven mocks for sales demos."""

from aiops_connectors.demo.base import FixtureDemoConnector, PlaceholderDemoConnector
from aiops_connectors.demo.registry import DEMO_CONNECTOR_TYPES, resolve_connector_cls

__all__ = [
    "DEMO_CONNECTOR_TYPES",
    "FixtureDemoConnector",
    "PlaceholderDemoConnector",
    "resolve_connector_cls",
]
