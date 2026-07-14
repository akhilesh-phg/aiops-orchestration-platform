from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ActivityEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    timestamp: str
    event_type: str
    severity: str
    title: str
    description: str | None
    actor_type: str
    actor_id: str
    resource_type: str | None
    resource_id: str | None
    agent_id: UUID | None
    task_id: UUID | None
    metadata: dict[str, Any] = Field(default_factory=dict)
