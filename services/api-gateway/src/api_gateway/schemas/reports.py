"""Reporting API schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class AgentActivitySummary(BaseModel):
    agent_id: str
    agent_name: str
    agent_type: str
    mode: str
    environment: str
    total_tasks: int
    completed_tasks: int
    pending_approval_tasks: int
    rejected_tasks: int
    avg_confidence: float | None = None


class ActivityReportResponse(BaseModel):
    generated_at: datetime
    period_days: int
    total_tasks: int
    total_agents: int
    agents: list[AgentActivitySummary] = Field(default_factory=list)
    event_counts_by_type: dict[str, int] = Field(default_factory=dict)


class ConfidenceDistribution(BaseModel):
    high: int = 0
    medium: int = 0
    low: int = 0
    rejected: int = 0


class ConfidenceReportResponse(BaseModel):
    generated_at: datetime
    period_days: int
    total_scored_tasks: int
    avg_confidence: float | None
    distribution: ConfidenceDistribution
    by_agent_type: dict[str, float] = Field(default_factory=dict)


class ComplianceReportResponse(BaseModel):
    generated_at: datetime
    period_days: int
    total_audit_events: int
    denied_actions: int
    approval_pending: int
    agents_in_autonomous_mode: int
    classification_summary: dict[str, int] = Field(default_factory=dict)
