"""Monitoring & Incident Agent — alert correlation and auto-triage (Advisory mode)."""

from __future__ import annotations

from typing import Any

from aiops_orchestrator.agents.base import BaseAgent


class MonitoringAgent(BaseAgent):
    agent_type = "monitoring"

    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        alerts = task_input.get("alerts", [])
        service = task_input.get("service", "unknown")
        severity = task_input.get("severity", "warning")

        correlated = self._correlate_alerts(alerts)
        triage = self._triage(correlated, severity)

        steps = [
            {
                "action": "ingest_alerts",
                "params": {"count": len(alerts), "source": task_input.get("source", "prometheus")},
            },
            {
                "action": "correlate",
                "params": {"groups": len(correlated), "root_cause": triage.get("root_cause")},
            },
            {
                "action": "triage",
                "params": {
                    "priority": triage["priority"],
                    "suggested_action": triage["suggested_action"],
                },
            },
        ]

        if task_input.get("create_incident"):
            steps.append(
                {
                    "action": "create_pagerduty_incident",
                    "params": {
                        "title": triage.get("title", f"Incident: {service}"),
                        "severity": triage["priority"],
                    },
                }
            )

        drift_check = self._check_accuracy_drift(task_input)

        return {
            "steps": steps,
            "summary": f"Incident triage for {service} — {triage['priority']} priority",
            "agent_type": self.agent_type,
            "recommendation_type": "incident_triage",
            "triage": triage,
            "correlated_groups": correlated,
            "post_market_monitoring": drift_check,
        }

    def _check_accuracy_drift(self, task_input: dict[str, Any]) -> dict[str, Any]:
        """Flag accuracy regression for post-market monitoring pipeline (EU AI Act Art. 72)."""
        baseline = task_input.get("accuracy_baseline", 0.95)
        current = task_input.get("accuracy_current", baseline)
        drift_pct = abs((current - baseline) / baseline * 100) if baseline else 0
        alert_level = "none"
        if drift_pct >= 30:
            alert_level = "critical"
        elif drift_pct >= 15:
            alert_level = "warning"
        return {
            "baseline": baseline,
            "current": current,
            "drift_pct": round(drift_pct, 2),
            "alert_level": alert_level,
            "feed_risk_register": alert_level != "none",
        }

    def model_confidence(self, task_input: dict[str, Any]) -> float:
        alerts = task_input.get("alerts", [])
        if not alerts:
            return 0.45
        if len(alerts) == 1:
            return 0.78
        if len(alerts) <= 5:
            return 0.72
        return 0.68

    def _correlate_alerts(self, alerts: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not alerts:
            return []
        groups: dict[str, list] = {}
        for alert in alerts:
            key = alert.get("labels", {}).get("service", alert.get("service", "default"))
            groups.setdefault(key, []).append(alert)
        return [{"service": k, "alerts": v, "count": len(v)} for k, v in groups.items()]

    def _triage(self, correlated: list[dict[str, Any]], severity: str) -> dict[str, Any]:
        total = sum(g["count"] for g in correlated)
        priority = "P1" if severity == "critical" or total >= 10 else "P2" if total >= 3 else "P3"
        root_cause = correlated[0]["service"] if correlated else "unknown"
        actions = {
            "P1": "Page on-call immediately; check recent deployments",
            "P2": "Investigate correlated alerts; review dashboards",
            "P3": "Monitor and document; schedule follow-up",
        }
        return {
            "priority": priority,
            "root_cause": root_cause,
            "suggested_action": actions[priority],
            "title": f"[{priority}] {root_cause} — {total} alert(s)",
        }
