"""Automated compliance evidence collection for audits."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class EvidenceType(str, Enum):
    ACCESS_LOGS = "access_logs"
    CHANGE_RECORDS = "change_records"
    ENCRYPTION_VERIFICATION = "encryption_verification"
    VULNERABILITY_SCANS = "vulnerability_scans"
    ACCESS_REVIEWS = "access_reviews"
    INCIDENT_RESPONSE = "incident_response"
    BACKUP_VERIFICATION = "backup_verification"
    RETENTION_EXECUTION = "retention_execution"
    NETWORK_POLICY = "network_policy"
    RUNTIME_SECURITY = "runtime_security"


class EvidenceStatus(str, Enum):
    COLLECTED = "collected"
    PENDING = "pending"
    FAILED = "failed"
    STALE = "stale"


@dataclass
class EvidenceItem:
    id: str
    evidence_type: EvidenceType
    framework_mappings: list[str]
    status: EvidenceStatus
    collected_at: datetime
    source: str
    summary: str
    artifact_uri: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


FRAMEWORK_MAPPINGS: dict[EvidenceType, list[str]] = {
    EvidenceType.ACCESS_LOGS: ["SOC2-CC6.1", "ISO27001-A.9.4", "HIPAA-164.312(a)(1)", "GDPR-Art30"],
    EvidenceType.CHANGE_RECORDS: ["SOC2-CC8.1", "SOX-404", "ISO27001-A.12.1"],
    EvidenceType.ENCRYPTION_VERIFICATION: ["SOC2-CC6.7", "HIPAA-164.312(e)(2)", "PCI-DSS-3.4"],
    EvidenceType.VULNERABILITY_SCANS: ["SOC2-CC7.1", "ISO27001-A.12.6"],
    EvidenceType.ACCESS_REVIEWS: ["SOC2-CC6.2", "SOX-404", "ISO27001-A.9.2"],
    EvidenceType.INCIDENT_RESPONSE: ["SOC2-CC7.3", "HIPAA-164.308(a)(6)", "ISO27001-A.16"],
    EvidenceType.BACKUP_VERIFICATION: ["SOC2-A1.2", "ISO27001-A.12.3"],
    EvidenceType.RETENTION_EXECUTION: ["GDPR-Art5", "SOC2-CC6.5"],
    EvidenceType.NETWORK_POLICY: ["SOC2-CC6.6", "PCI-DSS-1.2", "FedRAMP-SC-7"],
    EvidenceType.RUNTIME_SECURITY: ["SOC2-CC7.2", "ISO27001-A.12.4"],
}


class EvidenceCollector:
    """Collects and catalogs audit evidence from platform subsystems."""

    def __init__(self) -> None:
        self._items: list[EvidenceItem] = []

    def collect(
        self,
        evidence_type: EvidenceType,
        *,
        source: str,
        summary: str,
        artifact_uri: str | None = None,
        metadata: dict[str, Any] | None = None,
        status: EvidenceStatus = EvidenceStatus.COLLECTED,
    ) -> EvidenceItem:
        item = EvidenceItem(
            id=str(uuid.uuid4()),
            evidence_type=evidence_type,
            framework_mappings=FRAMEWORK_MAPPINGS.get(evidence_type, []),
            status=status,
            collected_at=datetime.now(UTC),
            source=source,
            summary=summary,
            artifact_uri=artifact_uri,
            metadata=metadata or {},
        )
        self._items.append(item)
        return item

    def list_evidence(
        self,
        *,
        evidence_type: EvidenceType | None = None,
        framework: str | None = None,
    ) -> list[EvidenceItem]:
        items = self._items
        if evidence_type:
            items = [i for i in items if i.evidence_type == evidence_type]
        if framework:
            items = [i for i in items if framework in i.framework_mappings]
        return sorted(items, key=lambda i: i.collected_at, reverse=True)

    def coverage_by_framework(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for item in self._items:
            if item.status != EvidenceStatus.COLLECTED:
                continue
            for fw in item.framework_mappings:
                counts[fw] = counts.get(fw, 0) + 1
        return counts
