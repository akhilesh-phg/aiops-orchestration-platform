"""Phase 2 tests — agents, confidence v2, classification, connectors."""

import pytest

from aiops_connectors.registry import PHASE2_CONNECTORS, list_connector_types
from aiops_orchestrator import AgentMode, AgentRuntimeEngine, ConfidenceScorerV2, ModePromotionService
from aiops_orchestrator.agents import AGENT_REGISTRY, PHASE2_AGENTS
from aiops_orchestrator.agents.infrastructure import InfrastructureAgent
from aiops_orchestrator.agents.security import SecurityAgent
from aiops_shared.data import DataClassifier, PIIDetector, mask_pii


def test_phase2_connectors_count():
    assert len(list_connector_types(phase=2)) == 14
    assert PHASE2_CONNECTORS == set(list_connector_types(phase=2))


def test_phase2_agents_registered():
    assert PHASE2_AGENTS <= set(AGENT_REGISTRY.keys())
    assert len(PHASE2_AGENTS) == 6


def test_confidence_scorer_v2_breakdown():
    scorer = ConfidenceScorerV2()
    breakdown = scorer.score_with_breakdown(
        model_confidence=0.9,
        environment="production",
        complexity=0.3,
        agent_success_rate=0.95,
        connector_health_score=1.0,
        data_classification_penalty=0.05,
    )
    assert "score" in breakdown
    assert breakdown["score"] <= 1.0
    assert breakdown["level"] in ("high", "medium", "low", "rejected")


def test_infrastructure_agent_plan():
    agent = InfrastructureAgent()
    plan = agent.plan({"workspace": "prod", "drift_items": [{"id": "1"}]}, "staging")
    assert plan["agent_type"] == "infrastructure"
    assert len(plan["steps"]) >= 3


def test_security_agent_confidence_with_findings():
    agent = SecurityAgent()
    conf = agent.model_confidence({"findings": [{"severity": "CRITICAL"}]})
    assert conf >= 0.85


def test_mode_promotion_eligibility():
    service = ModePromotionService()
    result = service.evaluate(
        current_mode=AgentMode.ADVISORY,
        total_tasks=15,
        completed_tasks=14,
        rejected_tasks=1,
        avg_confidence=0.82,
    )
    assert result.eligible
    assert result.target_mode == AgentMode.SUPERVISED


def test_mode_promotion_rejects_low_confidence():
    service = ModePromotionService()
    result = service.evaluate(
        current_mode=AgentMode.ADVISORY,
        total_tasks=15,
        completed_tasks=14,
        rejected_tasks=1,
        avg_confidence=0.60,
    )
    assert not result.eligible


def test_data_classifier_restricted_phi():
    classifier = DataClassifier()
    result = classifier.classify("Patient MRN 12345 diagnosis recorded")
    assert result.classification.value == "RESTRICTED"


def test_pii_masking():
    text = "Contact john.doe@example.com for details"
    detector = PIIDetector()
    entities = detector.detect(text)
    masked = mask_pii(text, entities)
    assert "john.doe@example.com" not in masked
    assert "<EMAIL_ADDRESS>" in masked or "[REDACTED]" in masked or "@" not in masked.split("<")[0]


@pytest.mark.asyncio
async def test_infrastructure_agent_supervised():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="infra-1",
        agent_type="infrastructure",
        mode=AgentMode.SUPERVISED,
        task_input={"workspace": "network", "environment": "staging"},
    )
    assert result.get("requires_approval") is True
    assert result["status"] == "awaiting_approval"


@pytest.mark.asyncio
async def test_release_agent_advisory():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="rel-1",
        agent_type="release",
        mode=AgentMode.ADVISORY,
        task_input={
            "application": "api-gateway",
            "readiness_checks": [{"passed": True}, {"passed": True}],
            "environment": "staging",
        },
    )
    assert result.get("recommendation") is not None
