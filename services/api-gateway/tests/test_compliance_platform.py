"""Compliance platform tests — controls, vendors, GDPR, EU AI Act Phase 3."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from api_gateway.database import async_session_factory
from api_gateway.main import app
from api_gateway.services.compliance_platform.platform import CompliancePlatformService
from api_gateway.services.compliance_platform.seeds import seed_compliance_platform


@pytest.fixture
async def db_session():
    async with async_session_factory() as session:
        yield session


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_seed_controls_idempotent(db_session):
    counts1 = await seed_compliance_platform(db_session)
    await db_session.commit()
    counts2 = await seed_compliance_platform(db_session)
    assert counts2["controls"] == 0
    assert counts1["controls"] >= 0


@pytest.mark.asyncio
async def test_filter_controls_by_framework(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    svc = CompliancePlatformService(db_session)
    gdpr_controls = await svc.list_controls(framework="gdpr")
    assert len(gdpr_controls) >= 1
    for c in gdpr_controls:
        assert any(m["framework"] == "gdpr" for m in c["framework_mappings"])


@pytest.mark.asyncio
async def test_subprocessor_change_creates_case(db_session):
    await seed_compliance_platform(db_session)
    svc = CompliancePlatformService(db_session)
    await svc.create_vendor(
        {
            "name": "Test Subprocessor Inc",
            "category": "saas",
            "risk_tier": "high",
            "is_subprocessor": True,
        }
    )
    await db_session.commit()
    from sqlalchemy import select
    from api_gateway.models.eu_ai_act import ComplianceCase

    result = await db_session.execute(
        select(ComplianceCase).where(ComplianceCase.case_type == "gdpr_subprocessor_change")
    )
    cases = list(result.scalars().all())
    assert any("Test Subprocessor" in (c.subject_id or "") for c in cases)


@pytest.mark.asyncio
async def test_purge_respects_legal_hold(db_session):
    svc = CompliancePlatformService(db_session)
    await svc.create_legal_hold(
        {
            "matter_id": "MATTER-001",
            "custodians": ["user@example.com"],
            "data_classes": ["llm_interactions"],
            "description": "Litigation hold",
        }
    )
    assert await svc.has_active_legal_hold("llm_interactions", "user@example.com")


@pytest.mark.asyncio
async def test_drift_auto_opens_risk(db_session):
    svc = CompliancePlatformService(db_session)
    risk = await svc.open_drift_risk(agent_id="agent-1", drift_pct=25.0, metric_type="accuracy")
    assert risk.scope == "agent:agent-1"
    assert "eu_ai_act" in risk.framework_tags


@pytest.mark.asyncio
async def test_two_criteria_triggers_dpia(db_session):
    svc = CompliancePlatformService(db_session)
    result = await svc.evaluate_dpia_triggers(
        agent_config={
            "agent_id": "agent-special",
            "automated_decisions": True,
            "special_category": True,
        }
    )
    assert result["triggered"] is True
    assert result["case_id"] is not None


@pytest.mark.asyncio
async def test_one_criterion_does_not_trigger(db_session):
    svc = CompliancePlatformService(db_session)
    result = await svc.evaluate_dpia_triggers(
        agent_config={"agent_id": "agent-simple", "automated_decisions": True}
    )
    assert result["triggered"] is False


@pytest.mark.asyncio
async def test_public_whistleblower_no_auth(client):
    response = await client.post(
        "/api/v1/public/whistleblower",
        json={"category": "fraud", "summary": "Test report for compliance"},
    )
    assert response.status_code == 201
    assert "ticket_code" in response.json()


@pytest.mark.asyncio
async def test_posture_endpoint_sums(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    svc = CompliancePlatformService(db_session)
    posture = await svc.get_posture()
    assert len(posture) >= 6
    for fw in posture:
        assert fw["total_controls"] >= 0


@pytest.mark.asyncio
async def test_opt_out_and_contest(db_session):
    svc = CompliancePlatformService(db_session)
    opted = await svc.set_opt_out(subject_id="subject-1")
    assert opted["opted_out"] is True
    assert await svc.is_opted_out("subject-1")
    decision = await svc.log_automated_decision(
        {
            "subject_id": "subject-1",
            "agent_id": "agent-1",
            "decision_id": "dec-1",
            "decision_summary": "Automated scaling action",
        }
    )
    from uuid import UUID

    contest = await svc.contest_decision(UUID(decision["id"]))
    assert contest["status"] == "open"


def test_conformity_metadata():
    meta = CompliancePlatformService.__new__(CompliancePlatformService)
    result = CompliancePlatformService.get_conformity_metadata(meta)
    assert result["annex"] == "VI"
    assert "ce_marking_metadata" in result


def test_monitoring_agent_drift_check():
    from aiops_orchestrator.agents.monitoring import MonitoringAgent

    agent = MonitoringAgent()
    plan = agent.plan({"accuracy_baseline": 0.95, "accuracy_current": 0.70, "service": "api"}, "prod")
    pm = plan["post_market_monitoring"]
    assert pm["alert_level"] == "critical"
    assert pm["feed_risk_register"] is True


def test_special_category_classifier():
    from aiops_shared.data.classifier import DataClassifier

    clf = DataClassifier()
    result = clf.classify("Patient biometric data for political opinion analysis")
    assert "special_category" in result.tags


def test_dsr_restriction_type():
    from aiops_shared.compliance.dsr import DSRType

    assert DSRType.RESTRICTION.value == "restriction"
    assert DSRType.OBJECTION.value == "objection"
