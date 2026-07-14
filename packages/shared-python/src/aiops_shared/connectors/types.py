"""Connector type definitions."""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class ConnectorStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class ConnectorHealth(BaseModel):
    status: ConnectorStatus
    message: str = ""
    latency_ms: float | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class Capability(BaseModel):
    name: str
    description: str
    actions: list[str] = Field(default_factory=list)


class ActionResult(BaseModel):
    success: bool
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
