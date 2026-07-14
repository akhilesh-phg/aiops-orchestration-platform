"""EU AI Act compliance tables."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, Index, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from api_gateway.database import Base


class RiskClassification(Base):
    """Per (tenant, agent, environment) EU AI Act risk classification."""

    __tablename__ = "risk_classifications"
    __table_args__ = (
        Index("ix_risk_classifications_lookup", "tenant_id", "agent_id", "environment"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(String(128), nullable=False, default="default")
    agent_id: Mapped[str] = mapped_column(String(128), nullable=False)
    environment: Mapped[str] = mapped_column(String(32), nullable=False)
    annex_iii_category: Mapped[str | None] = mapped_column(String(128), nullable=True)
    risk_level: Mapped[str] = mapped_column(String(32), nullable=False)
    justification: Mapped[str] = mapped_column(Text, nullable=False)
    classified_by: Mapped[str] = mapped_column(String(255), nullable=False)
    classified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class KillSwitch(Base):
    """Emergency stop for agent execution (Article 14 oversight)."""

    __tablename__ = "kill_switches"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scope: Mapped[str] = mapped_column(String(32), nullable=False)  # global | environment | agent
    target: Mapped[str | None] = mapped_column(String(255), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    activated_by: Mapped[str] = mapped_column(String(255), nullable=False)
    activated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    released_by: Mapped[str | None] = mapped_column(String(255), nullable=True)


class ComplianceCase(Base):
    """DSR, FRIA, DPIA and other compliance workflows."""

    __tablename__ = "compliance_cases"
    __table_args__ = (Index("ix_compliance_cases_type_status", "case_type", "status"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_type: Mapped[str] = mapped_column(String(64), nullable=False)
    tenant_id: Mapped[str] = mapped_column(String(128), nullable=False, default="default")
    subject_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="open")
    sla_due: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    opened_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    decisions: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    dpo_signoff_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    dpo_signoff_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dpo_signoff_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hipaa_breach_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    hhs_notified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AILiteracyCompletion(Base):
    """Per-user AI literacy module completion (Article 4)."""

    __tablename__ = "ai_literacy_completions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    module_code: Mapped[str] = mapped_column(String(64), nullable=False, default="ai_literacy_v1")
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class TransparencyDisclosure(Base):
    """Article 50 disclosure audit trail."""

    __tablename__ = "transparency_disclosures"
    __table_args__ = (Index("ix_transparency_subject_channel", "subject_id", "channel"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subject_id: Mapped[str] = mapped_column(String(255), nullable=False)
    channel: Mapped[str] = mapped_column(String(64), nullable=False)
    disclosure_text: Mapped[str] = mapped_column(Text, nullable=False)
    disclosed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    session_id: Mapped[str | None] = mapped_column(String(255), nullable=True)


class DatasetLineage(Base):
    """RAG dataset lineage for Article 10 data governance."""

    __tablename__ = "dataset_lineage"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    source: Mapped[str] = mapped_column(String(512), nullable=False)
    license: Mapped[str | None] = mapped_column(String(128), nullable=True)
    ingestion_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    row_count: Mapped[int | None] = mapped_column(nullable=True)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    representativeness_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    bias_metrics: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    lineage_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)


class GPAIModelPassport(Base):
    """GPAI provider documentation snapshot (Articles 53–55, value chain Art. 25)."""

    __tablename__ = "gpai_model_passports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    version: Mapped[str] = mapped_column(String(64), nullable=False)
    capabilities: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    limitations: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    training_data_summary_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    copyright_policy_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
