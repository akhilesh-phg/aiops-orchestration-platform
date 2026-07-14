"""EU AI Act compliance tests."""

from __future__ import annotations

import pytest
from aiops_risk_classifier import classify_agent
from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.risk_classifier import RiskLevel

from api_gateway.services.opa import OPAService, _fallback_prohibitions


def test_classify_prohibited_blocks():
    result = classify_agent(agent_type="infrastructure", environment="prod", intent_tags=["social_scoring"])
    assert result.risk_level == RiskLevel.PROHIBITED
    assert not result.allowed


def test_classify_critical_infra_high_risk_in_prod():
    result = classify_agent(agent_type="infrastructure", environment="prod")
    assert result.risk_level == RiskLevel.HIGH
    assert result.force_supervised


def test_classify_minimal_for_advisory_types():
    result = classify_agent(agent_type="documentation", environment="staging")
    assert result.risk_level == RiskLevel.MINIMAL


def test_audit_event_types_defined():
    assert AuditEventType.EU_AI_ACT_KILL_SWITCH_TRIGGERED == "eu_ai_act.kill_switch.triggered"
    assert AuditEventType.EU_AI_ACT_TRANSPARENCY_DISCLOSURE == "eu_ai_act.transparency.disclosure"
    assert AuditEventType.EU_AI_ACT_RISK_EVENT == "eu_ai_act.risk_event"


@pytest.mark.asyncio
async def test_opa_fallback_prohibits_social_scoring():
    opa = OPAService()
    opa._enabled = False
    prohibited, reason = await opa.check_eu_ai_act_prohibitions(
        agent_type="security",
        action_type="execute",
        intent_tags=["social_scoring"],
    )
    assert prohibited
    assert "Article 5" in reason


def test_fallback_prohibitions_helper():
    prohibited, reason = _fallback_prohibitions(["manipulative_ai"])
    assert prohibited
    assert "manipulative_ai" in reason


def test_dataset_lineage_bias_screening():
    from api_gateway.services.dataset_lineage import DatasetLineageService

    metrics = DatasetLineageService._default_bias_screening(row_count=5000)
    assert metrics["status"] == "screened"
    assert "demographic_parity_difference" in metrics
