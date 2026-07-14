"""Vault integration health and status endpoints."""

from fastapi import APIRouter, HTTPException

from aiops_shared.vault.client import VaultClient

router = APIRouter(prefix="/api/v1/vault", tags=["vault"])


@router.get("/health")
async def vault_health() -> dict:
    client = VaultClient()
    healthy = await client.health_check()
    if not healthy:
        raise HTTPException(status_code=503, detail="Vault is unavailable or sealed")
    return {"status": "ok", "service": "vault"}
