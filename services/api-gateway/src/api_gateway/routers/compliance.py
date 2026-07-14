"""Compliance API — dashboard, evidence, DSR, retention, residency, SoD, prompt sanitizer."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db

from api_gateway.schemas.compliance import (
    ComplianceDashboardResponse,
    DSRCreateRequest,
    DSRResponse,
    PromptSanitizeRequest,
    ResidencyUpdate,
    RetentionPolicyUpdate,
    SoDCheckRequest,
)
from api_gateway.services.compliance_engine import ComplianceEngineService
from api_gateway.services.eu_ai_act import EUAIActComplianceService
from api_gateway.schemas.eu_ai_act import LiteracyCompletionRequest, LiteracyStatusResponse
from aiops_shared.compliance.dsr import DSRType

router = APIRouter(prefix="/api/v1/compliance", tags=["compliance"])
_service = ComplianceEngineService()


def _dsr_to_response(req) -> DSRResponse:
    return DSRResponse(
        id=req.id,
        subject_email=req.subject_email,
        request_type=req.request_type.value,
        status=req.status.value,
        created_at=req.created_at.isoformat(),
        completed_at=req.completed_at.isoformat() if req.completed_at else None,
        export_uri=req.export_uri,
        actions_taken=req.actions_taken,
    )


@router.get("/dashboard", response_model=ComplianceDashboardResponse)
async def compliance_dashboard() -> ComplianceDashboardResponse:
    data = _service.get_dashboard()
    return ComplianceDashboardResponse(**data)


@router.get("/evidence")
async def list_evidence() -> dict:
    items = _service.evidence.list_evidence()
    return {
        "items": [_service._evidence_to_dict(i) for i in items],
        "coverage": _service.evidence.coverage_by_framework(),
    }


@router.post("/evidence/collect")
async def collect_evidence() -> dict:
    items = _service.collect_all_evidence()
    return {"collected": len(items), "items": items}


@router.post("/evidence/export")
async def export_evidence() -> dict:
    return _service.export_evidence_bundle()


@router.get("/dsr")
async def list_dsr_requests() -> list[DSRResponse]:
    return [_dsr_to_response(r) for r in _service.dsr.list_requests()]


@router.post("/dsr", response_model=DSRResponse, status_code=201)
async def create_dsr(body: DSRCreateRequest) -> DSRResponse:
    try:
        dsr_type = DSRType(body.request_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid request_type") from exc
    req = _service.dsr.create(
        body.subject_email,
        dsr_type,
        requested_by="api",
    )
    return _dsr_to_response(req)


@router.post("/dsr/{request_id}/process", response_model=DSRResponse)
async def process_dsr(request_id: str) -> DSRResponse:
    try:
        req = _service.dsr.start_processing(request_id)
        if req.request_type in (DSRType.ACCESS, DSRType.PORTABILITY):
            req = _service.dsr.complete_access(
                request_id, f"s3://evidence-exports/dsr/{request_id}.json"
            )
        elif req.request_type == DSRType.ERASURE:
            req = _service.dsr.complete_erasure(
                request_id,
                ["audit_logs:anonymized", "llm_interactions:purged", "sessions:deleted"],
            )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _dsr_to_response(req)


@router.get("/retention")
async def list_retention_policies() -> dict:
    return {"policies": _service.retention.list_policies()}


@router.put("/retention")
async def update_retention_policy(body: RetentionPolicyUpdate) -> dict:
    try:
        return _service.update_retention_policy(body.category, body.retention_days)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/retention/run")
async def run_retention_job() -> dict:
    actions = _service.run_retention_job()
    return {"executed": len(actions), "actions": actions}


@router.get("/residency")
async def get_residency() -> dict:
    return _service.residency.to_dict()


@router.put("/residency")
async def update_residency(body: ResidencyUpdate) -> dict:
    updates = body.model_dump(exclude_none=True)
    return _service.update_residency(updates)


@router.post("/residency/air-gapped")
async def enable_air_gapped_residency() -> dict:
    return _service.set_air_gapped_residency()


@router.post("/sod/check")
async def check_separation_of_duties(body: SoDCheckRequest) -> dict:
    violation = _service.sod.evaluate_action(
        body.action,
        {
            "requester_id": body.requester_id,
            "approver_id": body.approver_id,
            "requester_roles": body.requester_roles or [],
            "approver_roles": body.approver_roles or [],
            "environment": body.environment,
        },
    )
    return {
        "allowed": violation is None,
        "violation": (
            {"rule": violation.rule, "message": violation.message}
            if violation
            else None
        ),
    }


@router.post("/training/completions", response_model=LiteracyStatusResponse)
async def record_training_completion(
    body: LiteracyCompletionRequest,
    db: AsyncSession = Depends(get_db),
) -> LiteracyStatusResponse:
    """AI literacy module completion (EU AI Act Article 4)."""
    svc = EUAIActComplianceService(db)
    await svc.record_literacy_completion(body.user_id, score=body.score)
    status = await svc.get_literacy_status(body.user_id)
    return LiteracyStatusResponse(**status)


@router.post("/prompt/sanitize")
async def sanitize_prompt(body: PromptSanitizeRequest) -> dict:
    deny = frozenset(body.deny_categories) if body.deny_categories else None
    sanitizer = _service.sanitizer
    if deny:
        from aiops_shared.compliance.prompt_sanitizer import PromptSanitizer

        sanitizer = PromptSanitizer(deny_categories=deny)
    result = sanitizer.sanitize(body.text)
    return {
        "sanitized_text": result.sanitized_text,
        "redactions": result.redactions,
        "blocked": result.blocked,
        "block_reason": result.block_reason,
    }
