"""CI/CD Agent — build failure analysis and fix suggestions (Advisory mode)."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class CICDAgent(BaseAgent):
    agent_type = "cicd"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        owner = task_input.get("owner", "org")
        repo = task_input.get("repo", "app")
        workflow_run_id = task_input.get("workflow_run_id")
        failure_log = task_input.get("failure_log", "")
        target = task_input.get("target", f"{owner}/{repo}")

        steps = [
            {
                "action": "fetch_workflow_run",
                "params": {"owner": owner, "repo": repo, "run_id": workflow_run_id},
            },
            {
                "action": "analyze_failure_log",
                "params": {"log_excerpt": failure_log[:2000] if failure_log else ""},
            },
            {
                "action": "suggest_fix",
                "params": {"failure_type": self._classify_failure(failure_log)},
            },
        ]

        if task_input.get("trigger_rebuild"):
            steps.append(
                {
                    "action": "trigger_workflow",
                    "params": {
                        "owner": owner,
                        "repo": repo,
                        "workflow_id": task_input.get("workflow_id", "ci.yml"),
                        "ref": task_input.get("ref", "main"),
                    },
                }
            )

        return {
            "steps": steps,
            "summary": f"CI/CD analysis for {target} ({environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "ci_failure_fix",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        failure_log = task_input.get("failure_log", "")
        if not failure_log:
            return 0.55
        failure_type = self._classify_failure(failure_log)
        confidence_map = {
            "test_failure": 0.82,
            "lint_failure": 0.88,
            "dependency_failure": 0.75,
            "timeout": 0.65,
            "unknown": 0.50,
        }
        return confidence_map.get(failure_type, 0.60)

    def _classify_failure(self, log: str) -> str:
        log_lower = log.lower()
        if "test" in log_lower and ("failed" in log_lower or "error" in log_lower):
            return "test_failure"
        if "lint" in log_lower or "eslint" in log_lower or "ruff" in log_lower:
            return "lint_failure"
        if "npm err" in log_lower or "pip install" in log_lower or "dependency" in log_lower:
            return "dependency_failure"
        if "timeout" in log_lower or "timed out" in log_lower:
            return "timeout"
        return "unknown"
