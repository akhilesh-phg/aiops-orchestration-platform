"""Audit event models — immutable append-only audit trail (Section 3.4)."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ActorType(StrEnum):
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"


class AuditOutcome(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    DENIED = "denied"


class AuditEventCreate(BaseModel):
    """Payload for creating a new audit event."""

    model_config = ConfigDict(strict=True)

    actor_type: ActorType
    actor_id: str
    action: str
    resource_type: str
    resource_id: str
    outcome: AuditOutcome
    metadata: dict[str, Any] = Field(default_factory=dict)
    confidence_score: float | None = None
    ip_address: str | None = None
    session_id: str | None = None


class AuditEventResponse(BaseModel):
    """Audit event as returned from the API."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    timestamp: datetime
    actor_type: str
    actor_id: str
    action: str
    resource_type: str
    resource_id: str
    outcome: str
    metadata: dict[str, Any]
    confidence_score: float | None
    ip_address: str | None
    session_id: str | None
    hash_chain: str
    sequence_number: int
