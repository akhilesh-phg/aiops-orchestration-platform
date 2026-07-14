"""Release Agent — release coordination, canary/blue-green, rollback decisions."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class ReleaseAgent(BaseAgent):
    agent_type = "release"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        application = task_input.get("application", task_input.get("service", "app"))
        strategy = task_input.get("strategy", "canary")

        steps = [
            {
                "action": "assess_release_readiness",
                "params": {
                    "application": application,
                    "version": task_input.get("version"),
                    "checks": task_input.get("readiness_checks", []),
                },
            },
            {
                "action": "plan_rollout",
                "params": {"strategy": strategy, "steps": task_input.get("rollout_steps", [10, 50, 100])},
            },
            {
                "action": "define_rollback_triggers",
                "params": {
                    "error_rate_threshold": task_input.get("error_rate_threshold", 0.05),
                    "latency_p99_ms": task_input.get("latency_p99_ms", 500),
                },
            },
        ]

        if task_input.get("execute_release"):
            steps.append(
                {
                    "action": "trigger_release",
                    "params": {
                        "application": application,
                        "gitops_tool": task_input.get("gitops_tool", "argocd"),
                    },
                }
            )

        return {
            "steps": steps,
            "summary": f"Release plan for {application} via {strategy} ({environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "release_orchestration",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        checks = task_input.get("readiness_checks", [])
        if not checks:
            return 0.55
        passed = sum(1 for c in checks if c.get("passed"))
        ratio = passed / len(checks) if checks else 0
        if ratio >= 1.0:
            return 0.88
        if ratio >= 0.8:
            return 0.72
        return 0.45
