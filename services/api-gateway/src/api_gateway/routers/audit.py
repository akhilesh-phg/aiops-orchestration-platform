"""Audit log API endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.models import AuditEventResponse
from api_gateway.database import get_db
from api_gateway.models.audit import AuditLogEntry
from api_gateway.services.audit import AuditService

router = APIRouter(prefix="/api/v1/audit", tags=["audit"])


@router.get("/events", response_model=list[AuditEventResponse])
async def list_audit_events(
    limit: int = Query(default=50, le=500),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[AuditLogEntry]:
    result = await db.execute(
        select(AuditLogEntry)
        .order_by(AuditLogEntry.sequence_number.desc())
        .offset(offset)
        .limit(limit)
    )
    entries = list(result.scalars().all())
    return [
        AuditEventResponse(
            id=e.id,
            timestamp=e.timestamp,
            actor_type=e.actor_type,
            actor_id=e.actor_id,
            action=e.action,
            resource_type=e.resource_type,
            resource_id=e.resource_id,
            outcome=e.outcome,
            metadata=e.event_metadata,
            confidence_score=e.confidence_score,
            ip_address=e.ip_address,
            session_id=e.session_id,
            hash_chain=e.hash_chain,
            sequence_number=e.sequence_number,
        )
        for e in entries
    ]


@router.get("/verify")
async def verify_audit_chain(
    limit: int = Query(default=100, le=10000),
    db: AsyncSession = Depends(get_db),
) -> dict:
    service = AuditService(db)
    valid, message = await service.verify_chain(limit=limit)
    return {"valid": valid, "message": message, "entries_checked": limit}
