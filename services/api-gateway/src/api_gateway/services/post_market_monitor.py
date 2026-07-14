"""Post-market monitoring — drift detection and accuracy regression (EU AI Act Art. 72)."""

from __future__ import annotations

import logging
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.llm_observer import LLMInteraction
from api_gateway.services.compliance_platform.platform import CompliancePlatformService

logger = logging.getLogger(__name__)

# Rolling window for baseline comparison
BASELINE_WINDOW_DAYS = 30
CURRENT_WINDOW_DAYS = 7
DRIFT_WARNING_PCT = 15.0
DRIFT_CRITICAL_PCT = 30.0


class PostMarketMonitorService:
    """Analyzes LLM interaction quality metrics and feeds risk register on drift."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._compliance = CompliancePlatformService(session)

    async def analyze_agent_accuracy(self, agent_id: str) -> list[dict[str, Any]]:
        """Compare recent success rate vs baseline; emit drift alerts."""
        now = datetime.now(UTC)
        baseline_start = now - timedelta(days=BASELINE_WINDOW_DAYS + CURRENT_WINDOW_DAYS)
        current_start = now - timedelta(days=CURRENT_WINDOW_DAYS)

        baseline_rate = await self._success_rate(agent_id, baseline_start, current_start)
        current_rate = await self._success_rate(agent_id, current_start, now)

        alerts = []
        if baseline_rate > 0:
            drift_pct = abs((current_rate - baseline_rate) / baseline_rate * 100)
            if drift_pct >= DRIFT_WARNING_PCT:
                result = await self._compliance.record_drift_metric(
                    agent_id=agent_id,
                    model="aggregate",
                    metric_type="success_rate",
                    baseline=baseline_rate,
                    current=current_rate,
                )
                alerts.append(result)
                logger.warning(
                    "Post-market drift detected",
                    agent_id=agent_id,
                    drift_pct=drift_pct,
                    alert_level=result.get("alert_level"),
                )
        return alerts

    async def _success_rate(
        self, agent_id: str, start: datetime, end: datetime
    ) -> float:
        total_result = await self._session.execute(
            select(func.count())
            .select_from(LLMInteraction)
            .where(
                LLMInteraction.agent_id == agent_id,
                LLMInteraction.timestamp >= start,
                LLMInteraction.timestamp < end,
            )
        )
        total = total_result.scalar() or 0
        if total == 0:
            return 1.0
        success_result = await self._session.execute(
            select(func.count())
            .select_from(LLMInteraction)
            .where(
                LLMInteraction.agent_id == agent_id,
                LLMInteraction.timestamp >= start,
                LLMInteraction.timestamp < end,
                LLMInteraction.status == "success",
            )
        )
        success = success_result.scalar() or 0
        return success / total

    async def run_scheduled_analysis(self) -> dict[str, Any]:
        """Analyze all agents with recent LLM activity."""
        week_ago = datetime.now(UTC) - timedelta(days=7)
        agents_result = await self._session.execute(
            select(LLMInteraction.agent_id)
            .where(
                LLMInteraction.agent_id.isnot(None),
                LLMInteraction.timestamp >= week_ago,
            )
            .distinct()
        )
        agent_ids = [r for r in agents_result.scalars().all() if r]
        all_alerts: dict[str, list] = defaultdict(list)
        for agent_id in agent_ids:
            alerts = await self.analyze_agent_accuracy(agent_id)
            if alerts:
                all_alerts[agent_id] = alerts
        return {"agents_analyzed": len(agent_ids), "drift_alerts": dict(all_alerts)}


async def run_post_market_job(session_factory: Any) -> None:
    """Scheduled job entry point for APScheduler."""
    async with session_factory() as session:
        monitor = PostMarketMonitorService(session)
        result = await monitor.run_scheduled_analysis()
        await session.commit()
        logger.info("Post-market monitoring complete", **result)
