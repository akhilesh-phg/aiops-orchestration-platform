"""Agent mode promotion service — evaluates eligibility and applies promotions."""

from __future__ import annotations

from uuid import UUID

from aiops_orchestrator import AgentMode, ModePromotionService, PromotionEligibility
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent, AgentTask


class AgentModePromotionService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._promotion = ModePromotionService()

    async def evaluate(self, agent_id: UUID) -> PromotionEligibility:
        agent = await self._get_agent(agent_id)
        if not agent:
            raise ValueError("Agent not found")

        stats = await self._task_stats(agent_id)
        return self._promotion.evaluate(
            current_mode=AgentMode(agent.mode),
            total_tasks=stats["total"],
            completed_tasks=stats["completed"],
            rejected_tasks=stats["rejected"],
            avg_confidence=stats["avg_confidence"],
        )

    async def promote(self, agent_id: UUID, *, force: bool = False) -> tuple[Agent, PromotionEligibility]:
        agent = await self._get_agent(agent_id)
        if not agent:
            raise ValueError("Agent not found")

        eligibility = await self.evaluate(agent_id)
        if not eligibility.eligible and not force:
            return agent, eligibility

        new_mode, _ = self._promotion.promote(AgentMode(agent.mode))
        if new_mode.value == agent.mode:
            return agent, eligibility

        agent.mode = new_mode.value
        await self._session.flush()
        return agent, eligibility

    async def _get_agent(self, agent_id: UUID) -> Agent | None:
        result = await self._session.execute(select(Agent).where(Agent.id == agent_id))
        return result.scalar_one_or_none()

    async def _task_stats(self, agent_id: UUID) -> dict[str, int | float | None]:
        result = await self._session.execute(
            select(
                func.count(AgentTask.id),
                func.count(AgentTask.id).filter(AgentTask.status.in_(("completed", "recommending"))),
                func.count(AgentTask.id).filter(AgentTask.status == "rejected"),
                func.avg(AgentTask.confidence_score),
            ).where(AgentTask.agent_id == agent_id)
        )
        row = result.one()
        return {
            "total": row[0] or 0,
            "completed": row[1] or 0,
            "rejected": row[2] or 0,
            "avg_confidence": float(row[3]) if row[3] is not None else None,
        }
