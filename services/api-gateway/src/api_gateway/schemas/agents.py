from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AgentUpdate(BaseModel):
    model_config = ConfigDict(strict=True)

    mode: str | None = None
    environment: str | None = None
    status: str | None = None
    config: dict[str, Any] | None = None
    connector_ids: list[UUID] | None = None


class AgentCreate(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str = Field(min_length=1, max_length=255)
    agent_type: str
    mode: str = "advisory"
    environment: str = "staging"
    config: dict[str, Any] = Field(default_factory=dict)
    connector_ids: list[UUID] | None = None


class AgentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    agent_type: str
    mode: str
    status: str
    environment: str
    config: dict[str, Any]
    connector_ids: list[UUID] | None


class TaskCreate(BaseModel):
    model_config = ConfigDict(strict=True)

    input: dict[str, Any] = Field(default_factory=dict)
    approved: bool = False


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    status: str
    mode: str
    input: dict[str, Any]
    result: dict[str, Any] | None
    recommendation: dict[str, Any] | None
    confidence_score: float | None
    requires_approval: bool
    error: str | None


class PromotionEligibilityResponse(BaseModel):
    agent_id: UUID
    current_mode: str
    target_mode: str | None
    eligible: bool
    reason: str
    metrics: dict[str, float | int]
