"""HashiCorp Vault integration — transit encryption and KV secrets."""

from __future__ import annotations

import logging
from typing import Any

import hvac
from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)


class VaultSettings(BaseSettings):
    vault_addr: str = "http://localhost:8200"
    vault_token: str | None = None
    vault_approle_role_id: str | None = None
    vault_approle_secret_id: str | None = None
    vault_transit_key: str = "tenant-key"
    vault_cacert: str | None = None
    vault_namespace: str | None = None

    model_config = {"env_prefix": "VAULT_", "extra": "ignore"}


class VaultClient:
    """Vault client with AppRole auth and transit/KV operations."""

    def __init__(self, settings: VaultSettings | None = None) -> None:
        self._settings = settings or VaultSettings()
        self._client: hvac.Client | None = None

    def _get_client(self) -> hvac.Client:
        if self._client is not None:
            return self._client

        verify: str | bool = self._settings.vault_cacert or True
        client = hvac.Client(
            url=self._settings.vault_addr,
            token=self._settings.vault_token,
            verify=verify,
            namespace=self._settings.vault_namespace,
        )

        if not client.is_authenticated():
            if self._settings.vault_approle_role_id and self._settings.vault_approle_secret_id:
                response = client.auth.approle.login(
                    role_id=self._settings.vault_approle_role_id,
                    secret_id=self._settings.vault_approle_secret_id,
                )
                client.token = response["auth"]["client_token"]
            elif not self._settings.vault_token:
                raise RuntimeError("Vault authentication not configured")

        if not client.is_authenticated():
            raise RuntimeError("Failed to authenticate with Vault")

        self._client = client
        return client

    async def health_check(self) -> bool:
        try:
            client = self._get_client()
            return client.sys.is_initialized() and not client.sys.is_sealed()
        except Exception:
            logger.exception("Vault health check failed")
            return False

    async def read_secret(self, path: str) -> dict[str, Any]:
        client = self._get_client()
        result = client.secrets.kv.v2.read_secret_version(path=path)
        return result["data"]["data"]

    async def write_secret(self, path: str, data: dict[str, Any]) -> None:
        client = self._get_client()
        client.secrets.kv.v2.create_or_update_secret(path=path, secret=data)

    async def transit_encrypt(self, plaintext: str, context: str = "") -> str:
        client = self._get_client()
        import base64

        b64_plaintext = base64.b64encode(plaintext.encode()).decode()
        result = client.secrets.transit.encrypt_data(
            name=self._settings.vault_transit_key,
            plaintext=b64_plaintext,
            context=base64.b64encode(context.encode()).decode() if context else None,
        )
        return result["data"]["ciphertext"]

    async def transit_decrypt(self, ciphertext: str, context: str = "") -> str:
        client = self._get_client()
        import base64

        result = client.secrets.transit.decrypt_data(
            name=self._settings.vault_transit_key,
            ciphertext=ciphertext,
            context=base64.b64encode(context.encode()).decode() if context else None,
        )
        return base64.b64decode(result["data"]["plaintext"]).decode()


class SensitiveField:
    """Encrypts specific fields via Vault transit before database storage."""

    def __init__(self, vault_client: VaultClient | None = None) -> None:
        self._vault = vault_client or VaultClient()

    async def encrypt(self, plaintext: str, context: str = "") -> str:
        return await self._vault.transit_encrypt(plaintext, context)

    async def decrypt(self, ciphertext: str, context: str = "") -> str:
        return await self._vault.transit_decrypt(ciphertext, context)
