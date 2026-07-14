"""Framework-specific compliance endpoints — SOC2 TSC, HIPAA, SOX, PCI, FedRAMP, ITAR."""

from __future__ import annotations

import hashlib
import hmac
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.services.compliance_platform.access_campaigns import AccessCampaignService
from api_gateway.services.compliance_platform.breach_hipaa import HipaaBreachService
from api_gateway.services.compliance_platform.deidentify import DeidentifyService
from api_gateway.services.compliance_platform.pan_tokenizer import PanTokenizerService
from api_gateway.services.compliance_platform.phi_integrity import PhiIntegrityService
from api_gateway.services.compliance_platform.platform import CompliancePlatformService
from api_gateway.services.compliance_platform.sod_checker import SodCheckerService
from api_gateway.services.compliance_platform.ssp_generator import SspGeneratorService

router = APIRouter(prefix="/api/v1", tags=["compliance-frameworks"])

_pan_tokenizer = PanTokenizerService()
_deidentify = DeidentifyService()


class PhiSealRequest(BaseModel):
    table_name: str
    record_id: str
    data: dict = Field(default_factory=dict)


class DeidentifyRequest(BaseModel):
    text: str
    method: str = "safe_harbor"


class PanTokenizeRequest(BaseModel):
    pan: str


class BreachOpenRequest(BaseModel):
    title: str
    incident_id: str = "incident-1"
    individuals_affected: int = 1
    phi_types: list[str] = Field(default_factory=lambda: ["demographics"])


class SodDetectRequest(BaseModel):
    user_roles: dict[str, list[str]]
    user_actions: dict[str, list[str]]


class AttestationCreate(BaseModel):
    attestation_type: str
    period: str
    attestor_id: str
    statement: str
    deficiencies: list[dict] = Field(default_factory=list)
    material_weakness: bool = False


class ManagementReviewCreate(BaseModel):
    scheduled_for: str
    attendees: list[str] = Field(default_factory=list)


class PoamCreate(BaseModel):
    control_id: str
    weakness: str
    scheduled_completion: str
    risk_level: str = "moderate"
    owner: str


class CertSignOff(BaseModel):
    decision: str
    exception_reason: str | None = None


@router.post("/hipaa/phi/integrity/seal")
async def seal_phi(body: PhiSealRequest, db: AsyncSession = Depends(get_db)) -> dict:
    svc = PhiIntegrityService(db)
    return await svc.seal_record(table_name=body.table_name, record_id=body.record_id, data=body.data)


