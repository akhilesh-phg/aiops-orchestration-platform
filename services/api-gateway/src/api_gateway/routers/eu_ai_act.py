"""EU AI Act compliance API — risk classification, kill switch, FRIA, literacy, reports."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.schemas.eu_ai_act import (
    ClassificationCheckRequest,
    ClassificationCheckResponse,
    ClassificationCreate,
    ClassificationResponse,
    EUAIActDashboardResponse,
    FRIACreate,
    FRIAResponse,
    KillSwitchActivate,
    KillSwitchResponse,
    KillSwitchStatusResponse,
    LiteracyCompletionRequest,
    LiteracyStatusResponse,
    TransparencyCheckResponse,
)
from api_gateway.services.annex_iv import AnnexIVReportService
from api_gateway.services.dataset_lineage import DatasetLineageService
from api_gateway.services.eu_ai_act import EUAIActComplianceService
from api_gateway.services.gpai_passport import GPAIPassportService
from api_gateway.services.kill_switch import KillSwitchService
from api_gateway.services.risk_classifier_service import RiskClassifierService
from api_gateway.services.system_cards import SystemCardGenerator
from api_gateway.services.transparency import TransparencyService

router = APIRouter(prefix="/api/v1/eu-ai-act", tags=["eu-ai-act"])


def _user_id(request: Request) -> str:
    user = getattr(request.state, "user", {})
    return user.get("sub", "anonymous")


# --- Risk classification ---


@router.post("/classifications", response_model=ClassificationResponse, status_code=201)
async def create_classification(
    body: ClassificationCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> ClassificationResponse:
    svc = RiskClassifierService(db)
    row = await svc.create_classification(
        tenant_id=body.tenant_id,
        agent_id=body.agent_id,
        environment=body.environment,
        risk_level=body.risk_level,
        justification=body.justification,
        classified_by=_user_id(request),
        annex_iii_category=body.annex_iii_category,
        valid_until=body.valid_until,
    )
    eu = EUAIActComplianceService(db)
    if body.risk_level == "high":
        await eu.open_fria_for_high_risk(
            tenant_id=body.tenant_id,
            agent_id=body.agent_id,
            environment=body.environment,
            justification=body.justification,
            annex_iii_category=body.annex_iii_category,
        )
    return ClassificationResponse.model_validate(row)


@router.get(
    "/classifications/{tenant_id}/{agent_id}/{environment}",
    response_model=ClassificationResponse,
)
async def get_classification(
    tenant_id: str,
    agent_id: str,
    environment: str,
    db: AsyncSession = Depends(get_db),
) -> ClassificationResponse:
    svc = RiskClassifierService(db)
    row = await svc.get_classification(tenant_id, agent_id, environment)
    if not row:
        raise HTTPException(status_code=404, detail="Classification not found")
    return ClassificationResponse.model_validate(row)


@router.post("/classifications/check", response_model=ClassificationCheckResponse)
async def check_classification(
    body: ClassificationCheckRequest,
    db: AsyncSession = Depends(get_db),
) -> ClassificationCheckResponse:
    svc = RiskClassifierService(db)
    result = await svc.check(
        tenant_id=body.tenant_id,
        agent_id=body.agent_id,
        environment=body.environment,
        agent_type=body.agent_type,
        intent_tags=body.intent_tags,
        action=body.action,
    )
    return ClassificationCheckResponse(
        allowed=result.allowed,
        risk_level=result.risk_level.value,
        annex_iii_category=result.annex_iii_category,
        justification=result.justification,
        force_supervised=result.force_supervised,
    )


# --- Kill switch ---


@router.post("/safety/kill", response_model=KillSwitchResponse, status_code=201)
async def activate_kill_switch(
    body: KillSwitchActivate,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> KillSwitchResponse:
    svc = KillSwitchService(db)
    row = await svc.activate(
        scope=body.scope,
        target=body.target,
        reason=body.reason,
        activated_by=_user_id(request),
    )
    return KillSwitchResponse.model_validate(row)


@router.post("/safety/release/{switch_id}", response_model=KillSwitchResponse)
async def release_kill_switch(
    switch_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> KillSwitchResponse:
    user = getattr(request.state, "user", {})
    roles = user.get("roles", [])
    if "admin" not in roles and "super_admin" not in roles:
        raise HTTPException(status_code=403, detail="Admin role required to release kill switch")
    svc = KillSwitchService(db)
    try:
        row = await svc.release(switch_id, released_by=_user_id(request))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return KillSwitchResponse.model_validate(row)


@router.get("/safety/status", response_model=KillSwitchStatusResponse)
async def kill_switch_status(db: AsyncSession = Depends(get_db)) -> KillSwitchStatusResponse:
    svc = KillSwitchService(db)
    active = await svc.list_active()
    return KillSwitchStatusResponse(
        any_active=len(active) > 0,
        switches=[KillSwitchResponse.model_validate(s) for s in active],
    )


# --- Transparency (Article 50) ---


@router.post("/transparency/check", response_model=TransparencyCheckResponse)
async def transparency_check(
    request: Request,
    channel: str = "web",
    db: AsyncSession = Depends(get_db),
) -> TransparencyCheckResponse:
    user = getattr(request.state, "user", {})
    subject_id = user.get("sub", "anonymous")
    session_id = request.headers.get("X-Session-ID")
    svc = TransparencyService(db)
    should, text = await svc.check_and_disclose(
        subject_id=subject_id,
        channel=channel,
        session_id=session_id,
    )
    return TransparencyCheckResponse(
        should_disclose=should,
        disclosure_text=text if should else None,
        disclosed=should,
    )


# --- AI literacy ---


@router.post("/literacy/completions", response_model=LiteracyStatusResponse)
async def record_literacy_completion(
    body: LiteracyCompletionRequest,
    db: AsyncSession = Depends(get_db),
) -> LiteracyStatusResponse:
    svc = EUAIActComplianceService(db)
    await svc.record_literacy_completion(body.user_id, score=body.score)
    status = await svc.get_literacy_status(body.user_id)
    return LiteracyStatusResponse(**status)


@router.get("/literacy/users/{user_id}/status", response_model=LiteracyStatusResponse)
async def literacy_status(user_id: str, db: AsyncSession = Depends(get_db)) -> LiteracyStatusResponse:
    svc = EUAIActComplianceService(db)
    status = await svc.get_literacy_status(user_id)
    return LiteracyStatusResponse(**status)


# --- FRIA ---


@router.get("/fria", response_model=list[FRIAResponse])
async def list_fria(db: AsyncSession = Depends(get_db)) -> list[FRIAResponse]:
    svc = EUAIActComplianceService(db)
    cases = await svc.list_fria_cases()
    return [FRIAResponse.model_validate(c) for c in cases]


@router.post("/fria", response_model=FRIAResponse, status_code=201)
async def create_fria(body: FRIACreate, db: AsyncSession = Depends(get_db)) -> FRIAResponse:
    svc = EUAIActComplianceService(db)
    case = await svc.create_fria(
        tenant_id=body.tenant_id,
        subject_id=body.subject_id,
        payload={
            **body.payload,
            "agent_id": body.agent_id,
            "environment": body.environment,
        },
    )
    return FRIAResponse.model_validate(case)


@router.get("/fria/{case_id}", response_model=FRIAResponse)
async def get_fria(case_id: UUID, db: AsyncSession = Depends(get_db)) -> FRIAResponse:
    svc = EUAIActComplianceService(db)
    case = await svc.get_fria(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="FRIA case not found")
    return FRIAResponse.model_validate(case)


@router.post("/fria/{case_id}/signoff", response_model=FRIAResponse)
async def signoff_fria(
    case_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> FRIAResponse:
    svc = EUAIActComplianceService(db)
    try:
        case = await svc.sign_off_fria(case_id, signed_by=_user_id(request))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FRIAResponse.model_validate(case)


# --- System cards & Annex IV ---


@router.post("/system-cards/{agent_id}/generate")
async def generate_system_card(agent_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    gen = SystemCardGenerator(db)
    try:
        path = await gen.generate_for_agent(agent_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"agent_id": str(agent_id), "path": path}


@router.post("/annex-iv/{agent_id}/generate")
async def generate_annex_iv(
    agent_id: UUID,
    fmt: str = "html",
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = AnnexIVReportService(db)
    try:
        return await svc.generate(agent_id, fmt=fmt)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/annex-iv/{agent_id}/export")
async def export_annex_iv(agent_id: UUID, fmt: str = "html") -> FileResponse:
    from api_gateway.services.annex_iv import EXPORT_DIR

    path = EXPORT_DIR / f"{agent_id}.{fmt if fmt == 'html' else 'md'}"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Report not generated; call POST generate first")
    media = "text/html" if fmt == "html" else "text/markdown"
    return FileResponse(path, media_type=media, filename=path.name)


# --- Data lineage ---


@router.get("/datasets/lineage")
async def list_dataset_lineage(db: AsyncSession = Depends(get_db)) -> dict:
    svc = DatasetLineageService(db)
    rows = await svc.list_all()
    return {
        "items": [
            {
                "id": str(r.id),
                "dataset_name": r.dataset_name,
                "source": r.source,
                "quality_score": r.quality_score,
                "bias_metrics": r.bias_metrics,
            }
            for r in rows
        ]
    }


@router.post("/datasets/lineage/{dataset_id}/bias-screening")
async def bias_screening(dataset_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = DatasetLineageService(db)
    try:
        row = await svc.run_bias_screening(dataset_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"id": str(row.id), "bias_metrics": row.bias_metrics}


# --- GPAI passports ---


@router.get("/gpai-passports")
async def list_gpai_passports(db: AsyncSession = Depends(get_db)) -> dict:
    svc = GPAIPassportService(db)
    rows = await svc.list_passports()
    return {
        "items": [
            {
                "id": str(r.id),
                "provider": r.provider,
                "model": r.model,
                "version": r.version,
                "training_data_summary_url": r.training_data_summary_url,
            }
            for r in rows
        ]
    }


@router.post("/gpai-passports/seed")
async def seed_gpai_passports(db: AsyncSession = Depends(get_db)) -> dict:
    svc = GPAIPassportService(db)
    rows = await svc.seed_provider_passports()
    return {"seeded": len(rows)}


# --- Dashboard ---


@router.get("/dashboard", response_model=EUAIActDashboardResponse)
async def eu_ai_act_dashboard(db: AsyncSession = Depends(get_db)) -> EUAIActDashboardResponse:
    svc = EUAIActComplianceService(db)
    return await svc.get_dashboard()
