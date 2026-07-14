"""Basic reporting — agent activity summaries from PostgreSQL."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.activity import ActivityEvent
from api_gateway.models.agent import Agent, AgentTask
from api_gateway.models.audit import AuditLogEntry
from api_gateway.schemas.reports import (
    ActivityReportResponse,
    AgentActivitySummary,
    ComplianceReportResponse,
    ConfidenceDistribution,
    ConfidenceReportResponse,
)


class ReportService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def agent_activity_summary(self, *, period_days: int = 7) -> ActivityReportResponse:
        since = datetime.now(UTC) - timedelta(days=period_days)

        agents_result = await self._session.execute(select(Agent).order_by(Agent.name))
        agents = list(agents_result.scalars().all())

        summaries: list[AgentActivitySummary] = []
        total_tasks = 0

        for agent in agents:
            tasks_result = await self._session.execute(
                select(AgentTask).where(
                    AgentTask.agent_id == agent.id,
                    AgentTask.created_at >= since,
                )
            )
            tasks = list(tasks_result.scalars().all())
            total_tasks += len(tasks)

            completed = sum(1 for t in tasks if t.status in ("completed", "recommending"))
            pending = sum(1 for t in tasks if t.requires_approval or t.status == "awaiting_approval")
            rejected = sum(1 for t in tasks if t.status == "rejected")
            confidences = [t.confidence_score for t in tasks if t.confidence_score is not None]
            avg_conf = sum(confidences) / len(confidences) if confidences else None

            summaries.append(
                AgentActivitySummary(
                    agent_id=str(agent.id),
                    agent_name=agent.name,
                    agent_type=agent.agent_type,
                    mode=agent.mode,
                    environment=agent.environment,
                    total_tasks=len(tasks),
                    completed_tasks=completed,
                    pending_approval_tasks=pending,
                    rejected_tasks=rejected,
                    avg_confidence=round(avg_conf, 3) if avg_conf is not None else None,
                )
            )

        event_counts_result = await self._session.execute(
            select(ActivityEvent.event_type, func.count())
            .where(ActivityEvent.timestamp >= since)
            .group_by(ActivityEvent.event_type)
        )
        event_counts = {row[0]: row[1] for row in event_counts_result.all()}

        return ActivityReportResponse(
            generated_at=datetime.now(UTC),
            period_days=period_days,
            total_tasks=total_tasks,
            total_agents=len(agents),
            agents=summaries,
            event_counts_by_type=event_counts,
        )

    async def confidence_report(self, *, period_days: int = 7) -> ConfidenceReportResponse:
        since = datetime.now(UTC) - timedelta(days=period_days)
        result = await self._session.execute(
            select(AgentTask, Agent.agent_type)
            .join(Agent, AgentTask.agent_id == Agent.id)
            .where(
                AgentTask.created_at >= since,
                AgentTask.confidence_score.isnot(None),
            )
        )
        rows = result.all()

        distribution = ConfidenceDistribution()
        by_type: dict[str, list[float]] = {}
        scores: list[float] = []

        for task, agent_type in rows:
            score = task.confidence_score
            if score is None:
                continue
            scores.append(score)
            by_type.setdefault(agent_type, []).append(score)
            if score >= 0.85:
                distribution.high += 1
            elif score >= 0.60:
                distribution.medium += 1
            elif score >= 0.30:
                distribution.low += 1
            else:
                distribution.rejected += 1

        avg_by_type = {
            agent_type: round(sum(vals) / len(vals), 3)
            for agent_type, vals in by_type.items()
            if vals
        }

        return ConfidenceReportResponse(
            generated_at=datetime.now(UTC),
            period_days=period_days,
            total_scored_tasks=len(scores),
            avg_confidence=round(sum(scores) / len(scores), 3) if scores else None,
            distribution=distribution,
            by_agent_type=avg_by_type,
        )

    async def compliance_report(self, *, period_days: int = 7) -> ComplianceReportResponse:
        since = datetime.now(UTC) - timedelta(days=period_days)

        audit_result = await self._session.execute(
            select(func.count(AuditLogEntry.id)).where(AuditLogEntry.timestamp >= since)
        )
        total_audit = audit_result.scalar() or 0

        denied_result = await self._session.execute(
            select(func.count(AuditLogEntry.id)).where(
                AuditLogEntry.timestamp >= since,
                AuditLogEntry.outcome == "denied",
            )
        )
        denied = denied_result.scalar() or 0

        pending_result = await self._session.execute(
            select(func.count(AgentTask.id)).where(
                AgentTask.created_at >= since,
                AgentTask.requires_approval.is_(True),
                AgentTask.approved_at.is_(None),
            )
        )
        pending = pending_result.scalar() or 0

        autonomous_result = await self._session.execute(
            select(func.count(Agent.id)).where(Agent.mode == "autonomous")
        )
        autonomous = autonomous_result.scalar() or 0

        return ComplianceReportResponse(
            generated_at=datetime.now(UTC),
            period_days=period_days,
            total_audit_events=total_audit,
            denied_actions=denied,
            approval_pending=pending,
            agents_in_autonomous_mode=autonomous,
            classification_summary={
                "PUBLIC": 0,
                "INTERNAL": total_audit,
                "CONFIDENTIAL": 0,
                "RESTRICTED": 0,
            },
        )
