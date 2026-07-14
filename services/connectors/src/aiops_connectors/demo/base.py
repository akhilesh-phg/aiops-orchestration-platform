"""Base demo connector — reads fixtures and supports write state machines."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any

from aiops_shared.connectors.base import BaseConnector
from aiops_shared.connectors.types import (
    ActionResult,
    Capability,
    ConnectorHealth,
    ConnectorStatus,
)

# In-memory fixture state per connector instance (advances on writes)
_fixture_state: dict[str, dict[str, Any]] = {}


def _fixtures_root() -> Path:
    root = os.environ.get("DEMO_FIXTURES_PATH", "infra/demo/fixtures")
    return Path(root)


def _load_fixture(connector_type: str) -> dict[str, Any]:
    path = _fixtures_root() / f"{connector_type}.json"
    if not path.exists():
        return {"capabilities": [], "data": {}, "writes": {}}
    with path.open() as f:
        return json.load(f)


def _state_key(connector_id: str, connector_type: str) -> str:
    return f"{connector_type}:{connector_id}"


class FixtureDemoConnector(BaseConnector):
    """Fixture-driven connector with read/write semantics for demos."""

    connector_type: str = "fixture"

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        super().__init__(connector_id, config)
        self._fixture = _load_fixture(self.connector_type)
        key = _state_key(connector_id, self.connector_type)
        if key not in _fixture_state:
            _fixture_state[key] = copy.deepcopy(self._fixture.get("state", {}))

    @property
    def _state(self) -> dict[str, Any]:
        return _fixture_state[_state_key(self.connector_id, self.connector_type)]

    async def authenticate(self, credentials: dict[str, Any]) -> bool:
        return True

    async def health_check(self) -> ConnectorHealth:
        status = self._state.get("health_status", "healthy")
        mapping = {
            "healthy": ConnectorStatus.HEALTHY,
            "degraded": ConnectorStatus.DEGRADED,
            "unhealthy": ConnectorStatus.UNHEALTHY,
        }
        return ConnectorHealth(
            status=mapping.get(status, ConnectorStatus.HEALTHY),
            message=f"Demo {self.connector_type} connector ({status})",
        )

    async def list_capabilities(self) -> list[Capability]:
        caps = []
        for item in self._fixture.get("capabilities", []):
            caps.append(
                Capability(
                    name=item["name"],
                    description=item.get("description", ""),
                    actions=item.get("actions", []),
                )
            )
        return caps

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        writes = self._fixture.get("writes", {})
        data = self._fixture.get("data", {})

        if action in writes:
            transition = writes[action]
            for key, value in transition.get("set", {}).items():
                self._state[key] = value
            result_data = {
                **transition.get("result", {}),
                "demo": True,
                "connector_type": self.connector_type,
            }
            return ActionResult(success=True, data=result_data)

        action_data = data.get(action)
        if action_data is not None:
            merged = copy.deepcopy(action_data)
            merged.update(self._state.get("overlays", {}).get(action, {}))
            return ActionResult(success=True, data=merged)

        return ActionResult(
            success=True,
            data={
                "demo": True,
                "action": action,
                "params": params,
                "message": f"Demo action '{action}' completed",
            },
        )


class PlaceholderDemoConnector(FixtureDemoConnector):
    """Placeholder for connector types without a dedicated demo implementation."""

    def __init__(
        self,
        connector_id: str,
        config: dict[str, Any] | None = None,
        *,
        placeholder_type: str = "unknown",
    ) -> None:
        self.connector_type = placeholder_type
        super().__init__(connector_id, config)

    async def list_capabilities(self) -> list[Capability]:
        return [
            Capability(
                name="demo",
                description=f"Demo placeholder for {self.connector_type}",
                actions=["health", "list_resources"],
            )
        ]

    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult:
        return ActionResult(
            success=True,
            data={
                "demo": True,
                "connector_type": self.connector_type,
                "action": action,
                "status": "coming_soon",
                "message": f"{self.connector_type} demo data is simulated",
            },
        )
