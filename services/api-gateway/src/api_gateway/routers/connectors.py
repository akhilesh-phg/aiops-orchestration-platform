"""Connector management API."""

from uuid import UUID

from aiops_connectors.registry import list_connector_types
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.schemas.connectors import (
    ConnectorCreate,
    ConnectorExecuteRequest,
    ConnectorResponse,
)
from api_gateway.services.connectors import ConnectorService

router = APIRouter(prefix="/api/v1/connectors", tags=["connectors"])


def _to_response(connector) -> ConnectorResponse:
    return ConnectorResponse(
        id=connector.id,
        name=connector.name,
        connector_type=connector.connector_type,
        enabled=connector.enabled,
        config=connector.config,
        vault_path=connector.vault_path,
        last_health_status=connector.last_health_status,
        last_health_check=(
            connector.last_health_check.isoformat() if connector.last_health_check else None
        ),
    )


@router.get("/types")
async def connector_types() -> dict:
    return {"types": list_connector_types()}


@router.get("", response_model=list[ConnectorResponse])
async def list_connectors(db: AsyncSession = Depends(get_db)) -> list[ConnectorResponse]:
    service = ConnectorService(db)
    connectors = await service.list_connectors()
    return [_to_response(c) for c in connectors]


@router.post("", response_model=ConnectorResponse, status_code=201)
async def create_connector(
    body: ConnectorCreate,
    db: AsyncSession = Depends(get_db),
) -> ConnectorResponse:
    service = ConnectorService(db)
    try:
        connector = await service.create_connector(
            name=body.name,
            connector_type=body.connector_type,
            config=body.config,
            credentials=body.credentials,
            vault_path=body.vault_path,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return _to_response(connector)


@router.get("/{connector_id}", response_model=ConnectorResponse)
async def get_connector(
    connector_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> ConnectorResponse:
    service = ConnectorService(db)
    connector = await service.get_connector(connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")
    return _to_response(connector)


@router.post("/{connector_id}/test")
async def test_connector(
    connector_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict:
    service = ConnectorService(db)
    connector = await service.get_connector(connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")
    return await service.test_connector(connector)


@router.post("/{connector_id}/execute")
async def execute_connector_action(
    connector_id: UUID,
    body: ConnectorExecuteRequest,
    db: AsyncSession = Depends(get_db),
) -> dict:
    service = ConnectorService(db)
    connector = await service.get_connector(connector_id)
    if not connector:
        raise HTTPException(status_code=404, detail="Connector not found")
    if not connector.enabled:
        raise HTTPException(status_code=400, detail="Connector is disabled")
    return await service.execute_action(connector, body.action, body.params)
