"""Cost Agent — waste identification, rightsizing, budget alerts."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class CostAgent(BaseAgent):
    agent_type = "cost"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        provider = task_input.get("provider", "aws")
        period_days = task_input.get("period_days", 30)

        steps = [
            {
                "action": "analyze_spend",
                "params": {"provider": provider, "period_days": period_days},
            },
            {
                "action": "identify_waste",
                "params": {"threshold_percent": task_input.get("waste_threshold", 10)},
            },
            {
                "action": "recommend_rightsizing",
                "params": {"resources": task_input.get("resources", [])},
            },
        ]

        if task_input.get("include_reserved_instances"):
            steps.append(
                {
                    "action": "ri_recommendations",
                    "params": {"commitment_term": task_input.get("commitment_term", "1yr")},
                }
            )

        return {
            "steps": steps,
            "summary": f"Cost optimization analysis ({provider}, {environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "cost_optimization",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        if task_input.get("resources"):
            return 0.80
        return 0.70