@router.post("/hipaa/phi/integrity/verify")
async def verify_phi(
    table_name: str = Query(...),
    record_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> dict:
    svc = PhiIntegrityService(db)
    return await svc.verify_record(table_name=table_name, record_id=record_id)


@router.post("/hipaa/phi/integrity/job")
async def run_phi_integrity_job(db: AsyncSession = Depends(get_db)) -> dict:
    svc = PhiIntegrityService(db)
    return await svc.run_verification_job()


@router.post("/hipaa/breach", status_code=201)
async def open_hipaa_breach(body: BreachOpenRequest, db: AsyncSession = Depends(get_db)) -> dict:
    svc = HipaaBreachService(db)
    return await svc.open_breach_case(incident=body.model_dump())


@router.post("/deidentify")
async def deidentify(body: DeidentifyRequest) -> dict:
    return _deidentify.deidentify(body.text, method=body.method)


@router.get("/sod/rules")
async def list_sod_rules(db: AsyncSession = Depends(get_db)) -> dict:
    svc = SodCheckerService(db)
    return {"rules": await svc.list_rules()}


@router.post("/sod/detect")
async def detect_sod(body: SodDetectRequest, db: AsyncSession = Depends(get_db)) -> dict:
    svc = SodCheckerService(db)
    conflicts = await svc.detect_conflicts(
        user_roles=body.user_roles, user_actions=body.user_actions
    )
    return {"conflicts": conflicts}


@router.get("/sod/conflicts")
async def list_sod_conflicts(db: AsyncSession = Depends(get_db)) -> dict:
    svc = SodCheckerService(db)
    return {"conflicts": await svc.list_open_conflicts()}


@router.get("/access-campaigns")
async def list_access_campaigns(db: AsyncSession = Depends(get_db)) -> dict:
    from sqlalchemy import select

    from api_gateway.models.compliance_platform import AccessCampaign

    result = await db.execute(select(AccessCampaign).order_by(AccessCampaign.started_at.desc()))
    items = [
        {
            "id": str(c.id),
            "name": c.name,
            "period": c.period,
            "status": c.status,
            "due_at": c.due_at.isoformat(),
        }
        for c in result.scalars().all()
    ]
    return {"items": items}


@router.post("/access-campaigns", status_code=201)
async def create_access_campaign(db: AsyncSession = Depends(get_db)) -> dict:
    svc = AccessCampaignService(db)
    return await svc.create_quarterly_campaign()


@router.get("/access-campaigns/{campaign_id}/status")
async def campaign_status(campaign_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = AccessCampaignService(db)
    return await svc.get_campaign_status(campaign_id)


@router.get("/access-campaigns/{campaign_id}/export")
async def export_campaign(campaign_id: UUID, db: AsyncSession = Depends(get_db)) -> dict:
    svc = AccessCampaignService(db)
    return await svc.export_evidence_bundle(campaign_id)


@router.post("/access-campaigns/certifications/{cert_id}/sign-off")
async def cert_sign_off(
    cert_id: UUID, body: CertSignOff, db: AsyncSession = Depends(get_db)
) -> dict:
    svc = AccessCampaignService(db)
    try:
        return await svc.sign_off(
            certification_id=cert_id,
            decision=body.decision,
            exception_reason=body.exception_reason,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/sox/attestations", status_code=201)
async def create_attestation(body: AttestationCreate, db: AsyncSession = Depends(get_db)) -> dict:
    platform = CompliancePlatformService(db)
    secret = "sox-attestation-signing-key"
    sig = hmac.new(secret.encode(), body.statement.encode(), hashlib.sha256).hexdigest()
    return await platform.create_attestation({**body.model_dump(), "signature_hmac": sig})


@router.post("/pci/tokenize")
async def tokenize_pan(body: PanTokenizeRequest) -> dict:
    try:
        return _pan_tokenizer.tokenize(body.pan)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/fedramp/ssp/generate")
async def generate_ssp(
    baseline: str = Query("moderate"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    platform = CompliancePlatformService(db)
    controls = await platform.list_controls(framework="nist_800_53")
    mapped = [
        {
            "reference": m["reference"],
            "title": c["title"],
            "status": c["implementation_status"],
        }
        for c in controls
        for m in c["framework_mappings"]
    ]
    gen = SspGeneratorService()
    ssp = gen.generate(baseline=baseline, mapped_controls=mapped[:50])
    validation = gen.validate_oscal_shape(ssp)
    return {"ssp": ssp, "validation": validation}


@router.post("/fedramp/poam", status_code=201)
async def create_poam(body: PoamCreate, db: AsyncSession = Depends(get_db)) -> dict:
    platform = CompliancePlatformService(db)
    return await platform.create_poam_item(body.model_dump())


@router.post("/iso27001/management-reviews", status_code=201)
async def create_management_review(
    body: ManagementReviewCreate, db: AsyncSession = Depends(get_db)
) -> dict:
    platform = CompliancePlatformService(db)
    return await platform.create_management_review(body.model_dump())


@router.get("/iso27001/management-reviews/ical")
async def management_review_ical(db: AsyncSession = Depends(get_db)) -> dict:
    platform = CompliancePlatformService(db)
    return {"ical_feed": await platform.export_management_review_ical()}


@router.post("/compliance/controls/soc2/availability/test")
async def test_soc2_availability(db: AsyncSession = Depends(get_db)) -> dict:
    platform = CompliancePlatformService(db)
    results = []
    for key in (
        "soc2.availability.capacity",
        "soc2.availability.dr_bcp",
        "soc2.availability.recovery_test",
    ):
        try:
            results.append(await platform.run_control_test(key))
        except KeyError:
            pass
    return {"results": results}
