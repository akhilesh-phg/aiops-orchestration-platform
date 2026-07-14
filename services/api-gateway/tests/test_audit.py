"""Tests for audit hash-chain integrity."""

import pytest
from datetime import UTC, datetime

from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from api_gateway.services.audit import GENESIS_HASH, _compute_hash


def test_genesis_hash_is_zeros():
    assert GENESIS_HASH == "0" * 64


def test_hash_chain_is_deterministic():
    ts = datetime(2026, 5, 19, 12, 0, 0, tzinfo=UTC)
    h1 = _compute_hash(
        previous_hash=GENESIS_HASH,
        sequence_number=1,
        timestamp=ts,
        actor_type="user",
        actor_id="user-1",
        action="api.get./health",
        resource_type="api_endpoint",
        resource_id="/health",
        outcome="success",
        metadata={},
    )
    h2 = _compute_hash(
        previous_hash=GENESIS_HASH,
        sequence_number=1,
        timestamp=ts,
        actor_type="user",
        actor_id="user-1",
        action="api.get./health",
        resource_type="api_endpoint",
        resource_id="/health",
        outcome="success",
        metadata={},
    )
    assert h1 == h2
    assert len(h1) == 64


def test_hash_changes_with_different_input():
    ts = datetime(2026, 5, 19, 12, 0, 0, tzinfo=UTC)
    base_kwargs = dict(
        previous_hash=GENESIS_HASH,
        sequence_number=1,
        timestamp=ts,
        actor_type="user",
        actor_id="user-1",
        action="api.get./health",
        resource_type="api_endpoint",
        resource_id="/health",
        outcome="success",
        metadata={},
    )
    h1 = _compute_hash(**base_kwargs)
    h2 = _compute_hash(**{**base_kwargs, "outcome": "failure"})
    assert h1 != h2


def test_audit_event_create_model():
    event = AuditEventCreate(
        actor_type=ActorType.SYSTEM,
        actor_id="system",
        action="startup",
        resource_type="service",
        resource_id="api-gateway",
        outcome=AuditOutcome.SUCCESS,
    )
    assert event.actor_type == ActorType.SYSTEM
    assert event.metadata == {}
