"""PII detection and masking — Presidio-compatible interface with regex fallback."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
PHONE_PATTERN = re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
IP_PATTERN = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
NAME_PATTERN = re.compile(r"(?i)\b(?:my name is|contact)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)")


class PIIEntityType(StrEnum):
    EMAIL = "EMAIL_ADDRESS"
    SSN = "US_SSN"
    PHONE = "PHONE_NUMBER"
    IP = "IP_ADDRESS"
    PERSON = "PERSON"


@dataclass
class PIIEntity:
    entity_type: PIIEntityType
    start: int
    end: int
    score: float


class PIIDetector:
    """Detects PII in text. Uses Presidio when available, otherwise regex heuristics."""

    def __init__(self) -> None:
        self._analyzer = None
        try:
            from presidio_analyzer import AnalyzerEngine  # noqa: PLC0415

            self._analyzer = AnalyzerEngine()
        except ImportError:
            pass

    def detect(self, text: str) -> list[PIIEntity]:
        if self._analyzer:
            return self._detect_presidio(text)
        return self._detect_regex(text)

    def _detect_presidio(self, text: str) -> list[PIIEntity]:
        results = self._analyzer.analyze(text=text, language="en")
        return [
            PIIEntity(
                entity_type=PIIEntityType(r.entity_type)
                if r.entity_type in PIIEntityType.__members__.values()
                else PIIEntityType.PERSON,
                start=r.start,
                end=r.end,
                score=r.score,
            )
            for r in results
        ]

    def _detect_regex(self, text: str) -> list[PIIEntity]:
        entities: list[PIIEntity] = []
        for pattern, entity_type, score in [
            (EMAIL_PATTERN, PIIEntityType.EMAIL, 0.85),
            (SSN_PATTERN, PIIEntityType.SSN, 0.95),
            (PHONE_PATTERN, PIIEntityType.PHONE, 0.80),
            (IP_PATTERN, PIIEntityType.IP, 0.75),
        ]:
            for match in pattern.finditer(text):
                entities.append(
                    PIIEntity(
                        entity_type=entity_type,
                        start=match.start(),
                        end=match.end(),
                        score=score,
                    )
                )
        return entities


def mask_pii(text: str, entities: list[PIIEntity] | None = None) -> str:
    """Replace detected PII spans with typed placeholders."""
    detector = PIIDetector()
    found = entities if entities is not None else detector.detect(text)
    if not found:
        return text

    masked = text
    for entity in sorted(found, key=lambda e: e.start, reverse=True):
        placeholder = f"<{entity.entity_type}>"
        masked = masked[: entity.start] + placeholder + masked[entity.end :]
    return masked
