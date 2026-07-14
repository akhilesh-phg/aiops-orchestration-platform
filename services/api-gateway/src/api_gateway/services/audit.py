"""Audit log service — append-only with SHA-256 hash chain."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.models import AuditEventCreate
from api_gateway.models.audit import AuditLogEntry

GENESIS_HASH = "0" * 64


def _compute_hash(
    previous_hash: str,
    sequence_number: int,
    timestamp: datetime,
    actor_type: str,
    actor_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    outcome: str,
    metadata: dict,
) -> str:
    payload = json.dumps(
        {
            "previous_hash": previous_hash,
            "sequence_number": sequence_number,
            "timestamp": timestamp.isoformat(),
            "actor_type": actor_type,
            "actor_id": actor_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "outcome": outcome,
            "metadata": metadata,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(f"{previous_hash}:{payload}".encode()).hexdigest()


class AuditService:
    """Creates tamper-evident audit log entries."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def _get_last_entry(self) -> AuditLogEntry | None:
        result = await self._session.execute(
            select(AuditLogEntry).order_by(AuditLogEntry.sequence_number.desc()).limit(1)
        )
        return result.scalar_one_or_none()

    async def record(self, event: AuditEventCreate) -> AuditLogEntry:
        last = await self._get_last_entry()
        previous_hash = last.hash_chain if last else GENESIS_HASH
        sequence_number = (last.sequence_number + 1) if last else 1
        timestamp = datetime.now(UTC)

        hash_chain = _compute_hash(
            previous_hash=previous_hash,
            sequence_number=sequence_number,
            timestamp=timestamp,
            actor_type=event.actor_type,
            actor_id=event.actor_id,
            action=event.action,
            resource_type=event.resource_type,
            resource_id=event.resource_id,
            outcome=event.outcome,
            metadata=event.metadata,
        )

        entry = AuditLogEntry(
            sequence_number=sequence_number,
            timestamp=timestamp,
            actor_type=event.actor_type,
            actor_id=event.actor_id,
            action=event.action,
            resource_type=event.resource_type,
            resource_id=event.resource_id,
            outcome=event.outcome,
            event_metadata=event.metadata,
            confidence_score=event.confidence_score,
            ip_address=event.ip_address,
            session_id=event.session_id,
            hash_chain=hash_chain,
            previous_hash=previous_hash,
        )
        self._session.add(entry)
        await self._session.flush()
        return entry

    async def verify_chain(self, limit: int = 100) -> tuple[bool, str]:
        result = await self._session.execute(
            select(AuditLogEntry).order_by(AuditLogEntry.sequence_number.asc()).limit(limit)
        )
        entries = list(result.scalars().all())

        previous_hash = GENESIS_HASH
        for entry in entries:
            expected = _compute_hash(
                previous_hash=entry.previous_hash,
                sequence_number=entry.sequence_number,
                timestamp=entry.timestamp,
                actor_type=entry.actor_type,
                actor_id=entry.actor_id,
                action=entry.action,
                resource_type=entry.resource_type,
                resource_id=entry.resource_id,
                outcome=entry.outcome,
                metadata=entry.event_metadata,
            )
            if entry.hash_chain != expected:
                return False, f"Hash mismatch at sequence {entry.sequence_number}"
            if entry.previous_hash != previous_hash:
                return False, f"Chain break at sequence {entry.sequence_number}"
            previous_hash = entry.hash_chain

        return True, "Chain verified"
