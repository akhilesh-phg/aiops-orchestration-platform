"""AML, DORA, NIS2, and state privacy schema extensions.

Revision ID: 007
Revises: 006
Create Date: 2026-05-24
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "007"
down_revision: Union[str, None] = "006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "screening_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("subject_id", sa.Text(), nullable=False),
        sa.Column("subject_name", sa.Text(), nullable=False),
        sa.Column("list_name", sa.Text(), nullable=False),
        sa.Column("matched_entry", sa.Text(), nullable=True),
        sa.Column("match_score", sa.Float(), nullable=False),
        sa.Column("screening_type", sa.Text(), nullable=False, server_default="sanctions"),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("reviewed_by", sa.Text(), nullable=True),
        sa.Column(
            "screened_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_screening_results_subject", "screening_results", ["subject_id", "screened_at"])

    op.create_table(
        "aml_transactions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.Text(), nullable=False, server_default="default"),
        sa.Column("customer_id", sa.Text(), nullable=False),
        sa.Column("agent_id", sa.Text(), nullable=True),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("currency", sa.Text(), nullable=False, server_default="USD"),
        sa.Column("direction", sa.Text(), nullable=False, server_default="outbound"),
        sa.Column("country", sa.Text(), nullable=True),
        sa.Column("transaction_metadata", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_aml_transactions_customer",
        "aml_transactions",
        ["tenant_id", "customer_id", "occurred_at"],
    )

    op.create_table(
        "aml_alerts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("transaction_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("rule_id", sa.Text(), nullable=False),
        sa.Column("rule_name", sa.Text(), nullable=False),
        sa.Column("severity", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="open"),
        sa.Column("alert_metadata", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_aml_alerts_status", "aml_alerts", ["status", "created_at"])

    op.create_table(
        "sar_filings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("alert_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("filing_type", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="draft"),
        sa.Column("draft_content", sa.Text(), nullable=False),
        sa.Column("filed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "privacy_preferences",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("subject_id", sa.Text(), nullable=False),
        sa.Column("tenant_id", sa.Text(), nullable=False, server_default="default"),
        sa.Column("jurisdiction", sa.Text(), nullable=False, server_default="US"),
        sa.Column("sale_opt_out", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("sharing_opt_out", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("targeted_ad_opt_out", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("gpc_signal", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("sensitive_categories", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("sale_of_data", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_privacy_preferences_subject",
        "privacy_preferences",
        ["tenant_id", "subject_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_privacy_preferences_subject", table_name="privacy_preferences")
    op.drop_table("privacy_preferences")
    op.drop_table("sar_filings")
    op.drop_index("ix_aml_alerts_status", table_name="aml_alerts")
    op.drop_table("aml_alerts")
    op.drop_index("ix_aml_transactions_customer", table_name="aml_transactions")
    op.drop_table("aml_transactions")
    op.drop_index("ix_screening_results_subject", table_name="screening_results")
    op.drop_table("screening_results")
