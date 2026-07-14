"""Agent mode promotion — Advisory → Supervised → Autonomous with eligibility checks."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from aiops_orchestrator.modes import AgentMode


class PromotionResult(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"
    ALREADY_AT_MAX = "already_at_max"


MODE_ORDER = [AgentMode.ADVISORY, AgentMode.SUPERVISED, AgentMode.AUTONOMOUS]

# Minimum successful tasks and average confidence to promote
PROMOTION_THRESHOLDS: dict[AgentMode, dict[str, float | int]] = {
    AgentMode.ADVISORY: {"min_tasks": 10, "min_avg_confidence": 0.75, "max_rejection_rate": 0.10},
    AgentMode.SUPERVISED: {"min_tasks": 25, "min_avg_confidence": 0.85, "max_rejection_rate": 0.05},
}


@dataclass
class PromotionEligibility:
    eligible: bool
    current_mode: AgentMode
    target_mode: AgentMode | None
    reason: str
    metrics: dict[str, float | int]


class ModePromotionService:
    """Evaluates whether an agent can be promoted to the next operating mode."""

    def next_mode(self, current: AgentMode) -> AgentMode | None:
        try:
            idx = MODE_ORDER.index(current)
        except ValueError:
            return None
        if idx >= len(MODE_ORDER) - 1:
            return None
        return MODE_ORDER[idx + 1]

    def evaluate(
        self,
        *,
        current_mode: AgentMode,
        total_tasks: int,
        completed_tasks: int,
        rejected_tasks: int,
        avg_confidence: float | None,
    ) -> PromotionEligibility:
        target = self.next_mode(current_mode)
        if target is None:
            return PromotionEligibility(
                eligible=False,
                current_mode=current_mode,
                target_mode=None,
                reason="Agent is already at maximum autonomy level",
                metrics=self._metrics(total_tasks, completed_tasks, rejected_tasks, avg_confidence),
            )

        thresholds = PROMOTION_THRESHOLDS[current_mode]
        metrics = self._metrics(total_tasks, completed_tasks, rejected_tasks, avg_confidence)

        if total_tasks < thresholds["min_tasks"]:
            return PromotionEligibility(
                eligible=False,
                current_mode=current_mode,
                target_mode=target,
                reason=f"Requires at least {thresholds['min_tasks']} tasks (have {total_tasks})",
                metrics=metrics,
            )

        if avg_confidence is None or avg_confidence < thresholds["min_avg_confidence"]:
            return PromotionEligibility(
                eligible=False,
                current_mode=current_mode,
                target_mode=target,
                reason=f"Average confidence must be >= {thresholds['min_avg_confidence']}",
                metrics=metrics,
            )

        rejection_rate = rejected_tasks / total_tasks if total_tasks else 0
        if rejection_rate > thresholds["max_rejection_rate"]:
            return PromotionEligibility(
                eligible=False,
                current_mode=current_mode,
                target_mode=target,
                reason=f"Rejection rate {rejection_rate:.1%} exceeds {thresholds['max_rejection_rate']:.0%}",
                metrics=metrics,
            )

        return PromotionEligibility(
            eligible=True,
            current_mode=current_mode,
            target_mode=target,
            reason=f"Eligible for promotion to {target.value}",
            metrics=metrics,
        )

    def promote(self, current: AgentMode) -> tuple[AgentMode, PromotionResult]:
        target = self.next_mode(current)
        if target is None:
            return current, PromotionResult.ALREADY_AT_MAX
        return target, PromotionResult.APPROVED

    @staticmethod
    def _metrics(
        total: int,
        completed: int,
        rejected: int,
        avg_confidence: float | None,
    ) -> dict[str, float | int]:
        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "rejected_tasks": rejected,
            "rejection_rate": round(rejected / total, 3) if total else 0.0,
            "avg_confidence": round(avg_confidence, 3) if avg_confidence is not None else 0.0,
        }
