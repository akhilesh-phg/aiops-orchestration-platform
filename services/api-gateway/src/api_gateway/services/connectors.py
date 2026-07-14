"""Connector management — Vault-backed credential storage with field encryption."""

from __future__ import annotations

import json
import logging
from typing import Any
from uuid import UUID

from aiops_connectors.registry import create_connector, list_connector_types
from aiops_shared.vault.client import SensitiveField, VaultClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.connector import Connector

logger = logging.getLogger(__name__)


class ConnectorService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._vault = VaultClient()
        self._sensitive = SensitiveField(self._vault)

    async def list_connectors(self) -> list[Connector]:
        result = await self._session.execute(
            select(Connector).order_by(Connector.name)
        )
        return list(result.scalars().all())

    async def get_connector(self, connector_id: UUID) -> Connector | None:
        result = await self._session.execute(
            select(Connector).where(Connector.id == connector_id)
        )
        return result.scalar_one_or_none()

    async def create_connector(
        self,
        *,
        name: str,
        connector_type: str,
        config: dict[str, Any],
        credentials: dict[str, Any] | None = None,
        vault_path: str | None = None,
    ) -> Connector:
        if connector_type not in list_connector_types():
            raise ValueError(f"Unsupported connector type: {connector_type}")

        connector = Connector(
            name=name,
            connector_type=connector_type,
            config=config,
            vault_path=vault_path,
        )

        if credentials:
            await self._store_credentials(connector, credentials)

        self._session.add(connector)
        await self._session.flush()
        return connector

    async def _store_credentials(
        self, connector: Connector, credentials: dict[str, Any]
    ) -> None:
        context = f"connector:{connector.connector_type}"
        encrypted = await self._sensitive.encrypt(
            json.dumps(credentials), context=context
        )
        connector.credentials_encrypted = encrypted

        if connector.vault_path:
            await self._vault.write_secret(connector.vault_path, credentials)

    async def get_credentials(self, connector: Connector) -> dict[str, Any]:
        if connector.vault_path:
            return await self._vault.read_secret(connector.vault_path)

        if connector.credentials_encrypted:
            context = f"connector:{connector.connector_type}"
            plaintext = await self._sensitive.decrypt(
                connector.credentials_encrypted, context=context
            )
            return json.loads(plaintext)

        return {}

    async def test_connector(self, connector: Connector) -> dict[str, Any]:
        credentials = await self.get_credentials(connector)
        instance = create_connector(
            connector.connector_type,
            str(connector.id),
            connector.config,
        )
        authenticated = await instance.authenticate(credentials)
        health = await instance.health_check() if authenticated else None

        connector.last_health_status = health.status if health else "unhealthy"
        from datetime import UTC, datetime

        connector.last_health_check = datetime.now(UTC)
        await self._session.flush()

        return {
            "authenticated": authenticated,
            "health": health.model_dump() if health else None,
        }

    async def execute_action(
        self,
        connector: Connector,
        action: str,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        credentials = await self.get_credentials(connector)
        instance = create_connector(
            connector.connector_type,
            str(connector.id),
            connector.config,
        )
        await instance.authenticate(credentials)
        result = await instance.execute(action, params)
        return result.model_dump()
