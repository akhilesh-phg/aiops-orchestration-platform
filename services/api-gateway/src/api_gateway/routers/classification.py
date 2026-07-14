"""Data classification and PII masking API."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.schemas.classification import (
    ClassificationResponse,
    ClassifyRequest,
    MaskPIIRequest,
    MaskPIIResponse,
)
from api_gateway.services.data_classifier import DataClassificationService
from api_gateway.services.dataset_lineage import DatasetLineageService

router = APIRouter(prefix="/api/v1/classification", tags=["classification"])


@router.post("/datasets/lineage")
async def register_dataset_lineage(
    body: dict,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Register or update RAG dataset lineage (EU AI Act Article 10)."""
    name = body.get("dataset_name")
    source = body.get("source")
    if not name or not source:
        raise HTTPException(status_code=400, detail="dataset_name and source required")
    svc = DatasetLineageService(db)
    row = await svc.register_dataset(
        dataset_name=name,
        source=source,
        license=body.get("license"),
        row_count=body.get("row_count"),
        quality_score=body.get("quality_score"),
        representativeness_notes=body.get("representativeness_notes"),
    )
    return {
        "id": str(row.id),
        "dataset_name": row.dataset_name,
        "qdrant_payload": svc.qdrant_payload_fields(row.id),
    }


@router.post("/classify", response_model=ClassificationResponse)
async def classify_content(body: ClassifyRequest) -> ClassificationResponse:
    service = DataClassificationService()
    return service.classify(body)


@router.post("/mask-pii", response_model=MaskPIIResponse)
async def mask_pii_content(body: MaskPIIRequest) -> MaskPIIResponse:
    service = DataClassificationService()
    return service.mask(body)
