"""Reporting API — agent activity summaries."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.schemas.reports import (
    ActivityReportResponse,
    ComplianceReportResponse,
    ConfidenceReportResponse,
)
from api_gateway.services.reports import ReportService

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@router.get("/agent-activity", response_model=ActivityReportResponse)
async def get_agent_activity_report(
    period_days: int = Query(default=7, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
) -> ActivityReportResponse:
    service = ReportService(db)
    return await service.agent_activity_summary(period_days=period_days)


@router.get("/confidence", response_model=ConfidenceReportResponse)
async def get_confidence_report(
    period_days: int = Query(default=7, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
) -> ConfidenceReportResponse:
    service = ReportService(db)
    return await service.confidence_report(period_days=period_days)


@router.get("/compliance", response_model=ComplianceReportResponse)
async def get_compliance_report(
    period_days: int = Query(default=7, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
) -> ComplianceReportResponse:
    service = ReportService(db)
    return await service.compliance_report(period_days=period_days)
