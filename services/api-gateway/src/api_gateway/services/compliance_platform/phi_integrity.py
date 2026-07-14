"""HIPAA 164.312(c) — per-record PHI HMAC integrity controls."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import random
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome

from api_gateway.models.compliance_platform import PhiIntegrityRecord
from api_gateway.services.audit import AuditService

VAULT_TRANSIT_KEY = os.environ.get("PHI_INTEGRITY_KEY", "phi-integrity-key-dev")


def _compute_hmac(canonical_json: str) -> str:
    secret = os.environ.get("PHI_INTEGRITY_SECRET", "dev-phi-integrity-secret-change-in-prod")
    return hmac.new(secret.encode(), canonical_json.encode(), hashlib.sha256).hexdigest()


def canonicalize_row(data: dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


class PhiIntegrityService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)

    async def seal_record(
        self, *, table_name: str, record_id: str, data: dict[str, Any]
    ) -> dict[str, Any]:
        canonical = canonicalize_row(data)
        digest = _compute_hmac(canonical)
        existing = await self._session.execute(
            select(PhiIntegrityRecord).where(
                PhiIntegrityRecord.table_name == table_name,
                PhiIntegrityRecord.record_id == record_id,
            )
        )
        row = existing.scalar_one_or_none()
        if row:
            row.canonical_json = canonical
            row.hmac = digest
        else:
            row = PhiIntegrityRecord(
                table_name=table_name,
                record_id=record_id,
                canonical_json=canonical,
                hmac=digest,
            )
            self._session.add(row)
        await self._session.flush()
        return {
            "table_name": table_name,
            "record_id": record_id,
            "hmac": digest,
            "vault_key": VAULT_TRANSIT_KEY,
        }

    async def verify_record(self, *, table_name: str, record_id: str) -> dict[str, Any]:
        result = await self._session.execute(
            select(PhiIntegrityRecord).where(
                PhiIntegrityRecord.table_name == table_name,
                PhiIntegrityRecord.record_id == record_id,
            )
        )
        row = result.scalar_one_or_none()
        if not row:
            return {"valid": False, "reason": "not_found"}
        expected = _compute_hmac(row.canonical_json)
        valid = hmac.compare_digest(expected, row.hmac)
        row.verified_at = datetime.now(UTC)
        if not valid:
            await self._audit.emit(
                AuditEventCreate(
                    event_type=AuditEventType.HIPAA_INTEGRITY_MISMATCH,
                    actor_type=ActorType.SYSTEM,
                    actor_id="phi-integrity-job",
                    resource_type="phi_record",
                    resource_id=f"{table_name}:{record_id}",
                    outcome=AuditOutcome.FAILURE,
                    metadata={"expected_prefix": expected[:16], "stored_prefix": row.hmac[:16]},
                )
            )
        return {"valid": valid, "table_name": table_name, "record_id": record_id}

    async def run_verification_job(self, *, sample_size: int = 1000) -> dict[str, Any]:
        result = await self._session.execute(select(PhiIntegrityRecord))
        records = list(result.scalars().all())
        if not records:
            return {"checked": 0, "mismatches": 0}
        sample = records if len(records) <= sample_size else random.sample(records, sample_size)
        mismatches: list[str] = []
        for row in sample:
            expected = _compute_hmac(row.canonical_json)
            if not hmac.compare_digest(expected, row.hmac):
                mismatches.append(f"{row.table_name}:{row.record_id}")
                await self._audit.emit(
                    AuditEventCreate(
                        event_type=AuditEventType.HIPAA_INTEGRITY_MISMATCH,
                        actor_type=ActorType.SYSTEM,
                        actor_id="phi-integrity-job",
                        resource_type="phi_record",
                        resource_id=f"{row.table_name}:{row.record_id}",
                        outcome=AuditOutcome.FAILURE,
                    )
                )
        return {"checked": len(sample), "mismatches": len(mismatches), "mismatch_ids": mismatches}
