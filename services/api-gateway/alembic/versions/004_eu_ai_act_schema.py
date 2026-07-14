"""EU AI Act compliance schema — risk classifications, kill switches, FRIA, lineage, GPAI.

Revision ID: 004
Revises: 003
Create Date: 2026-05-24
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "risk_classifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(128), nullable=False, server_default="default"),
        sa.Column("agent_id", sa.String(128), nullable=False),
        sa.Column("environment", sa.String(32), nullable=False),
        sa.Column("annex_iii_category", sa.String(128), nullable=True),
        sa.Column("risk_level", sa.String(32), nullable=False),
        sa.Column("justification", sa.Text(), nullable=False),
        sa.Column("classified_by", sa.String(255), nullable=False),
        sa.Column("classified_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_risk_classifications_lookup",
        "risk_classifications",
        ["tenant_id", "agent_id", "environment"],
    )

    op.create_table(
        "kill_switches",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("scope", sa.String(32), nullable=False),
        sa.Column("target", sa.String(255), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("activated_by", sa.String(255), nullable=False),
        sa.Column("activated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("released_by", sa.String(255), nullable=True),
    )

    op.create_table(
        "compliance_cases",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("case_type", sa.String(64), nullable=False),
        sa.Column("tenant_id", sa.String(128), nullable=False, server_default="default"),
        sa.Column("subject_id", sa.String(255), nullable=True),
        sa.Column("status", sa.String(32), nullable=False, server_default="open"),
        sa.Column("sla_due", sa.DateTime(timezone=True), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("payload", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("decisions", postgresql.JSONB(), nullable=False, server_default="[]"),
    )
    op.create_index("ix_compliance_cases_type_status", "compliance_cases", ["case_type", "status"])

    op.create_table(
        "ai_literacy_completions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.String(255), nullable=False),
        sa.Column("module_code", sa.String(64), nullable=False, server_default="ai_literacy_v1"),
        sa.Column("completed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_ai_literacy_user", "ai_literacy_completions", ["user_id"])

    op.create_table(
        "transparency_disclosures",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("subject_id", sa.String(255), nullable=False),
        sa.Column("channel", sa.String(64), nullable=False),
        sa.Column("disclosure_text", sa.Text(), nullable=False),
        sa.Column("disclosed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("session_id", sa.String(255), nullable=True),
    )
    op.create_index(
        "ix_transparency_subject_channel",
        "transparency_disclosures",
        ["subject_id", "channel"],
    )

    op.create_table(
        "dataset_lineage",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("dataset_name", sa.String(255), nullable=False, unique=True),
        sa.Column("source", sa.String(512), nullable=False),
        sa.Column("license", sa.String(128), nullable=True),
        sa.Column("ingestion_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("row_count", sa.Integer(), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("representativeness_notes", sa.Text(), nullable=True),
        sa.Column("bias_metrics", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("lineage_metadata", postgresql.JSONB(), nullable=False, server_default="{}"),
    )

    op.create_table(
        "gpai_model_passports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("provider", sa.String(64), nullable=False),
        sa.Column("model", sa.String(128), nullable=False),
        sa.Column("version", sa.String(64), nullable=False),
        sa.Column("capabilities", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("limitations", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("training_data_summary_url", sa.String(1024), nullable=True),
        sa.Column("copyright_policy_url", sa.String(1024), nullable=True),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.add_column(
        "llm_interactions",
        sa.Column("model_passport_id", postgresql.UUID(as_uuid=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("llm_interactions", "model_passport_id")
    op.drop_table("gpai_model_passports")
    op.drop_table("dataset_lineage")
    op.drop_table("transparency_disclosures")
    op.drop_table("ai_literacy_completions")
    op.drop_table("compliance_cases")
    op.drop_table("kill_switches")
    op.drop_table("risk_classifications")
