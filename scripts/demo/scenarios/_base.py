"""Shared scenario helpers."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.activity import ActivityEvent
from api_gateway.models.agent import AgentTask

# Must match DEMO_SEED_TENANT in demo_tenant middleware and seed_demo.py
TENANT = "demo-seed"


async def publish_event(
    session: AsyncSession,
    *,
    event_type: str,
    title: str,
    description: str | None = None,
    agent_id: uuid.UUID | None = None,
    severity: str = "info",
    resource_type: str | None = None,
    resource_id: str | None = None,
    metadata: dict[str, Any] | None = None,
    seconds_ago: int = 0,
) -> ActivityEvent:
    event = ActivityEvent(
        timestamp=datetime.now(UTC) - timedelta(seconds=seconds_ago),
        event_type=event_type,
        severity=severity,
        title=title,
        description=description,
        actor_type="agent" if agent_id else "system",
        actor_id=str(agent_id) if agent_id else "platform",
        agent_id=agent_id,
        resource_type=resource_type,
        resource_id=resource_id,
        event_metadata=metadata or {},
        tenant_id=TENANT,
    )
    session.add(event)
    await session.flush()
    return event


async def create_approval(
    session: AsyncSession,
    *,
    agent_id: uuid.UUID,
    mode: str = "supervised",
    confidence: float = 0.72,
    input_data: dict[str, Any],
    recommendation: dict[str, Any],
) -> AgentTask:
    task = AgentTask(
        agent_id=agent_id,
        status="pending",
        mode=mode,
        input=input_data,
        recommendation=recommendation,
        confidence_score=confidence,
        requires_approval=True,
        tenant_id=TENANT,
    )
    session.add(task)
    await session.flush()
    return task
