from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ApprovalItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    agent_name: str | None = None
    agent_type: str | None = None
    status: str
    confidence_score: float | None
    risk_level: str | None = None
    recommendation: dict[str, Any] | None
    input: dict[str, Any]
    created_at: datetime | None = None


class ApprovalDecision(BaseModel):
    model_config = ConfigDict(strict=True)

    reason: str | None = Field(default=None, max_length=2000)
