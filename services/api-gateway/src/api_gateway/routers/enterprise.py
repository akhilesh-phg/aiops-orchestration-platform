"""Enterprise API — SSO, theming, feature gates, marketplace, fine-tuning, certification."""

from fastapi import APIRouter, HTTPException

from api_gateway.schemas.enterprise import (
    FineTuningJobRequest,
    ModuleToggleRequest,
    SSOLoginRequest,
    ThemeUpdateRequest,
)
from api_gateway.services.enterprise import EnterpriseService

router = APIRouter(prefix="/api/v1/enterprise", tags=["enterprise"])
_service = EnterpriseService()


@router.get("/sso/config")
async def sso_config() -> dict:
    return _service.get_sso_config()


@router.post("/sso/login-url")
async def sso_login_url(body: SSOLoginRequest) -> dict:
    return _service.get_sso_login_url(redirect_uri=body.redirect_uri)


@router.get("/theme")
async def get_theme() -> dict:
    return _service.get_theme()


@router.put("/theme")
async def update_theme(body: ThemeUpdateRequest) -> dict:
    try:
        return _service.update_theme(body.model_dump(exclude_none=True))
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/modules")
async def list_modules() -> dict:
    return {"modules": _service.list_modules()}


@router.put("/modules/{module_id}")
async def toggle_module(module_id: str, body: ModuleToggleRequest) -> dict:
    try:
        return _service.set_module(module_id, body.enabled)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/marketplace")
async def marketplace_catalog() -> dict:
    return {"modules": _service.list_marketplace()}


@router.post("/marketplace/{module_id}/install")
async def install_marketplace_module(module_id: str) -> dict:
    try:
        return _service.install_module(module_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/fine-tuning/jobs")
async def list_fine_tuning_jobs() -> dict:
    return {"jobs": _service.list_fine_tuning_jobs()}


@router.post("/fine-tuning/jobs", status_code=201)
async def create_fine_tuning_job(body: FineTuningJobRequest) -> dict:
    try:
        return _service.create_fine_tuning_job(
            base_model=body.base_model,
            dataset_uri=body.dataset_uri,
            hyperparameters=body.hyperparameters,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/certification/readiness")
async def certification_readiness() -> dict:
    return _service.get_certification_readiness()


@router.get("/upgrade/strategy")
async def upgrade_strategy() -> dict:
    return _service.get_upgrade_strategy()
