"""Infrastructure Agent — IaC, provisioning, drift detection, auto-remediation."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class InfrastructureAgent(BaseAgent):
    agent_type = "infrastructure"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        resource_type = task_input.get("resource_type", "terraform_workspace")
        target = task_input.get("target", task_input.get("workspace", "default"))

        steps = [
            {
                "action": "inventory_resources",
                "params": {"target": target, "provider": task_input.get("provider", "aws")},
            },
            {
                "action": "detect_drift",
                "params": {"workspace": target, "resource_type": resource_type},
            },
            {
                "action": "propose_remediation",
                "params": {"drift_items": task_input.get("drift_items", [])},
            },
        ]

        if task_input.get("apply_fix"):
            steps.append(
                {
                    "action": "apply_terraform",
                    "params": {"workspace": target, "auto_approve": False},
                }
            )

        return {
            "steps": steps,
            "summary": f"Infrastructure plan for {target} ({environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "infra_remediation",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        if task_input.get("drift_items"):
            return 0.78 if len(task_input["drift_items"]) <= 3 else 0.62
        if task_input.get("apply_fix"):
            return 0.55
        return 0.72
