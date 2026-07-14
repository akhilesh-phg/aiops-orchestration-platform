"""Confidence scoring v1 — model confidence + environment risk weight."""

from __future__ import annotations

from enum import StrEnum


class ConfidenceLevel(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    REJECTED = "rejected"


# Risk weight: higher in production → lower effective confidence
ENVIRONMENT_RISK: dict[str, float] = {
    "production": 0.90,
    "prod": 0.90,
    "staging": 0.50,
    "stage": 0.50,
    "development": 0.20,
    "dev": 0.20,
}


class ConfidenceScorer:
    """Phase 1 confidence scorer: model confidence blended with environment risk."""

    def score(
        self,
        *,
        model_confidence: float,
        environment: str = "staging",
        complexity: float = 0.5,
    ) -> float:
        """Return a 0.0–1.0 confidence score."""
        risk = ENVIRONMENT_RISK.get(environment.lower(), 0.50)
        safety_factor = 1.0 - risk
        complexity_penalty = complexity * 0.15
        raw = (model_confidence * 0.7) + (safety_factor * 0.3) - complexity_penalty
        return round(max(0.0, min(1.0, raw)), 3)

    def level(self, score: float) -> ConfidenceLevel:
        if score >= 0.85:
            return ConfidenceLevel.HIGH
        if score >= 0.60:
            return ConfidenceLevel.MEDIUM
        if score >= 0.30:
            return ConfidenceLevel.LOW
        return ConfidenceLevel.REJECTED

    def requires_approval(self, score: float, mode: str) -> bool:
        if mode == "advisory":
            return False
        if mode == "supervised":
            return True
        return score < 0.85

    def should_auto_execute(self, score: float, mode: str) -> bool:
        return mode == "autonomous" and score >= 0.85

    def should_reject(self, score: float, mode: str) -> bool:
        return mode == "autonomous" and score < 0.30
