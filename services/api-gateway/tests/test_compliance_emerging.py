"""Tests for AML, DORA, NIS2, and US state privacy compliance modules."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from api_gateway.database import async_session_factory
from api_gateway.main import app
from api_gateway.services.compliance_platform.aml_rules import AmlRulesEngine
from api_gateway.services.compliance_platform.dora import DoraReadinessService
from api_gateway.services.compliance_platform.nis2 import Nis2ReadinessService
from api_gateway.services.compliance_platform.sanctions import (
    SanctionsScreeningService,
    jaro_winkler,
)
from api_gateway.services.compliance_platform.seeds import seed_compliance_platform
from api_gateway.services.compliance_platform.state_privacy import StatePrivacyService


@pytest.fixture
async def db_session():
    async with async_session_factory() as session:
        yield session


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


def test_jaro_winkler_exact_match():
    assert jaro_winkler("OSAMA BIN LADEN", "OSAMA BIN LADEN") == 1.0


def test_jaro_winkler_high_similarity():
    score = jaro_winkler("Osama Bin Laden", "OSAMA BIN LADEN")
    assert score >= 0.95


@pytest.mark.asyncio
async def test_sanctioned_name_blocked(db_session):
    svc = SanctionsScreeningService(db_session)
    result = await svc.screen_subject(
        subject_id="user-sdn-1",
        subject_name="Osama Bin Laden",
    )
    assert result["overall_status"] == "blocked"
    assert result["activation_allowed"] is False
    assert len(result["matches"]) >= 1


@pytest.mark.asyncio
async def test_clear_name_passes(db_session):
    svc = SanctionsScreeningService(db_session)
    result = await svc.screen_subject(
        subject_id="user-clear-1",
        subject_name="Alice Normal Customer",
    )
    assert result["overall_status"] == "clear"
    assert result["activation_allowed"] is True


@pytest.mark.asyncio
async def test_keycloak_webhook_blocks_sanctioned_user(client):
    response = await client.post(
        "/api/v1/aml/keycloak/user-created",
        json={
            "userId": "kc-user-1",
            "username": "obinladen",
            "firstName": "Osama",
            "lastName": "Bin Laden",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["activation_allowed"] is False
    assert body["overall_status"] == "blocked"


@pytest.mark.asyncio
async def test_transaction_triggers_alert_and_sar(db_session):
    engine = AmlRulesEngine(db_session)
    result = await engine.ingest_transaction(
        {
            "customer_id": "finance-cust-1",
            "amount": 15000.0,
            "currency": "USD",
            "agent_id": "finance-agent",
            "country": "US",
        }
    )
    assert result["transaction_id"]
    assert len(result["alerts"]) >= 1
    assert result["sar_filing"] is not None
    assert result["retention_days"] == 1825
    assert result["retention_hold"] is True


@pytest.mark.asyncio
async def test_geography_risk_triggers_alert(db_session):
    engine = AmlRulesEngine(db_session)
    result = await engine.ingest_transaction(
        {
            "customer_id": "finance-cust-2",
            "amount": 500.0,
            "country": "IR",
            "agent_id": "finance-agent",
        }
    )
    rule_ids = [a["rule_id"] for a in result["alerts"]]
    assert "geography_risk" in rule_ids


@pytest.mark.asyncio
async def test_cdd_case_opens(db_session):
    engine = AmlRulesEngine(db_session)
    case = await engine.open_cdd_case(customer_id="new-customer-1")
    assert case["case_type"] == "cdd"
    assert "case_id" in case


@pytest.mark.asyncio
async def test_dora_eu_ai_act_overlap_present(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    svc = DoraReadinessService(db_session)
    readiness = await svc.get_readiness()
    assert len(readiness["eu_ai_act_overlap"]) >= 1


@pytest.mark.asyncio
async def test_dora_all_categories_mapped(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    svc = DoraReadinessService(db_session)
    readiness = await svc.get_readiness()
    assert readiness["all_categories_mapped"] is True
    for cat in ("ict_risk_management", "incident_reporting", "resilience_testing", "third_party_risk"):
        assert readiness["category_coverage"][cat] is True


@pytest.mark.asyncio
async def test_dora_ict_supplier_register_exportable(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    svc = DoraReadinessService(db_session)
    register = await svc.export_ict_supplier_register()
    assert "suppliers" in register
    assert register["register_type"] == "ict_supplier_register"


@pytest.mark.asyncio
async def test_recurring_screening_rescreens_known_subjects(db_session):
    svc = SanctionsScreeningService(db_session)
    await svc.screen_subject(subject_id="recur-1", subject_name="Alice Normal Customer")
    await db_session.commit()
    result = await svc.run_recurring_screening(subject_ids=["recur-1"])
    assert result["rescreened_count"] == 1
    assert result["results"][0]["subject_id"] == "recur-1"


@pytest.mark.asyncio
async def test_agent_action_monitors_finance_agent(db_session):
    engine = AmlRulesEngine(db_session)
    result = await engine.ingest_agent_action(
        {
            "customer_id": "finance-cust-agent",
            "amount": 15000.0,
            "agent_id": "finance-agent",
            "action_type": "wire_transfer",
            "country": "US",
        }
    )
    assert result["monitored"] is True
    assert len(result["alerts"]) >= 1


@pytest.mark.asyncio
async def test_sar_filing_submit_workflow(db_session):
    engine = AmlRulesEngine(db_session)
    txn = await engine.ingest_transaction(
        {
            "customer_id": "finance-cust-sar",
            "amount": 15000.0,
            "agent_id": "finance-agent",
        }
    )
    filing_id = txn["sar_filing"]["id"]
    submitted = await engine.submit_filing(filing_id, submitted_by="compliance-officer")
    assert submitted["status"] == "filed"
    assert submitted["submitted_by"] == "compliance-officer"


@pytest.mark.asyncio
async def test_nis2_readiness_all_categories(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    svc = Nis2ReadinessService(db_session)
    readiness = await svc.get_readiness()
    assert readiness["all_controls_mapped"] is True
    assert "incident_sla_stages" in readiness
    assert readiness["supply_chain"]["checklist"]


@pytest.mark.asyncio
async def test_nis2_incident_three_stage_timers(db_session):
    svc = Nis2ReadinessService(db_session)
    incident = await svc.open_significant_incident(
        {
            "title": "Significant ICT disruption",
            "description": "Production monitoring agent unavailable for 4 hours",
        }
    )
    assert len(incident["stages"]) == 3
    stages = [s["stage"] for s in incident["stages"]]
    assert stages == ["early_warning", "notification", "final_report"]
    for stage in incident["stages"]:
        assert stage["draft"]
        assert stage["sla_due"]


@pytest.mark.asyncio
async def test_gpc_auto_applies_opt_out(db_session):
    svc = StatePrivacyService(db_session)
    result = await svc.apply_gpc_signal(
        subject_id="user-gpc-1", gpc_enabled=True
    )
    assert result["gpc_signal"] is True
    assert result["sale_opt_out"] is True
    assert result["sharing_opt_out"] is True
    assert result["sale_of_data"] is False


@pytest.mark.asyncio
async def test_gpc_header_endpoint(client):
    response = await client.post(
        "/api/v1/privacy/gpc?subject_id=user-gpc-2",
        headers={"Sec-GPC": "1"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["gpc_applied"] is True
    assert body["sale_opt_out"] is True


@pytest.mark.asyncio
async def test_state_privacy_coverage_matrix(client):
    response = await client.get("/api/v1/privacy/state-laws/coverage")
    assert response.status_code == 200
    body = response.json()
    assert "CA" in body["laws"]
    assert body["gpc_supported"] is True
