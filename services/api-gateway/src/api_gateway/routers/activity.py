"""Activity feed REST + WebSocket endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.schemas.activity import ActivityEventResponse
from api_gateway.services.activity import ActivityService
from api_gateway.websocket.manager import activity_manager

router = APIRouter(prefix="/api/v1/activity", tags=["activity"])


def _to_response(event) -> ActivityEventResponse:
    return ActivityEventResponse(
        id=event.id,
        timestamp=event.timestamp.isoformat(),
        event_type=event.event_type,
        severity=event.severity,
        title=event.title,
        description=event.description,
        actor_type=event.actor_type,
        actor_id=event.actor_id,
        resource_type=event.resource_type,
        resource_id=event.resource_id,
        agent_id=event.agent_id,
        task_id=event.task_id,
        metadata=event.event_metadata,
    )


@router.get("", response_model=list[ActivityEventResponse])
async def list_activity(
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    event_type: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[ActivityEventResponse]:
    service = ActivityService(db)
    events = await service.list_events(limit=limit, offset=offset, event_type=event_type)
    return [_to_response(e) for e in events]


@router.get("/{event_id}", response_model=ActivityEventResponse)
async def get_activity(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> ActivityEventResponse:
    service = ActivityService(db)
    event = await service.get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Activity event not found")
    return _to_response(event)


@router.websocket("/ws")
async def activity_websocket(websocket: WebSocket) -> None:
    """Real-time activity feed (WSS when served behind TLS terminator)."""
    await activity_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        activity_manager.disconnect(websocket)
