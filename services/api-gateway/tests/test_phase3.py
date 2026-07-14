"""Phase 3 tests — connectors, enterprise features."""

import pytest

from aiops_connectors.registry import (
    CONNECTOR_TYPES,
    PHASE1_CONNECTORS,
    PHASE2_CONNECTORS,
    PHASE3_CONNECTORS,
    create_connector,
    list_connector_types,
)
from aiops_fine_tuning import FineTuningPipeline, TrainingConfig
from aiops_shared.enterprise import FeatureGateService, ThemeService


def test_phase3_connectors_count():
    assert len(list_connector_types(phase=3)) == 11
    assert PHASE3_CONNECTORS == set(list_connector_types(phase=3))


def test_all_connectors_registered():
    assert len(CONNECTOR_TYPES) == len(PHASE1_CONNECTORS) + len(PHASE2_CONNECTORS) + len(PHASE3_CONNECTORS)


@pytest.mark.parametrize("connector_type", sorted(PHASE3_CONNECTORS))
def test_create_phase3_connector(connector_type: str):
    connector = create_connector(connector_type, f"test-{connector_type}")
    assert connector.connector_type == connector_type


def test_feature_gate_enterprise_modules():
    gates = FeatureGateService(subscription_tier="enterprise")
    gates.set_override("sso_saml", True)
    gates.set_override("custom_theming", True)
    assert gates.is_enabled("sso_saml")
    modules = gates.list_modules()
    assert any(m["id"] == "module_marketplace" for m in modules)


def test_theme_service_css_variables():
    theme = ThemeService()
    vars_map = theme.theme.to_css_variables()
    assert "--primary" in vars_map
    updated = theme.update({"primaryColor": "#FF0000"})
    assert updated.primary_color == "#FF0000"


def test_fine_tuning_pipeline():
    pipeline = FineTuningPipeline(customer_id="tenant-1")
    job = pipeline.submit(TrainingConfig(base_model="llama-3.1-8b", dataset_uri="file:///data/logs"))
    completed = pipeline.run(job.id)
    assert completed.status.value == "completed"
    assert completed.model_artifact_uri is not None


def test_enterprise_service_sso():
    from api_gateway.services.enterprise import EnterpriseService

    service = EnterpriseService()
    config = service.get_sso_config()
    assert config["protocols"] == ["saml2", "oidc"]


def test_enterprise_service_marketplace():
    from api_gateway.services.enterprise import EnterpriseService

    service = EnterpriseService()
    modules = service.list_marketplace()
    assert len(modules) >= 4


def test_enterprise_service_certification():
    from api_gateway.services.enterprise import EnterpriseService

    service = EnterpriseService()
    data = service.get_certification_readiness()
    assert "soc2_type2" in data
    assert "iso27001" in data
    assert "hipaa" in data


def test_enterprise_service_fine_tuning():
    from api_gateway.services.enterprise import EnterpriseService

    service = EnterpriseService()
    job = service.create_fine_tuning_job(
        base_model="llama-3.1-8b",
        dataset_uri="file:///data/train.jsonl",
    )
    assert job["isolation"] == "per-customer"
