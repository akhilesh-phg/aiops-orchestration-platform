"""Confidence scoring v2 — multi-factor scoring with historical performance weighting."""

from __future__ import annotations

from aiops_orchestrator.confidence import ENVIRONMENT_RISK, ConfidenceLevel, ConfidenceScorer


class ConfidenceScorerV2(ConfidenceScorer):
    """Phase 2 scorer: adds agent track record, connector health, and data classification factors."""

    def score(
        self,
        *,
        model_confidence: float,
        environment: str = "staging",
        complexity: float = 0.5,
        agent_success_rate: float | None = None,
        connector_health_score: float | None = None,
        data_classification_penalty: float = 0.0,
    ) -> float:
        base = super().score(
            model_confidence=model_confidence,
            environment=environment,
            complexity=complexity,
        )

        track_record_bonus = 0.0
        if agent_success_rate is not None:
            track_record_bonus = (agent_success_rate - 0.5) * 0.1

        connector_factor = 0.0
        if connector_health_score is not None:
            connector_factor = (connector_health_score - 0.5) * 0.05

        adjusted = base + track_record_bonus + connector_factor - data_classification_penalty
        return round(max(0.0, min(1.0, adjusted)), 3)

    def score_with_breakdown(
        self,
        *,
        model_confidence: float,
        environment: str = "staging",
        complexity: float = 0.5,
        agent_success_rate: float | None = None,
        connector_health_score: float | None = None,
        data_classification_penalty: float = 0.0,
    ) -> dict[str, float | str]:
        risk = ENVIRONMENT_RISK.get(environment.lower(), 0.50)
        final = self.score(
            model_confidence=model_confidence,
            environment=environment,
            complexity=complexity,
            agent_success_rate=agent_success_rate,
            connector_health_score=connector_health_score,
            data_classification_penalty=data_classification_penalty,
        )
        return {
            "score": final,
            "level": self.level(final).value,
            "model_confidence": model_confidence,
            "environment_risk": risk,
            "complexity": complexity,
            "agent_success_rate": agent_success_rate or 0.0,
            "connector_health_score": connector_health_score or 1.0,
            "data_classification_penalty": data_classification_penalty,
        }
