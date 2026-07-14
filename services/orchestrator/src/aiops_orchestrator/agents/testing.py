"""Testing Agent — test strategy, case generation, coverage and flaky test analysis."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class TestingAgent(BaseAgent):
    agent_type = "testing"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        repo = task_input.get("repo", "app")
        framework = task_input.get("framework", "pytest")

        steps = [
            {
                "action": "analyze_coverage",
                "params": {"repo": repo, "coverage_report": task_input.get("coverage_report")},
            },
            {
                "action": "detect_flaky_tests",
                "params": {"test_history": task_input.get("test_history", [])},
            },
            {
                "action": "suggest_test_cases",
                "params": {"changed_files": task_input.get("changed_files", []), "framework": framework},
            },
        ]

        if task_input.get("generate_tests"):
            steps.append(
                {
                    "action": "generate_test_scaffold",
                    "params": {"framework": framework, "target_module": task_input.get("target_module")},
                }
            )

        return {
            "steps": steps,
            "summary": f"Testing analysis for {repo} ({environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "testing",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        coverage = task_input.get("coverage_percent")
        if coverage is not None:
            if coverage >= 80:
                return 0.85
            if coverage >= 60:
                return 0.72
            return 0.60
        return 0.68
