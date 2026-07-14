"""Compliance platform API — controls, vendors, GDPR, EU AI Act Phase 3."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.services.compliance_platform import CompliancePlatformService

router = APIRouter(prefix="/api/v1", tags=["compliance-platform"])


# --- Schemas ---


class VendorCreate(BaseModel):
    name: str
    category: str
    risk_tier: str
    is_subprocessor: bool = False
    data_categories: list[str] = Field(default_factory=list)
    region: str | None = None
    contract_type: str | None = None


class ChangeCreate(BaseModel):
    title: str
    description: str
    risk_level: str
    environment: str
    requested_by: str
    scheduled_window: str | None = None


class LegalHoldCreate(BaseModel):
    matter_id: str
    custodians: list[str]
    data_classes: list[str]
    description: str


class RiskCreate(BaseModel):
    scope: str
    title: str
    description: str
    likelihood: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)
    owner: str
    treatment: str = "mitigate"
    framework_tags: list[str] = Field(default_factory=list)


class IncidentCreate(BaseModel):
    title: str
    description: str
    severity: str = "serious"
    sla_tier: str = "15_day"


class DecisionLogCreate(BaseModel):
    subject_id: str
    agent_id: str
    decision_id: str
    decision_summary: str
    factors: dict = Field(default_factory=dict)
    confidence_score: float | None = None


class WhistleblowerSubmit(BaseModel):
    category: str
    summary: str


class TransferCreate(BaseModel):
    vendor_id: str
    source_region: str
    destination_region: str
    legal_basis: str
    tia_document_url: str | None = None


class DpiaEvaluate(BaseModel):
    agent_id: str
    automated_decisions: bool = False
    special_category: bool = False
    cross_border: bool = False
    innovative_technology: bool = True


class TrainingComplete(BaseModel):
    user_id: str
    module_code: str
    score: float | None = None


# --- Controls ---


@router.get("/compliance/controls")
async def list_controls(
    framework: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = CompliancePlatformService(db)
    return {"items": await svc.list_controls(framework=framework)}


@router.get("/compliance/controls/{key}")
async def get_control(key: str, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    item = await svc.get_control(key)
    if not item:
        raise HTTPException(status_code=404, detail="Control not found")
    return item


@router.post("/compliance/controls/{key}/test")
async def run_control_test(key: str, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.run_control_test(key)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/compliance/controls/{key}/results")
async def control_test_results(
    key: str, limit: int = 20, db: AsyncSession = Depends(get_db)
) -> dict:
    svc = CompliancePlatformService(db)
    return {"results": await svc.get_control_test_results(key, limit=limit)}


@router.get("/compliance/posture")
async def compliance_posture(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return {"frameworks": await svc.get_posture()}


# --- Vendors ---


@router.get("/vendors")
async def list_vendors(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return {"items": await svc.list_vendors()}


@router.get("/vendors/public/subprocessors")
async def public_subprocessors(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return {"subprocessors": await svc.list_vendors(subprocessor_only=True)}


@router.post("/vendors", status_code=201)
async def create_vendor(body: VendorCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_vendor(body.model_dump())


# --- Change management ---


@router.post("/changes", status_code=201)
async def create_change(body: ChangeCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_change(body.model_dump())


@router.post("/changes/{ticket_id}/approve")
async def approve_change(
    ticket_id: UUID,
    approver_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.approve_change(ticket_id, approver_id=approver_id)


# --- Retention & legal hold ---


@router.get("/retention/policies")
async def list_retention(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return {"policies": await svc.list_retention_policies()}


@router.post("/retention/purge/dry-run")
async def retention_dry_run(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.purge_dry_run()


@router.post("/legal-holds", status_code=201)
async def create_legal_hold(body: LegalHoldCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_legal_hold(body.model_dump())


@router.post("/legal-holds/{hold_id}/release")
async def release_legal_hold(hold_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.release_legal_hold(hold_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/legal-holds/{hold_id}/export")
async def export_legal_hold(hold_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.export_legal_hold(hold_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# --- Risk register ---


@router.get("/risks/heatmap")
async def risk_heatmap(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.get_risk_heatmap()


@router.post("/risks", status_code=201)
async def create_risk(body: RiskCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_risk(body.model_dump())


# --- Training ---


@router.get("/training/modules")
async def list_training_modules(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return {"modules": await svc.list_training_modules()}


@router.post("/training/completions", status_code=201)
async def record_training(body: TrainingComplete, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.record_training_completion(
            user_id=body.user_id, module_code=body.module_code, score=body.score
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/training/users/{user_id}/status")
async def training_status(user_id: str, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.get_training_status(user_id)


# --- Whistleblower (public) ---


@router.post("/public/whistleblower", status_code=201)
async def submit_whistleblower(body: WhistleblowerSubmit, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.submit_whistleblower_report(category=body.category, summary=body.summary)


@router.get("/public/whistleblower/lookup/{ticket_code}")
async def lookup_whistleblower(ticket_code: str, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.lookup_whistleblower(ticket_code)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# --- Post-market & incidents ---


@router.post("/eu-ai-act/post-market/drift", status_code=201)
async def record_drift(
    agent_id: str,
    model: str,
    metric_type: str,
    baseline: float,
    current: float,
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.record_drift_metric(
        agent_id=agent_id,
        model=model,
        metric_type=metric_type,
        baseline=baseline,
        current=current,
    )


@router.post("/eu-ai-act/incidents", status_code=201)
async def report_incident(body: IncidentCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.report_serious_incident(body.model_dump())


@router.post("/eu-ai-act/incidents/{incident_id}/notify")
async def notify_incident(
    incident_id: UUID,
    target: str = Query(..., pattern="^(ai_office|authority)$"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.notify_incident_authority(incident_id, target=target)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/eu-ai-act/conformity")
async def conformity_metadata(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return svc.get_conformity_metadata()


# --- GDPR Art. 22 ---


@router.get("/decisions/{decision_id}")
async def get_decision(decision_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.get_decision(decision_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/decisions", status_code=201)
async def log_decision(body: DecisionLogCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.log_automated_decision(body.model_dump())


@router.post("/decisions/{decision_id}/contest")
async def contest_decision(decision_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.contest_decision(decision_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/subjects/{subject_id}/opt-out")
async def opt_out_subject(subject_id: str, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.set_opt_out(subject_id=subject_id)


@router.delete("/subjects/{subject_id}/opt-out")
async def revoke_opt_out(subject_id: str, db: AsyncSession = Depends(get_db)) -> dict:
    return {"subject_id": subject_id, "opted_out": False}


# --- GDPR DSR extended ---


@router.post("/dsr/rectification", status_code=201)
async def dsr_rectification(email: str = Query(...), db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_dsr_case(email=email, case_type="gdpr_rectification")


@router.post("/dsr/restriction", status_code=201)
async def dsr_restriction(email: str = Query(...), db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_dsr_case(email=email, case_type="gdpr_restriction")


@router.post("/dsr/objection", status_code=201)
async def dsr_objection(email: str = Query(...), db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_dsr_case(email=email, case_type="gdpr_objection")


# --- Transfers ---


@router.post("/transfers", status_code=201)
async def create_transfer(body: TransferCreate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.create_transfer(body.model_dump())


# --- Consent ---


@router.get("/consent/me")
async def get_my_consent(
    subject_id: str = Query(...), db: AsyncSession = Depends(get_db)
) -> dict:
    svc = CompliancePlatformService(db)
    return {"consents": await svc.get_consent(subject_id)}


@router.delete("/consent/{purpose}")
async def withdraw_consent(
    purpose: str,
    subject_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.withdraw_consent(subject_id=subject_id, purpose=purpose)


# --- DPO ---


@router.post("/dpo/cases/{case_id}/signoff")
async def dpo_signoff(
    case_id: UUID,
    dpo_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = CompliancePlatformService(db)
    try:
        return await svc.dpo_signoff(case_id, dpo_id=dpo_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# --- DPIA ---


@router.post("/dpia/evaluate")
async def evaluate_dpia(body: DpiaEvaluate, db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.evaluate_dpia_triggers(agent_config=body.model_dump())


# --- Subprocessors ---


@router.post("/public/subprocessors/subscribe", status_code=201)
async def subscribe_subprocessors(email: str = Query(...), db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.subscribe_subprocessor_updates(email)


# --- DR ---


@router.post("/dr/tests/run")
async def run_dr_test(db: AsyncSession = Depends(get_db)) -> dict:
    svc = CompliancePlatformService(db)
    return await svc.run_dr_test()
