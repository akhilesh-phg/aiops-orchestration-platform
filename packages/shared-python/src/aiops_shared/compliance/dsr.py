"""GDPR Data Subject Request workflows — access, erasure, portability."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class DSRType(str, Enum):
    ACCESS = "access"  # Art. 15
    ERASURE = "erasure"  # Art. 17
    PORTABILITY = "portability"  # Art. 20
    RECTIFICATION = "rectification"  # Art. 16
    RESTRICTION = "restriction"  # Art. 18
    OBJECTION = "objection"  # Art. 21


class DSRStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


@dataclass
class DSRRequest:
    id: str
    subject_email: str
    request_type: DSRType
    status: DSRStatus
    created_at: datetime
    completed_at: datetime | None = None
    requested_by: str = ""
    actions_taken: list[str] = field(default_factory=list)
    export_uri: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class DSRService:
    """Manages GDPR data subject request lifecycle."""

    def __init__(self) -> None:
        self._requests: dict[str, DSRRequest] = {}

    def create(
        self,
        subject_email: str,
        request_type: DSRType,
        *,
        requested_by: str,
        metadata: dict[str, Any] | None = None,
    ) -> DSRRequest:
        req = DSRRequest(
            id=str(uuid.uuid4()),
            subject_email=subject_email.lower().strip(),
            request_type=request_type,
            status=DSRStatus.PENDING,
            created_at=datetime.now(UTC),
            requested_by=requested_by,
            metadata=metadata or {},
        )
        self._requests[req.id] = req
        return req

    def get(self, request_id: str) -> DSRRequest | None:
        return self._requests.get(request_id)

    def list_requests(self, *, status: DSRStatus | None = None) -> list[DSRRequest]:
        items = list(self._requests.values())
        if status:
            items = [r for r in items if r.status == status]
        return sorted(items, key=lambda r: r.created_at, reverse=True)

    def start_processing(self, request_id: str) -> DSRRequest:
        req = self._require(request_id)
        req.status = DSRStatus.IN_PROGRESS
        req.actions_taken.append(f"Processing started at {datetime.now(UTC).isoformat()}")
        return req

    def complete_access(self, request_id: str, export_uri: str) -> DSRRequest:
        req = self._require(request_id)
        if req.request_type != DSRType.ACCESS and req.request_type != DSRType.PORTABILITY:
            raise ValueError(f"Invalid completion for request type {req.request_type}")
        req.status = DSRStatus.COMPLETED
        req.completed_at = datetime.now(UTC)
        req.export_uri = export_uri
        req.actions_taken.append("Data export generated and stored in immutable object storage")
        return req

    def complete_erasure(self, request_id: str, deleted_resources: list[str]) -> DSRRequest:
        req = self._require(request_id)
        if req.request_type != DSRType.ERASURE:
            raise ValueError("Erasure completion only valid for erasure requests")
        req.status = DSRStatus.COMPLETED
        req.completed_at = datetime.now(UTC)
        req.actions_taken.extend(f"Deleted: {r}" for r in deleted_resources)
        req.metadata["deleted_resources"] = deleted_resources
        return req

    def reject(self, request_id: str, reason: str) -> DSRRequest:
        req = self._require(request_id)
        req.status = DSRStatus.REJECTED
        req.completed_at = datetime.now(UTC)
        req.metadata["rejection_reason"] = reason
        return req

    def _require(self, request_id: str) -> DSRRequest:
        req = self._requests.get(request_id)
        if not req:
            raise KeyError(f"DSR request not found: {request_id}")
        return req
