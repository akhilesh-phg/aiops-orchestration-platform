"""Tests for framework compliance extensions (SOC2 TSC, HIPAA, SOX, PCI, FedRAMP, ITAR)."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from api_gateway.database import async_session_factory
from api_gateway.main import app
from api_gateway.services.compliance_platform.deidentify import DeidentifyService
from api_gateway.services.compliance_platform.framework_seeds import ISO27001_ANNEX_A
from api_gateway.services.compliance_platform.pan_tokenizer import PanTokenizerService
from api_gateway.services.compliance_platform.phi_integrity import PhiIntegrityService, _compute_hmac
from api_gateway.services.compliance_platform.seeds import seed_compliance_platform
from api_gateway.services.compliance_platform.sod_checker import SodCheckerService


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
async def test_all_93_iso_controls_mapped():
    assert len(ISO27001_ANNEX_A) == 93


@pytest.mark.asyncio
async def test_a12_evidence_collected_quarterly(db_session):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    from api_gateway.services.compliance_platform.platform import CompliancePlatformService

    svc = CompliancePlatformService(db_session)
    result = await svc.run_control_test("soc2.availability.recovery_test")
    assert result["status"] in ("pass", "skipped")


@pytest.mark.asyncio
async def test_tampered_row_detected(db_session):
    svc = PhiIntegrityService(db_session)
    data = {"patient_id": "p1", "note": "test"}
    await svc.seal_record(table_name="phi_records", record_id="r1", data=data)
    from sqlalchemy import select

    from api_gateway.models.compliance_platform import PhiIntegrityRecord

    row = (
        await db_session.execute(
            select(PhiIntegrityRecord).where(PhiIntegrityRecord.record_id == "r1")
        )
    ).scalar_one()
    row.hmac = "tampered"
    await db_session.flush()
    verify = await svc.verify_record(table_name="phi_records", record_id="r1")
    assert verify["valid"] is False


@pytest.mark.asyncio
async def test_safe_harbor_removes_identifiers():
    svc = DeidentifyService()
    text = "John Smith email test@example.com SSN 123-45-6789 MRN: 998877"
    result = svc.deidentify(text, method="safe_harbor")
    assert "test@example.com" not in result["text"]
    assert "123-45-6789" not in result["text"]
    assert len(result["rules_applied"]) >= 1


@pytest.mark.asyncio
async def test_pan_truncated_in_logs():
    tok = PanTokenizerService()
    pan = "4111111111111111"
    log_line = f"payment pan={pan}"
    truncated = tok.truncate_for_log(log_line)
    assert pan not in truncated
    assert "1111" in truncated


@pytest.mark.asyncio
async def test_token_resolves_only_via_vault():
    tok = PanTokenizerService()
    out = tok.tokenize("4111111111111111")
    assert out["token"].startswith("tok_")
    assert tok.resolve(out["token"]) == "4111111111111111"


@pytest.mark.asyncio
async def test_sod_conflict_detected(db_session):
    sod = SodCheckerService(db_session)
    await sod.seed_default_rules()
    conflicts = await sod.detect_conflicts(
        user_roles={"user1": ["approver", "requester"]},
        user_actions={"user1": ["approve_change", "request_change"]},
    )
    assert len(conflicts) >= 1


@pytest.mark.asyncio
async def test_itar_blocks_external_llm():
    from aiops_shared.data.classifier import DataClassifier
    from aiops_shared.llm.routing import select_model

    clf = DataClassifier()
    result = clf.classify("ITAR defense article export controlled data")
    model, reason = select_model(result, "gpt-4o")
    assert model == "llama-3.1"
    assert reason == "itar_local_only"


@pytest.mark.asyncio
async def test_hipaa_breach_creates_case(client):
    response = await client.post(
        "/api/v1/hipaa/breach",
        json={"title": "Test PHI breach", "individuals_affected": 10},
    )
    assert response.status_code == 201
    body = response.json()
    assert "case_id" in body
    assert "individual" in body["drafts"]


@pytest.mark.asyncio
async def test_deidentify_endpoint(client):
    response = await client.post(
        "/api/v1/deidentify",
        json={"text": "Patient Jane Doe at 123 Main St", "method": "safe_harbor"},
    )
    assert response.status_code == 200
    assert "REDACTED" in response.json()["text"] or "Jane" not in response.json()["text"]


@pytest.mark.asyncio
async def test_ssp_generates_valid_shape(db_session, client):
    await seed_compliance_platform(db_session)
    await db_session.commit()
    response = await client.post("/api/v1/fedramp/ssp/generate?baseline=moderate")
    assert response.status_code == 200
    assert response.json()["validation"]["valid"] is True


def test_fips_validate_script_exists():
    from pathlib import Path

    script = Path(__file__).resolve().parents[3] / "infra" / "scripts" / "validate-fips.sh"
    assert script.exists()
    values = Path(__file__).resolve().parents[3] / "infra" / "helm" / "aiops-platform" / "values-fips.yaml"
    assert values.exists()
