"""Phase 1 agent, confidence, and approval tests."""

import pytest

from aiops_orchestrator import AgentMode, AgentRuntimeEngine, ConfidenceScorer
from aiops_orchestrator.agents.cicd import CICDAgent
from aiops_orchestrator.agents.monitoring import MonitoringAgent
from aiops_orchestrator.confidence import ConfidenceLevel


def test_confidence_scorer_v1():
    scorer = ConfidenceScorer()
    prod_score = scorer.score(model_confidence=0.9, environment="production", complexity=0.5)
    dev_score = scorer.score(model_confidence=0.9, environment="development", complexity=0.5)
    assert dev_score > prod_score
    assert scorer.level(0.9) == ConfidenceLevel.HIGH
    assert scorer.level(0.7) == ConfidenceLevel.MEDIUM
    assert scorer.level(0.4) == ConfidenceLevel.LOW
    assert scorer.level(0.1) == ConfidenceLevel.REJECTED


def test_cicd_agent_plan():
    agent = CICDAgent()
    plan = agent.plan(
        {
            "owner": "acme",
            "repo": "api",
            "failure_log": "test failed: assertion error in test_auth",
        },
        "staging",
    )
    assert plan["agent_type"] == "cicd"
    assert len(plan["steps"]) >= 3
    assert agent.model_confidence({"failure_log": "test failed"}) > 0.7


def test_monitoring_agent_triage():
    agent = MonitoringAgent()
    plan = agent.plan(
        {
            "service": "payments-api",
            "severity": "critical",
            "alerts": [
                {"service": "payments-api", "labels": {"service": "payments-api"}},
                {"service": "payments-api", "labels": {"service": "payments-api"}},
            ],
        },
        "production",
    )
    assert plan["triage"]["priority"] == "P1"
    assert plan["agent_type"] == "monitoring"


@pytest.mark.asyncio
async def test_cicd_agent_advisory_recommends_only():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="cicd-1",
        agent_type="cicd",
        mode=AgentMode.ADVISORY,
        task_input={
            "owner": "acme",
            "repo": "api",
            "failure_log": "lint error: unused import",
            "environment": "staging",
        },
    )
    assert result.get("recommendation") is not None
    assert result.get("confidence_score") is not None
    assert result.get("result") is None or not result.get("result", {}).get("executed")


@pytest.mark.asyncio
async def test_monitoring_agent_advisory():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="mon-1",
        agent_type="monitoring",
        mode=AgentMode.ADVISORY,
        task_input={
            "service": "web",
            "alerts": [{"labels": {"service": "web"}}],
            "environment": "staging",
        },
    )
    assert result.get("recommendation") is not None
    rec = result["recommendation"]
    assert "confidence_score" in rec


@pytest.mark.asyncio
async def test_autonomous_low_confidence_rejected():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="mon-1",
        agent_type="monitoring",
        mode=AgentMode.AUTONOMOUS,
        task_input={
            "environment": "production",
            "blast_radius": "high",
            "alerts": [],
        },
    )
    # No alerts → low model confidence in production → should reject in autonomous
    assert result["status"] == "rejected"
