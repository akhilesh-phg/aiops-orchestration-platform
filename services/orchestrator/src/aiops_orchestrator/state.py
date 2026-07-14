"""Agent runtime state definitions."""

from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    task_id: str
    agent_id: str
    agent_type: str
    mode: str
    status: str
    input: dict[str, Any]
    plan: dict[str, Any]
    recommendation: dict[str, Any]
    confidence_score: float
    confidence_level: str
    requires_approval: bool
    result: dict[str, Any]
    error: str | None
