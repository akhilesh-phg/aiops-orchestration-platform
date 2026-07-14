from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ConnectorCreate(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str = Field(min_length=1, max_length=255)
    connector_type: str
    config: dict[str, Any] = Field(default_factory=dict)
    credentials: dict[str, Any] | None = None
    vault_path: str | None = None


class ConnectorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    connector_type: str
    enabled: bool
    config: dict[str, Any]
    vault_path: str | None
    last_health_status: str | None
    last_health_check: str | None


class ConnectorExecuteRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    action: str
    params: dict[str, Any] = Field(default_factory=dict)
