"""Activity feed service — persists events and broadcasts via WebSocket."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.activity import ActivityEvent
from api_gateway.websocket.manager import activity_manager

logger = logging.getLogger(__name__)


class ActivityService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def publish(
        self,
        *,
        event_type: str,
        title: str,
        actor_type: str,
        actor_id: str,
        severity: str = "info",
        description: str | None = None,
        resource_type: str | None = None,
        resource_id: str | None = None,
        agent_id: UUID | None = None,
        task_id: UUID | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> ActivityEvent:
        event = ActivityEvent(
            event_type=event_type,
            title=title,
            severity=severity,
            description=description,
            actor_type=actor_type,
            actor_id=actor_id,
            resource_type=resource_type,
            resource_id=resource_id,
            agent_id=agent_id,
            task_id=task_id,
            event_metadata=metadata or {},
        )
        self._session.add(event)
        await self._session.flush()

        payload = {
            "id": str(event.id),
            "timestamp": event.timestamp.isoformat(),
            "event_type": event.event_type,
            "severity": event.severity,
            "title": event.title,
            "description": event.description,
            "actor_type": event.actor_type,
            "actor_id": event.actor_id,
            "resource_type": event.resource_type,
            "resource_id": event.resource_id,
            "agent_id": str(agent_id) if agent_id else None,
            "task_id": str(task_id) if task_id else None,
            "metadata": event.event_metadata,
        }
        await activity_manager.broadcast(payload)
        return event

    async def list_events(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        event_type: str | None = None,
    ) -> list[ActivityEvent]:
        query = select(ActivityEvent).order_by(ActivityEvent.timestamp.desc())
        if event_type:
            query = query.where(ActivityEvent.event_type == event_type)
        query = query.offset(offset).limit(limit)
        result = await self._session.execute(query)
        return list(result.scalars().all())

    async def get_event(self, event_id: UUID) -> ActivityEvent | None:
        result = await self._session.execute(
            select(ActivityEvent).where(ActivityEvent.id == event_id)
        )
        return result.scalar_one_or_none()
