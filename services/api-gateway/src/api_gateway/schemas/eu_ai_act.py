"""EU AI Act API schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ClassificationCreate(BaseModel):
    model_config = ConfigDict(strict=True)

    tenant_id: str = "default"
    agent_id: str
    environment: str
    risk_level: str
    annex_iii_category: str | None = None
    justification: str
    valid_until: datetime | None = None


class ClassificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: str
    agent_id: str
    environment: str
    annex_iii_category: str | None
    risk_level: str
    justification: str
    classified_by: str
    classified_at: datetime
    valid_until: datetime | None


class ClassificationCheckRequest(BaseModel):
    tenant_id: str = "default"
    agent_id: str
    environment: str
    action: str = "execute"
    agent_type: str | None = None
    intent_tags: list[str] = Field(default_factory=list)


class ClassificationCheckResponse(BaseModel):
    allowed: bool
    risk_level: str
    annex_iii_category: str | None = None
    justification: str
    force_supervised: bool = False


class KillSwitchActivate(BaseModel):
    scope: str = Field(pattern="^(global|environment|agent)$")
    target: str | None = None
    reason: str


class KillSwitchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    scope: str
    target: str | None
    active: bool
    activated_by: str
    activated_at: datetime
    reason: str
    released_at: datetime | None
    released_by: str | None


class KillSwitchStatusResponse(BaseModel):
    any_active: bool
    switches: list[KillSwitchResponse]


class TransparencyCheckResponse(BaseModel):
    should_disclose: bool
    disclosure_text: str | None = None
    disclosed: bool = False


class LiteracyCompletionRequest(BaseModel):
    user_id: str
    score: float | None = None


class LiteracyStatusResponse(BaseModel):
    user_id: str
    completed: bool
    completed_at: datetime | None = None
    score: float | None = None
    valid_until: datetime | None = None


class FRIACreate(BaseModel):
    tenant_id: str = "default"
    subject_id: str
    agent_id: str | None = None
    environment: str | None = None
    payload: dict = Field(default_factory=dict)


class FRIAResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    case_type: str
    tenant_id: str
    subject_id: str | None
    status: str
    sla_due: datetime
    opened_at: datetime
    closed_at: datetime | None
    payload: dict
    decisions: list


class EUAIActDashboardResponse(BaseModel):
    risk_classifications: list[ClassificationResponse]
    fria_open_count: int
    fria_completed_count: int
    literacy_completion_pct: float
    kill_switch_active: bool
    active_kill_switches: list[KillSwitchResponse]
    recent_oversight_interventions: list[dict]
    recent_transparency_disclosures: int
