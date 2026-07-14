"""Client types for risk-classifier check API (used by orchestrator / api-gateway)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class RiskLevel(StrEnum):
    MINIMAL = "minimal"
    LIMITED = "limited"
    HIGH = "high"
    PROHIBITED = "prohibited"


class ClassificationCheckRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    tenant_id: str
    agent_id: str
    environment: str
    action: str = "execute"
    agent_type: str | None = None
    intent_tags: list[str] = Field(default_factory=list)


class ClassificationCheckResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    allowed: bool
    risk_level: RiskLevel
    annex_iii_category: str | None = None
    justification: str
    force_supervised: bool = False
