"""Emerging regulation endpoints — AML, DORA, NIS2, US state privacy."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.services.compliance_platform.aml_rules import AmlRulesEngine
from api_gateway.services.compliance_platform.dora import DoraReadinessService
from api_gateway.services.compliance_platform.nis2 import Nis2ReadinessService
from api_gateway.services.compliance_platform.sanctions import SanctionsScreeningService
from api_gateway.services.compliance_platform.state_privacy import StatePrivacyService

router = APIRouter(prefix="/api/v1", tags=["compliance-emerging"])


class KeycloakUserEvent(BaseModel):
    userId: str | None = None
    id: str | None = None
    username: str = ""
    firstName: str | None = None
    lastName: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class ScreeningRequest(BaseModel):
    subject_id: str
    subject_name: str
    screening_types: list[str] = Field(default_factory=lambda: ["sanctions", "pep"])


class ScreeningReview(BaseModel):
    reviewed_by: str
    decision: str = Field(pattern="^(clear|blocked)$")


class TransactionCreate(BaseModel):
    customer_id: str
    amount: float
    currency: str = "USD"
    direction: str = "outbound"
    country: str | None = None
    agent_id: str | None = None
    tenant_id: str = "default"
    metadata: dict = Field(default_factory=dict)


class CddOpenRequest(BaseModel):
    customer_id: str
    tenant_id: str = "default"


class EddEscalateRequest(BaseModel):
    reason: str


class AgentActionCreate(BaseModel):
    customer_id: str
    amount: float
    currency: str = "USD"
    direction: str = "outbound"
    country: str | None = None
    agent_id: str = "finance-agent"
    action_type: str | None = None
    action_id: str | None = None
    tenant_id: str = "default"
    metadata: dict = Field(default_factory=dict)


class SarSubmitRequest(BaseModel):
    submitted_by: str


class AlertResolveRequest(BaseModel):
    resolved_by: str
    resolution: str = Field(pattern="^(closed|false_positive|filed)$")


class Nis2IncidentCreate(BaseModel):
    title: str
    description: str
    severity: str = "significant"
    supply_chain_impact: bool = False
    tenant_id: str = "default"
    incident_id: str | None = None


class Nis2StageComplete(BaseModel):
    stage: str = Field(pattern="^(early_warning|notification|final_report)$")
    submitted_by: str


class PrivacyPreferenceUpdate(BaseModel):
    jurisdiction: str | None = None
    sale_opt_out: bool | None = None
    sharing_opt_out: bool | None = None
    targeted_ad_opt_out: bool | None = None
    sale_of_data: bool | None = None
    sensitive_categories: dict | list | None = None


# --- AML sanctions screening ---


@router.post("/aml/keycloak/user-created", status_code=201)
async def keycloak_user_created(
    body: KeycloakUserEvent, db: AsyncSession = Depends(get_db)
) -> dict:
    svc = SanctionsScreeningService(db)
    try:
        return await svc.handle_keycloak_user_created(body.model_dump(exclude_none=True))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/aml/screening", status_code=201)
async def screen_subject(body: ScreeningRequest, db: AsyncSession = Depends(get_db)) -> dict:
    svc = SanctionsScreeningService(db)
    return await svc.screen_subject(
        subject_id=body.subject_id,
        subject_name=body.subject_name,
        screening_types=body.screening_types,
    )


@router.post("/aml/screening/recurring")
async def recurring_screening(
    subject_ids: list[str] | None = None, db: AsyncSession = Depends(get_db)
) -> dict:
    svc = SanctionsScreeningService(db)
    return await svc.run_recurring_screening(subject_ids=subject_ids)


@router.post("/aml/screening/{screening_id}/review")
async def review_screening(
    screening_id: UUID, body: ScreeningReview, db: AsyncSession = Depends(get_db)
) -> dict:
    svc = SanctionsScreeningService(db)
    try:
        return await svc.review_match(
            str(screening_id), reviewed_by=body.reviewed_by, decision=body.decision
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# --- AML transaction monitoring ---


@router.post("/aml/transactions", status_code=201)
async def ingest_transaction(body: TransactionCreate, db: AsyncSession = Depends(get_db)) -> dict:
    engine = AmlRulesEngine(db)
    return await engine.ingest_transaction(body.model_dump())


@router.post("/aml/agent-actions", status_code=201)
async def ingest_agent_action(body: AgentActionCreate, db: AsyncSession = Depends(get_db)) -> dict:
    """Finance-customer agent action hook — routes to transaction monitoring rules."""
    engine = AmlRulesEngine(db)
    return await engine.ingest_agent_action(body.model_dump())


@router.get("/aml/alerts")
async def list_aml_alerts(
    status: str | None = None, db: AsyncSession = Depends(get_db)
) -> dict:
    engine = AmlRulesEngine(db)
    return {"alerts": await engine.list_alerts(status=status)}


@router.get("/aml/summary")
async def aml_summary(
    tenant_id: str = "default", db: AsyncSession = Depends(get_db)
) -> dict:
    engine = AmlRulesEngine(db)
    return await engine.transaction_summary(tenant_id=tenant_id)


@router.post("/aml/cdd", status_code=201)
async def open_cdd(body: CddOpenRequest, db: AsyncSession = Depends(get_db)) -> dict:
    engine = AmlRulesEngine(db)
    return await engine.open_cdd_case(customer_id=body.customer_id, tenant_id=body.tenant_id)


@router.post("/aml/cdd/{case_id}/edd")
async def escalate_edd(
    case_id: UUID, body: EddEscalateRequest, db: AsyncSession = Depends(get_db)
) -> dict:
    engine = AmlRulesEngine(db)
    try:
        return await engine.escalate_to_edd(case_id=str(case_id), reason=body.reason)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/aml/filings")
async def list_sar_filings(
    status: str | None = None,
    filing_type: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> dict:
    engine = AmlRulesEngine(db)
    return {"filings": await engine.list_filings(status=status, filing_type=filing_type)}


@router.get("/aml/filings/{filing_id}")
async def get_sar_filing(filing_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    engine = AmlRulesEngine(db)
    try:
        return await engine.get_filing(str(filing_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/aml/filings/{filing_id}/submit")
async def submit_sar_filing(
    filing_id: UUID, body: SarSubmitRequest, db: AsyncSession = Depends(get_db)
) -> dict:
    engine = AmlRulesEngine(db)
    try:
        return await engine.submit_filing(str(filing_id), submitted_by=body.submitted_by)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/aml/alerts/{alert_id}/resolve")
async def resolve_aml_alert(
    alert_id: UUID, body: AlertResolveRequest, db: AsyncSession = Depends(get_db)
) -> dict:
    engine = AmlRulesEngine(db)
    try:
        return await engine.resolve_alert(
            str(alert_id), resolved_by=body.resolved_by, resolution=body.resolution
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# --- DORA ---


@router.get("/dora/readiness")
async def dora_readiness(db: AsyncSession = Depends(get_db)) -> dict:
    svc = DoraReadinessService(db)
    return await svc.get_readiness()


@router.get("/dora/ict-suppliers/export")
async def export_ict_suppliers(db: AsyncSession = Depends(get_db)) -> dict:
    svc = DoraReadinessService(db)
    return await svc.export_ict_supplier_register()


@router.post("/dora/tlpt/schedule")
async def schedule_tlpt(
    tenant_id: str = "default", db: AsyncSession = Depends(get_db)
) -> dict:
    svc = DoraReadinessService(db)
    return await svc.schedule_tlpt(tenant_id=tenant_id)


# --- NIS2 ---


@router.get("/nis2/readiness")
async def nis2_readiness(db: AsyncSession = Depends(get_db)) -> dict:
    svc = Nis2ReadinessService(db)
    return await svc.get_readiness()


@router.post("/nis2/incidents", status_code=201)
async def open_nis2_incident(body: Nis2IncidentCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = Nis2ReadinessService(db)
    return await svc.open_significant_incident(body.model_dump())


@router.get("/nis2/incidents/{case_id}")
async def nis2_incident_status(case_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = Nis2ReadinessService(db)
    try:
        return await svc.get_incident_status(str(case_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/nis2/incidents/{case_id}/stages/complete")
async def complete_nis2_stage(
    case_id: UUID, body: Nis2StageComplete, db: AsyncSession = Depends(get_db)
) -> dict:
    svc = Nis2ReadinessService(db)
    try:
        return await svc.complete_stage(
            str(case_id), stage=body.stage, submitted_by=body.submitted_by
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/nis2/supply-chain/checklist")
async def nis2_supply_chain_checklist() -> dict:
    return Nis2ReadinessService.supply_chain_checklist_static()


# --- US state privacy ---


@router.get("/privacy/preferences/{subject_id}")
async def get_privacy_preferences(
    subject_id: str,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = StatePrivacyService(db)
    return await svc.get_preferences(subject_id=subject_id, tenant_id=tenant_id)


@router.put("/privacy/preferences/{subject_id}")
async def update_privacy_preferences(
    subject_id: str,
    body: PrivacyPreferenceUpdate,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = StatePrivacyService(db)
    return await svc.update_preferences(
        subject_id=subject_id,
        updates=body.model_dump(exclude_none=True),
        tenant_id=tenant_id,
    )


@router.post("/privacy/gpc")
async def apply_gpc(
    request: Request,
    subject_id: str = Query(...),
    tenant_id: str = "default",
    sec_gpc: str | None = Header(default=None, alias="Sec-GPC"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = StatePrivacyService(db)
    header = sec_gpc or request.headers.get("Sec-GPC")
    gpc_enabled = svc.parse_gpc_header(header)
    return await svc.apply_gpc_signal(
        subject_id=subject_id, gpc_enabled=gpc_enabled, tenant_id=tenant_id
    )


@router.get("/privacy/state-laws/coverage")
async def state_privacy_coverage() -> dict:
    return StatePrivacyService.coverage_matrix_static()
