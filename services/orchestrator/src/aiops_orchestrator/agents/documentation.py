"""Documentation Agent — auto-generate docs, runbooks, and ADRs from changes."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class DocumentationAgent(BaseAgent):
    agent_type = "documentation"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        change_type = task_input.get("change_type", "deployment")
        target = task_input.get("service") or task_input.get("repo", "service")

        steps = [
            {
                "action": "analyze_change",
                "params": {"change_type": change_type, "diff": task_input.get("diff", "")[:4000]},
            },
            {
                "action": "generate_runbook_update",
                "params": {"service": target, "format": task_input.get("format", "markdown")},
            },
            {
                "action": "draft_adr",
                "params": {"title": task_input.get("adr_title", f"Change to {target}")},
            },
        ]

        if task_input.get("publish_to"):
            steps.append(
                {
                    "action": "publish_docs",
                    "params": {"destination": task_input["publish_to"]},
                }
            )

        return {
            "steps": steps,
            "summary": f"Documentation update for {target} ({environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "documentation",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        if task_input.get("diff"):
            return 0.82
        return 0.65
