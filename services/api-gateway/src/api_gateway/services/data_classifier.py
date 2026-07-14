"""Data classification and PII masking API service."""

from __future__ import annotations

from aiops_shared.data import DataClassifier, PIIDetector, mask_pii

from api_gateway.schemas.classification import (
    ClassificationResponse,
    ClassifyRequest,
    MaskPIIRequest,
    MaskPIIResponse,
    PIIEntityResponse,
)


class DataClassificationService:
    def __init__(self) -> None:
        self._classifier = DataClassifier()
        self._pii = PIIDetector()

    def classify(self, request: ClassifyRequest) -> ClassificationResponse:
        result = self._classifier.classify(request.content)
        entities = self._pii.detect(request.content)
        return ClassificationResponse(
            classification=result.classification.value,
            confidence=result.confidence,
            tags=result.tags,
            pii_detected=result.pii_detected,
            pii_entities=[
                PIIEntityResponse(
                    entity_type=e.entity_type.value,
                    start=e.start,
                    end=e.end,
                    score=e.score,
                )
                for e in entities
            ],
            penalty=self._classifier.classification_penalty(result.classification),
        )

    def mask(self, request: MaskPIIRequest) -> MaskPIIResponse:
        entities = self._pii.detect(request.content)
        masked = mask_pii(request.content, entities)
        return MaskPIIResponse(
            masked_content=masked,
            entities_found=len(entities),
            entities=[
                PIIEntityResponse(
                    entity_type=e.entity_type.value,
                    start=e.start,
                    end=e.end,
                    score=e.score,
                )
                for e in entities
            ],
        )
