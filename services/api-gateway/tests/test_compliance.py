"""Phase 2 compliance tests."""

import pytest

from aiops_shared.compliance import (
    DSRService,
    DSRType,
    EvidenceCollector,
    PromptSanitizer,
    RetentionPolicyEngine,
    SeparationOfDutiesChecker,
)


@pytest.fixture
def sanitizer():
    return PromptSanitizer()


def test_prompt_sanitizer_masks_email():
    sanitizer = PromptSanitizer(block_on_restricted=False)
    result = sanitizer.sanitize("Contact john.doe@example.com for access")
    assert "john.doe@example.com" not in result.sanitized_text
    assert result.blocked is False


def test_prompt_sanitizer_blocks_restricted():
    sanitizer = PromptSanitizer(block_on_restricted=True)
    result = sanitizer.sanitize("Patient MRN 12345 diagnosis recorded")
    assert result.blocked is True


def test_retention_engine_defaults():
    engine = RetentionPolicyEngine()
    policies = engine.list_policies()
    assert len(policies) >= 8
    actions = engine.evaluate()
    assert any(a.action == "purge" for a in actions)


def test_dsr_access_workflow():
    service = DSRService()
    req = service.create("user@example.com", DSRType.ACCESS, requested_by="admin")
    service.start_processing(req.id)
    completed = service.complete_access(req.id, "s3://exports/dsr.json")
    assert completed.status.value == "completed"
    assert completed.export_uri is not None


def test_separation_of_duties_self_approval():
    sod = SeparationOfDutiesChecker()
    violation = sod.check_approval(requester_id="user-1", approver_id="user-1")
    assert violation is not None
    assert violation.rule == "approval_self_approval"


def test_evidence_collector_framework_mapping():
    from aiops_shared.compliance.evidence import EvidenceType

    collector = EvidenceCollector()
    item = collector.collect(EvidenceType.ACCESS_LOGS, source="audit", summary="test")
    assert any("SOC2" in m for m in item.framework_mappings)


def test_compliance_engine_dashboard():
    from api_gateway.services.compliance_engine import ComplianceEngineService

    service = ComplianceEngineService()
    data = service.get_dashboard()
    assert "overall_score" in data
    assert "frameworks" in data
    assert data["sod_enabled"] is True


def test_compliance_engine_evidence_collect():
    from api_gateway.services.compliance_engine import ComplianceEngineService

    service = ComplianceEngineService()
    items = service.collect_all_evidence()
    assert len(items) >= 9


def test_compliance_engine_sod_via_service():
    from api_gateway.services.compliance_engine import ComplianceEngineService

    service = ComplianceEngineService()
    violation = service.sod.check_approval(requester_id="a", approver_id="a")
    assert violation is not None
