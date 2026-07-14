"""HIPAA 164.514 de-identification — Safe Harbor and Expert Determination."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from aiops_shared.data.pii import PIIDetector

# HIPAA Safe Harbor — 18 identifier categories (45 CFR 164.514(b)(2))
SAFE_HARBOR_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("names", re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b")),
    ("geographic", re.compile(r"\b\d{5}(?:-\d{4})?\b")),
    ("dates", re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b")),
    ("phone", re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")),
    ("fax", re.compile(r"\bfax[:\s]+\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b", re.I)),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")),
    ("ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("mrn", re.compile(r"\b(?:MRN|medical record)[:\s#]*\d+\b", re.I)),
    ("account", re.compile(r"\b(?:account|member)[:\s#]*\d{6,}\b", re.I)),
    ("license", re.compile(r"\b[A-Z]{1,2}\d{6,8}\b")),
    ("vehicle", re.compile(r"\b[A-Z0-9]{2,3}[-\s]?\d{2,4}[-\s]?[A-Z0-9]{2,4}\b")),
    ("device", re.compile(r"\b(?:device|serial)[:\s#]*[A-Z0-9-]{8,}\b", re.I)),
    ("url", re.compile(r"https?://\S+")),
    ("ip", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("biometric", re.compile(r"\b(?:fingerprint|retina|voiceprint)\b", re.I)),
    ("photo", re.compile(r"\b(?:photo|image|face)\b", re.I)),
    ("unique_id", re.compile(r"\bUUID[:\s]*[a-f0-9-]{36}\b", re.I)),
    ("age_over_89", re.compile(r"\b(?:age|aged)\s*(?:9[0-9]|[1-9]\d{2,})\b", re.I)),
]


class DeidentifyMethod(StrEnum):
    SAFE_HARBOR = "safe_harbor"
    EXPERT = "expert"


@dataclass
class DeidentifyResult:
    text: str
    method: str
    rules_applied: list[str]
    expert_attestation_required: bool = False


class DeidentifyService:
    def __init__(self) -> None:
        self._pii = PIIDetector()

    def deidentify(self, text: str, *, method: str = "safe_harbor") -> dict[str, Any]:
        if method == DeidentifyMethod.EXPERT.value:
            return self._expert_determination(text)
        return self._safe_harbor(text)

    def _safe_harbor(self, text: str) -> dict[str, Any]:
        rules_applied: list[str] = []
        redacted = text
        for name, pattern in SAFE_HARBOR_PATTERNS:
            if pattern.search(redacted):
                redacted = pattern.sub(f"[REDACTED:{name.upper()}]", redacted)
                rules_applied.append(name)
        for entity in self._pii.detect(text):
            rules_applied.append(entity.entity_type.value)
        return {
            "text": redacted,
            "method": DeidentifyMethod.SAFE_HARBOR.value,
            "rules_applied": list(dict.fromkeys(rules_applied)),
            "expert_attestation_required": False,
        }

    def _expert_determination(self, text: str) -> dict[str, Any]:
        base = self._safe_harbor(text)
        base["method"] = DeidentifyMethod.EXPERT.value
        base["expert_attestation_required"] = True
        base["expert_template"] = "docs/compliance/hipaa/de-identification/expert-determination.md"
        return base
