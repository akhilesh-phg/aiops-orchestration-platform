"""Base agent interface for Phase 1 specialized agents."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    agent_type: str

    @abstractmethod
    def plan(self, task_input: dict[str, Any], environment: str) -> dict[str, Any]:
        """Generate an execution plan from task input."""

    @abstractmethod
    def model_confidence(self, task_input: dict[str, Any]) -> float:
        """Return the LLM/model self-reported confidence for this task."""

    def complexity(self, task_input: dict[str, Any]) -> float:
        """Estimate change complexity (0.0–1.0)."""
        blast_radius = task_input.get("blast_radius", "low")
        return {"low": 0.2, "medium": 0.5, "high": 0.8}.get(blast_radius, 0.4)
