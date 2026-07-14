"""Retention policy engine — nightly purge/archival rules per data type."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import Enum
from typing import Any


class DataCategory(str, Enum):
    AUDIT_LOGS = "audit_logs"
    AGENT_ACTION_LOGS = "agent_action_logs"
    LLM_INTERACTIONS = "llm_interactions"
    KNOWLEDGE_GRAPH = "knowledge_graph"
    VECTOR_EMBEDDINGS = "vector_embeddings"
    SESSION_DATA = "session_data"
    REPORTS = "reports"
    BACKUPS = "backups"


@dataclass
class RetentionPolicy:
    category: DataCategory
    retention_days: int
    min_retention_days: int
    archive_after_days: int | None = None
    hard_delete: bool = True

    def validate(self) -> None:
        if self.retention_days < self.min_retention_days:
            raise ValueError(
                f"{self.category}: retention_days ({self.retention_days}) "
                f"below minimum ({self.min_retention_days})"
            )


DEFAULT_POLICIES: dict[DataCategory, RetentionPolicy] = {
    DataCategory.AUDIT_LOGS: RetentionPolicy(
        DataCategory.AUDIT_LOGS, retention_days=2555, min_retention_days=365, archive_after_days=365
    ),
    DataCategory.AGENT_ACTION_LOGS: RetentionPolicy(
        DataCategory.AGENT_ACTION_LOGS, retention_days=730, min_retention_days=90
    ),
    DataCategory.LLM_INTERACTIONS: RetentionPolicy(
        DataCategory.LLM_INTERACTIONS, retention_days=90, min_retention_days=7
    ),
    DataCategory.KNOWLEDGE_GRAPH: RetentionPolicy(
        DataCategory.KNOWLEDGE_GRAPH,
        retention_days=36500,
        min_retention_days=30,
        hard_delete=False,
    ),
    DataCategory.VECTOR_EMBEDDINGS: RetentionPolicy(
        DataCategory.VECTOR_EMBEDDINGS, retention_days=365, min_retention_days=30
    ),
    DataCategory.SESSION_DATA: RetentionPolicy(
        DataCategory.SESSION_DATA, retention_days=1, min_retention_days=1
    ),
    DataCategory.REPORTS: RetentionPolicy(
        DataCategory.REPORTS, retention_days=365, min_retention_days=30, archive_after_days=90
    ),
    DataCategory.BACKUPS: RetentionPolicy(
        DataCategory.BACKUPS, retention_days=90, min_retention_days=30
    ),
}


@dataclass
class RetentionAction:
    category: DataCategory
    action: str  # purge | archive | skip
    cutoff: datetime
    records_affected: int = 0
    details: str = ""


class RetentionPolicyEngine:
    """Evaluates retention policies and produces purge/archive actions."""

    def __init__(self, policies: dict[DataCategory, RetentionPolicy] | None = None) -> None:
        self.policies = dict(policies or DEFAULT_POLICIES)

    def update_policy(self, policy: RetentionPolicy) -> None:
        policy.validate()
        self.policies[policy.category] = policy

    def list_policies(self) -> list[dict[str, Any]]:
        return [
            {
                "category": p.category.value,
                "retention_days": p.retention_days,
                "min_retention_days": p.min_retention_days,
                "archive_after_days": p.archive_after_days,
                "hard_delete": p.hard_delete,
            }
            for p in self.policies.values()
        ]

    def evaluate(self, *, now: datetime | None = None) -> list[RetentionAction]:
        now = now or datetime.now(UTC)
        actions: list[RetentionAction] = []

        for policy in self.policies.values():
            cutoff = now - timedelta(days=policy.retention_days)
            if policy.archive_after_days and policy.retention_days > policy.archive_after_days:
                archive_cutoff = now - timedelta(days=policy.archive_after_days)
                actions.append(
                    RetentionAction(
                        category=policy.category,
                        action="archive",
                        cutoff=archive_cutoff,
                        details=f"Archive records older than {policy.archive_after_days} days",
                    )
                )
            if policy.hard_delete:
                actions.append(
                    RetentionAction(
                        category=policy.category,
                        action="purge",
                        cutoff=cutoff,
                        details=f"Purge records older than {policy.retention_days} days",
                    )
                )
            else:
                actions.append(
                    RetentionAction(
                        category=policy.category,
                        action="skip",
                        cutoff=cutoff,
                        details="Indefinite retention — no hard delete",
                    )
                )
        return actions

    def records_eligible_for_purge(
        self, category: DataCategory, record_timestamps: list[datetime], *, now: datetime | None = None
    ) -> list[datetime]:
        policy = self.policies.get(category)
        if not policy or not policy.hard_delete:
            return []
        now = now or datetime.now(UTC)
        cutoff = now - timedelta(days=policy.retention_days)
        return [ts for ts in record_timestamps if ts < cutoff]
