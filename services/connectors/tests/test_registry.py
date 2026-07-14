"""Connector registry tests."""

import pytest

from aiops_connectors.registry import (
    CONNECTOR_TYPES,
    PHASE1_CONNECTORS,
    PHASE2_CONNECTORS,
    PHASE3_CONNECTORS,
    create_connector,
    list_connector_types,
)


def test_phase1_connector_types():
    types = list_connector_types(phase=1)
    assert types == sorted(PHASE1_CONNECTORS)
    assert len(types) == 5


def test_phase2_connector_types():
    types = list_connector_types(phase=2)
    assert types == sorted(PHASE2_CONNECTORS)
    assert len(types) == 14


def test_phase3_connector_types():
    types = list_connector_types(phase=3)
    assert types == sorted(PHASE3_CONNECTORS)
    assert len(types) == 11


def test_all_connectors_registered():
    assert len(CONNECTOR_TYPES) == len(PHASE1_CONNECTORS) + len(PHASE2_CONNECTORS) + len(PHASE3_CONNECTORS)


@pytest.mark.parametrize("connector_type", sorted(PHASE3_CONNECTORS))
def test_create_phase3_connector(connector_type: str):
    connector = create_connector(connector_type, f"test-{connector_type}")
    assert connector.connector_type == connector_type


@pytest.mark.parametrize("connector_type", sorted(PHASE2_CONNECTORS))
def test_create_phase2_connector(connector_type: str):
    connector = create_connector(connector_type, f"test-{connector_type}")
    assert connector.connector_type == connector_type
    assert connector.connector_id == f"test-{connector_type}"


def test_create_github_connector():
    connector = create_connector("github", "test-id")
    assert connector.connector_type == "github"


def test_unknown_connector_raises():
    with pytest.raises(ValueError, match="Unknown connector"):
        create_connector("unknown", "id")
