"""Base connector interface — all connectors implement this contract."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from typing import Any

import httpx

from aiops_shared.connectors.types import ActionResult, Capability, ConnectorHealth


class BaseConnector(ABC):
    """Standardized connector interface with TLS-enforced outbound HTTP."""

    connector_type: str

    def __init__(self, connector_id: str, config: dict[str, Any] | None = None) -> None:
        self.connector_id = connector_id
        self.config = config or {}

    def _http_client(self, **kwargs: Any) -> httpx.AsyncClient:
        """Create an httpx client that rejects plaintext connections."""
        verify = self.config.get("tls_verify", True)
        if verify is False:
            raise ValueError("TLS verification cannot be disabled for connectors")
        return httpx.AsyncClient(verify=verify, timeout=httpx.Timeout(30.0), **kwargs)

    @abstractmethod
    async def authenticate(self, credentials: dict[str, Any]) -> bool: ...

    @abstractmethod
    async def health_check(self) -> ConnectorHealth: ...

    @abstractmethod
    async def list_capabilities(self) -> list[Capability]: ...

    @abstractmethod
    async def execute(self, action: str, params: dict[str, Any]) -> ActionResult: ...

    async def subscribe_events(
        self,
        event_type: str,
        callback: Callable[[dict[str, Any]], Awaitable[None]],
    ) -> None:
        """Optional webhook/event subscription — override in connectors that support it."""
        raise NotImplementedError(
            f"{self.connector_type} does not support event subscription for {event_type}"
        )
