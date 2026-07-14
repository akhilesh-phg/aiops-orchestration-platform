"""Compliance API schemas."""

from pydantic import BaseModel, Field


class ComplianceDashboardResponse(BaseModel):
    overall_score: float
    frameworks: dict[str, float]
    evidence_collected: int
    evidence_total: int
    pending_dsr_count: int
    retention_policies: int
    residency: dict
    sod_enabled: bool
    prompt_sanitizer_enabled: bool


class DSRCreateRequest(BaseModel):
    subject_email: str
    request_type: str = Field(description="access | erasure | portability | rectification")


class DSRResponse(BaseModel):
    id: str
    subject_email: str
    request_type: str
    status: str
    created_at: str
    completed_at: str | None = None
    export_uri: str | None = None
    actions_taken: list[str] = []


class RetentionPolicyUpdate(BaseModel):
    category: str
    retention_days: int


class ResidencyUpdate(BaseModel):
    primary_region: str | None = None
    allowed_regions: list[str] | None = None
    deployment_mode: str | None = None
    llm_egress_allowed: bool | None = None


class PromptSanitizeRequest(BaseModel):
    text: str
    deny_categories: list[str] | None = None


class SoDCheckRequest(BaseModel):
    action: str
    requester_id: str
    approver_id: str
    requester_roles: list[str] | None = None
    approver_roles: list[str] | None = None
    environment: str = "staging"
