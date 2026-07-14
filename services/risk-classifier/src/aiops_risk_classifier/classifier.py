"""Rule-based Annex III risk classification for (tenant, agent, environment)."""

from __future__ import annotations

from dataclasses import dataclass

from aiops_shared.risk_classifier import RiskLevel

from aiops_risk_classifier.annex_iii import (
    CRITICAL_INFRA_AGENT_TYPES,
    AnnexIIICategory,
)


@dataclass(frozen=True)
class ClassificationResult:
    risk_level: RiskLevel
    annex_iii_category: str | None
    justification: str

    @property
    def force_supervised(self) -> bool:
        return self.risk_level == RiskLevel.HIGH

    @property
    def allowed(self) -> bool:
        return self.risk_level != RiskLevel.PROHIBITED


def classify_agent(
    *,
    agent_type: str,
    environment: str,
    intent_tags: list[str] | None = None,
    prohibited_override: bool = False,
    annex_iii_category: str | None = None,
) -> ClassificationResult:
    """Classify an agent deployment without persistence (used for defaults and tests)."""
    tags = {t.lower() for t in (intent_tags or [])}

    if prohibited_override or "prohibited" in tags or "social_scoring" in tags:
        return ClassificationResult(
            risk_level=RiskLevel.PROHIBITED,
            annex_iii_category=None,
            justification="Prohibited practice detected (Article 5) or explicit prohibited classification",
        )

    if annex_iii_category:
        return ClassificationResult(
            risk_level=RiskLevel.HIGH,
            annex_iii_category=annex_iii_category,
            justification=f"Classified high-risk under Annex III category {annex_iii_category}",
        )

    if agent_type in CRITICAL_INFRA_AGENT_TYPES and environment in ("prod", "production"):
        cat = AnnexIIICategory.CRITICAL_INFRASTRUCTURE.value
        return ClassificationResult(
            risk_level=RiskLevel.HIGH,
            annex_iii_category=cat,
            justification=(
                f"Agent type '{agent_type}' in production acts on critical infrastructure "
                "(Annex III point 2)"
            ),
        )

    if agent_type in CRITICAL_INFRA_AGENT_TYPES:
        return ClassificationResult(
            risk_level=RiskLevel.LIMITED,
            annex_iii_category=AnnexIIICategory.CRITICAL_INFRASTRUCTURE.value,
            justification=f"Agent type '{agent_type}' may affect critical infrastructure in non-prod",
        )

    if "high_risk" in tags:
        return ClassificationResult(
            risk_level=RiskLevel.HIGH,
            annex_iii_category=AnnexIIICategory.ESSENTIAL_SERVICES.value,
            justification="Explicit high-risk intent tag",
        )

    return ClassificationResult(
        risk_level=RiskLevel.MINIMAL,
        annex_iii_category=None,
        justification="No Annex III high-risk category matched; minimal risk by default",
    )


class RiskClassificationEngine:
    """Stateful classifier with optional stored overrides (applied by api-gateway service)."""

    def classify(
        self,
        *,
        agent_type: str,
        environment: str,
        intent_tags: list[str] | None = None,
        stored_risk_level: str | None = None,
        stored_annex_category: str | None = None,
        stored_justification: str | None = None,
    ) -> ClassificationResult:
        if stored_risk_level:
            level = RiskLevel(stored_risk_level)
            return ClassificationResult(
                risk_level=level,
                annex_iii_category=stored_annex_category,
                justification=stored_justification or "Persisted classification",
            )
        return classify_agent(
            agent_type=agent_type,
            environment=environment,
            intent_tags=intent_tags,
            annex_iii_category=stored_annex_category,
        )
