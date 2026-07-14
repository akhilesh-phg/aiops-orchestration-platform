"""CI guard: production build must not ship demo artifacts by default."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


def test_settings_demo_flags_default_off():
    os.environ.pop("DEMO_MODE", None)
    os.environ.pop("MOCK_CONNECTORS", None)
    os.environ.pop("MOCK_LLM", None)

    from api_gateway.config import Settings

    s = Settings()
    assert s.demo_mode is False
    assert s.mock_connectors is False
    assert s.mock_llm is False
    assert s.execute_connector_steps is False


def test_production_registry_has_no_demo_types_when_mock_off():
    from aiops_connectors.registry import CONNECTOR_TYPES, create_connector

    for name in CONNECTOR_TYPES:
        assert "_demo" not in name
        assert "Demo" not in CONNECTOR_TYPES[name].__name__

    os.environ.pop("MOCK_CONNECTORS", None)
    instance = create_connector("github", "test-id", {})
    assert "Demo" not in type(instance).__name__


def test_demo_control_routes_not_mounted_when_demo_off():
    os.environ.pop("DEMO_MODE", None)
    from api_gateway.config import settings
    from api_gateway.main import create_app

    assert settings.demo_mode is False
    app = create_app()
    paths = [getattr(r, "path", "") for r in app.routes]
    assert not any(p.startswith("/api/v1/demo/control") for p in paths)


def test_prod_keycloak_realm_has_no_demo_engineer_role():
    realm_path = ROOT / "infra" / "keycloak" / "realm-aiops.json"
    data = json.loads(realm_path.read_text())
    role_names = [r["name"] for r in data.get("roles", {}).get("realm", [])]
    assert "demo_engineer" not in role_names


def test_prod_helm_values_no_demo_mode():
    values_path = ROOT / "infra" / "helm" / "aiops-platform" / "values.yaml"
    content = values_path.read_text()
    assert "DEMO_MODE" not in content
    assert "demo_mode" not in content.lower() or "demo_mode: false" in content.lower()


def test_infra_demo_has_helmignore():
    assert (ROOT / "infra" / "demo" / ".helmignore").exists()


def test_values_demo_enables_demo_mode():
    content = (ROOT / "infra" / "helm" / "aiops-platform" / "values-demo.yaml").read_text()
    assert "DEMO_MODE" in content
    assert "demo.purplehornbill.com" in content


def test_demo_compose_project_isolated():
    compose = (ROOT / "infra" / "demo" / "docker-compose.demo.yml").read_text()
    assert "aiops-demo" in compose
    assert "5532:5432" in compose
