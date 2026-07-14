"""Data classification engine — auto-tag content by sensitivity level."""

from __future__ import annotations

import re
from dataclasses import dataclass

from enum import Enum

from aiops_shared.auth.abac import DataClassification
from aiops_shared.data.pii import PIIDetector


class ExportControlTag(str, Enum):
    """EAR / ITAR / CUI export-control classification."""

    NONE = "none"
    EAR = "ear"
    ITAR = "itar"
    CUI = "cui"


class SpecialCategoryType(str, Enum):
    """GDPR Art. 9 special category data sub-types."""

    HEALTH = "health"
    BIOMETRIC = "biometric"
    GENETIC = "genetic"
    RACIAL = "racial"
    POLITICAL = "political"
    RELIGIOUS = "religious"
    TRADE_UNION = "trade_union"
    SEXUAL_ORIENTATION = "sexual_orientation"

# Patterns for structured sensitive data
CREDIT_CARD = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
API_KEY = re.compile(
    r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*\S+",
)
PHI_KEYWORDS = re.compile(
    r"(?i)\b(patient|diagnosis|mrn|medical record|hipaa|phi)\b",
)
SPECIAL_CATEGORY_KEYWORDS = re.compile(
    r"(?i)\b(biometric|genetic|political opinion|religious belief|trade union|"
    r"sexual orientation|racial origin|health data)\b",
)
FINANCIAL_KEYWORDS = re.compile(
    r"(?i)\b(account number|routing|iban|swift|pci|cardholder)\b",
)
ITAR_KEYWORDS = re.compile(
    r"(?i)\b(itar|defense article|usml|munitions|export controlled)\b",
)
CUI_KEYWORDS = re.compile(
    r"(?i)\b(cui|controlled unclassified|nara cui|sp[\s-]?800[\s-]?171)\b",
)
EAR_KEYWORDS = re.compile(
    r"(?i)\b(ear99|eccn|export administration regulations)\b",
)


@dataclass
class ClassificationResult:
    classification: DataClassification
    confidence: float
    tags: list[str]
    pii_detected: bool
    special_category: SpecialCategoryType | None = None
    export_control: ExportControlTag = ExportControlTag.NONE
    llm_routing: str = "any"  # any | local_only


class DataClassifier:
    """Classifies text and structured data using regex heuristics and PII detection."""

    def __init__(self) -> None:
        self._pii = PIIDetector()

    def classify(self, content: str) -> ClassificationResult:
        tags: list[str] = []
        pii_entities = self._pii.detect(content)
        pii_detected = len(pii_entities) > 0

        export_control = ExportControlTag.NONE
        llm_routing = "any"
        if ITAR_KEYWORDS.search(content):
            tags.append("itar")
            export_control = ExportControlTag.ITAR
            llm_routing = "local_only"
            return ClassificationResult(
                classification=DataClassification.RESTRICTED,
                confidence=0.98,
                tags=tags,
                pii_detected=pii_detected,
                export_control=export_control,
                llm_routing=llm_routing,
            )
        if CUI_KEYWORDS.search(content):
            tags.append("cui")
            export_control = ExportControlTag.CUI
            llm_routing = "local_only"
        elif EAR_KEYWORDS.search(content):
            tags.append("ear")
            export_control = ExportControlTag.EAR

        if pii_detected:
            tags.append("pii")
        if SPECIAL_CATEGORY_KEYWORDS.search(content):
            tags.append("special_category")
            return ClassificationResult(
                classification=DataClassification.RESTRICTED,
                confidence=0.95,
                tags=tags + ["special_category"],
                pii_detected=pii_detected,
                special_category=SpecialCategoryType.HEALTH,
            )
        if PHI_KEYWORDS.search(content):
            tags.append("phi")
            return ClassificationResult(
                classification=DataClassification.RESTRICTED,
                confidence=0.92,
                tags=tags + ["phi"],
                pii_detected=pii_detected,
                special_category=SpecialCategoryType.HEALTH,
            )
        if CREDIT_CARD.search(content) or FINANCIAL_KEYWORDS.search(content):
            tags.append("financial")
            return ClassificationResult(
                classification=DataClassification.RESTRICTED,
                confidence=0.88,
                tags=tags,
                pii_detected=pii_detected,
            )
        if API_KEY.search(content):
            tags.append("credentials")
            return ClassificationResult(
                classification=DataClassification.CONFIDENTIAL,
                confidence=0.90,
                tags=tags,
                pii_detected=pii_detected,
            )
        if pii_detected:
            return ClassificationResult(
                classification=DataClassification.CONFIDENTIAL,
                confidence=0.85,
                tags=tags,
                pii_detected=True,
            )
        if len(content) > 500 and "internal" in content.lower():
            return ClassificationResult(
                classification=DataClassification.INTERNAL,
                confidence=0.70,
                tags=["internal_heuristic"],
                pii_detected=False,
            )
        return ClassificationResult(
            classification=DataClassification.PUBLIC,
            confidence=0.60,
            tags=tags or ["default"],
            pii_detected=False,
        )

    def classification_penalty(self, classification: DataClassification) -> float:
        return {
            DataClassification.PUBLIC: 0.0,
            DataClassification.INTERNAL: 0.0,
            DataClassification.CONFIDENTIAL: 0.05,
            DataClassification.RESTRICTED: 0.15,
        }[classification]
