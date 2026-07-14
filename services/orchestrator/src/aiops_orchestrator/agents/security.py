"""Security Agent — vulnerability scanning, policy enforcement, secret rotation."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class SecurityAgent(BaseAgent):
    agent_type = "security"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        target = task_input.get("image") or task_input.get("repo", "unknown")
        severity_threshold = task_input.get("severity_threshold", "HIGH")

        steps = [
            {
                "action": "scan_vulnerabilities",
                "params": {"target": target, "scanner": task_input.get("scanner", "trivy")},
            },
            {
                "action": "evaluate_policies",
                "params": {"severity_threshold": severity_threshold, "opa_bundle": "security"},
            },
            {
                "action": "generate_remediation",
                "params": {"findings": task_input.get("findings", [])},
            },
        ]

        if task_input.get("rotate_secrets"):
            steps.append(
                {
                    "action": "rotate_secrets",
                    "params": {"paths": task_input.get("secret_paths", [])},
                }
            )

        return {
            "steps": steps,
            "summary": f"Security assessment for {target} ({environment})",
            "agent_type": self.agent_type,
            "recommendation_type": "security_remediation",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        findings = task_input.get("findings", [])
        critical = sum(1 for f in findings if f.get("severity") == "CRITICAL")
        if critical > 0:
            return 0.85
        if findings:
            return 0.75
        return 0.68
