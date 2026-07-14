"""Optional connector step execution for demo and feature-flagged production."""

from __future__ import annotations

import os
from typing import Any

from aiops_connectors.registry import create_connector


def _execute_enabled() -> bool:
    return os.environ.get("EXECUTE_CONNECTOR_STEPS", "").lower() in ("1", "true", "yes")


async def execute_plan_steps(
    plan: dict[str, Any],
    *,
    connector_bindings: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Walk plan steps and invoke bound connectors when EXECUTE_CONNECTOR_STEPS is on."""
    if not _execute_enabled():
        return {
            "executed": True,
            "steps_completed": len(plan.get("steps", [])),
            "connector_results": [],
            "stub": True,
        }

    steps = plan.get("steps", [])
    bindings = {b["connector_id"]: b for b in (connector_bindings or [])}
    results: list[dict[str, Any]] = []

    for step in steps:
        action = step.get("action")
        if not action:
            continue
        params = step.get("params", {})
        binding = step.get("connector_binding") or bindings.get(step.get("connector_id", ""))
        if not binding:
            continue
        try:
            instance = create_connector(
                binding["connector_type"],
                binding["connector_id"],
                binding.get("config"),
            )
            creds = binding.get("credentials", {"token": "demo"})
            await instance.authenticate(creds)
            result = await instance.execute(action, params)
            results.append(
                {
                    "action": action,
                    "success": result.success,
                    "data": result.data,
                    "error": result.error,
                }
            )
        except Exception as exc:
            results.append({"action": action, "success": False, "error": str(exc)})

    return {
        "executed": True,
        "steps_completed": len(steps),
        "connector_results": results,
        "message": "Connector steps executed",
    }
