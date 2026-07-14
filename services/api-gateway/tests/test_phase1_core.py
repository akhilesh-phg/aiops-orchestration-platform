"""Phase 1 core platform unit tests."""

import pytest

from aiops_orchestrator import AgentMode, AgentRuntimeEngine
from aiops_shared.auth.roles import UserRole, role_at_least
from aiops_shared.logging.sanitize import sanitize_string
from api_gateway.services.opa import OPAService


def test_role_hierarchy():
    assert role_at_least(["super_admin"], UserRole.ADMIN)
    assert role_at_least(["admin"], UserRole.OPERATOR)
    assert role_at_least(["operator"], UserRole.VIEWER)
    assert not role_at_least(["viewer"], UserRole.OPERATOR)


def test_pii_sanitization():
    raw = "Contact user@example.com with Bearer secret-token-abc123"
    sanitized = sanitize_string(raw)
    assert "user@example.com" not in sanitized
    assert "secret-token-abc123" not in sanitized
    assert "[REDACTED]" in sanitized


def test_rbac_fallback_allows_viewer_read():
    opa = OPAService()
    opa._enabled = False
    allowed, reason = opa._rbac_fallback("GET", "/api/v1/activity", ["viewer"])
    assert allowed is True
    assert reason == "rbac"


def test_rbac_fallback_denies_viewer_write():
    opa = OPAService()
    opa._enabled = False
    allowed, _ = opa._rbac_fallback("POST", "/api/v1/connectors", ["viewer"])
    assert allowed is False


@pytest.mark.asyncio
async def test_agent_runtime_advisory_mode():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="test-agent",
        agent_type="cicd",
        mode=AgentMode.ADVISORY,
        task_input={"description": "Fix CI failure", "target": "main"},
    )
    assert result["status"] in ("completed", "recommending")
    assert result.get("recommendation") is not None
    assert result.get("result") is None or result.get("requires_approval") is False


@pytest.mark.asyncio
async def test_agent_runtime_supervised_requires_approval():
    engine = AgentRuntimeEngine()
    result = await engine.run_task(
        agent_id="test-agent",
        agent_type="monitoring",
        mode=AgentMode.SUPERVISED,
        task_input={"description": "Acknowledge incident"},
    )
    assert result["status"] == "awaiting_approval"
    assert result.get("requires_approval") is True
