"""Demo Engineer Control Panel API — demo_mode only."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.config import settings
from api_gateway.database import get_db
from api_gateway.services import llm_fake
from api_gateway.services.demo_control import get_demo_control_service
from api_gateway.websocket.demo_control_manager import demo_control_manager

# Ensure project root is on sys.path so scenario modules are importable
_ROOT = Path(__file__).resolve().parents[5]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

router = APIRouter(prefix="/api/v1/demo/control", tags=["demo-control"])


def _require_demo_engineer(request: Request) -> dict:
    if not settings.demo_mode:
        raise HTTPException(status_code=404, detail="Not found")
    user = getattr(request.state, "user", {})
    roles = set(user.get("roles", []))
    if not roles.intersection({"demo_engineer", "super_admin"}):
        raise HTTPException(status_code=403, detail="demo_engineer role required")
    return user


@router.get("/state")
async def get_control_state(request: Request) -> dict[str, Any]:
    _require_demo_engineer(request)
    return await get_demo_control_service().get_state()


@router.patch("/state")
async def patch_control_state(
    body: dict[str, Any],
    request: Request,
) -> dict[str, Any]:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state(body)


class ConnectorOverride(BaseModel):
    force_status: str | None = None
    latency_ms: int = 0
    error_rate: float = 0.0
    mode: str = "mock"


@router.post("/connectors/{connector_id}/force-status")
async def force_connector_status(
    connector_id: str,
    body: ConnectorOverride,
    request: Request,
) -> dict[str, Any]:
    _require_demo_engineer(request)
    svc = get_demo_control_service()
    return await svc.patch_state(
        {"connectors": {connector_id: {"force_status": body.force_status}}}
    )


@router.post("/connectors/{connector_id}/flip-mode")
async def flip_connector_mode(
    connector_id: str,
    body: ConnectorOverride,
    request: Request,
) -> dict[str, Any]:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state(
        {"connectors": {connector_id: {"mode": body.mode}}}
    )


class AgentOverride(BaseModel):
    mode_override: str | None = None
    confidence_override: float | None = Field(None, ge=0.0, le=1.0)
    force_outcome: str | None = None


@router.post("/agents/{agent_id}/override")
async def override_agent(
    agent_id: str,
    body: AgentOverride,
    request: Request,
) -> dict[str, Any]:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state(
        {
            "agents": {
                agent_id: body.model_dump(exclude_none=True),
            }
        }
    )


class LlmNextResponse(BaseModel):
    text: str
    latency_ms: int = 400
    cost_usd: float | None = None
    token_count: int | None = None


@router.post("/llm/next-response")
async def pin_llm_response(body: LlmNextResponse, request: Request) -> dict:
    _require_demo_engineer(request)
    llm_fake.set_next_response(body.text)
    llm_fake.set_latency_ms(body.latency_ms)
    if body.cost_usd and body.token_count:
        llm_fake.set_inject_cost(body.cost_usd, body.token_count)
    return await get_demo_control_service().patch_state(
        {"llm": {"next_canned_response": body.text, "latency_ms": body.latency_ms}}
    )


@router.post("/llm/inject-cost-spike")
async def inject_cost_spike(request: Request) -> dict:
    _require_demo_engineer(request)
    llm_fake.set_inject_cost(12.40, 5400)
    return await get_demo_control_service().patch_state(
        {"llm": {"inject_cost_usd": 12.40, "inject_token_count": 5400}}
    )


@router.post("/llm/use-real")
async def control_use_real_llm(request: Request, enabled: bool = True) -> dict:
    _require_demo_engineer(request)
    llm_fake.set_use_real(enabled)
    return await get_demo_control_service().patch_state(
        {"llm": {"mode": "real" if enabled else "mock"}}
    )


@router.post("/audit/inject-tamper")
async def inject_audit_tamper(request: Request) -> dict:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state(
        {"audit": {"tamper_injected": True}}
    )


@router.post("/feature-gates")
async def set_feature_gates(gates: dict[str, bool], request: Request) -> dict:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state({"feature_gates": gates})


class ImpersonateRequest(BaseModel):
    role: str


@router.post("/rbac/impersonate")
async def impersonate_user(body: ImpersonateRequest, request: Request) -> dict:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state(
        {"rbac": {"impersonate_user": body.role}}
    )


@router.post("/branding")
async def set_branding(branding: dict[str, Any], request: Request) -> dict:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state({"branding": branding})


@router.post("/time/offset")
async def set_time_offset(offset_seconds: int, request: Request) -> dict:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state(
        {"time": {"offset_seconds": offset_seconds}}
    )


@router.post("/scenarios/{name}/start")
async def control_start_scenario(
    name: str, request: Request, db: AsyncSession = Depends(get_db)
) -> dict:
    _require_demo_engineer(request)

    # Update UI state
    await get_demo_control_service().patch_state(
        {"scenario": {"active": name, "paused": False, "current_step": 0}}
    )

    # Actually execute the scenario so events appear in the activity feed
    try:
        mod = importlib.import_module(f"scripts.demo.scenarios.{name}")
    except ModuleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown scenario: {name}") from exc

    result = await mod.run(db)
    return {"scenario": name, "status": "started", **result}


@router.post("/scenarios/pause")
async def pause_scenario(request: Request) -> dict:
    _require_demo_engineer(request)
    return await get_demo_control_service().patch_state({"scenario": {"paused": True}})


@router.post("/scenarios/step")
async def advance_scenario_step(request: Request) -> dict:
    _require_demo_engineer(request)
    state = await get_demo_control_service().get_state()
    step = state.get("scenario", {}).get("current_step", 0) + 1
    return await get_demo_control_service().patch_state(
        {"scenario": {"current_step": step, "paused": False}}
    )


@router.post("/scenarios/replay")
async def replay_scenario(
    request: Request, db: AsyncSession = Depends(get_db)
) -> dict:
    _require_demo_engineer(request)
    state = await get_demo_control_service().get_state()
    active = state.get("scenario", {}).get("active")
    await get_demo_control_service().patch_state(
        {"scenario": {"active": active, "paused": False, "current_step": 0}}
    )

    # Re-run the scenario to create fresh events
    if active:
        try:
            mod = importlib.import_module(f"scripts.demo.scenarios.{active}")
            result = await mod.run(db)
            return {"scenario": active, "status": "replayed", **result}
        except ModuleNotFoundError:
            pass

    return {"scenario": active, "status": "replayed"}


@router.post("/reset/{scope}")
async def granular_reset(scope: str, request: Request) -> dict:
    _require_demo_engineer(request)
    if scope == "all":
        return await get_demo_control_service().reset_state()
    state = await get_demo_control_service().get_state()
    if scope in state:
        state[scope] = DEFAULT_STATE_FRAGMENT.get(scope, {})
        return await get_demo_control_service().set_state(state)
    raise HTTPException(status_code=400, detail=f"Unknown scope: {scope}")


DEFAULT_STATE_FRAGMENT = {
    "audit": {"tamper_injected": False},
    "llm": {"mode": "mock", "next_canned_response": None, "latency_ms": 400},
    "agents": {},
    "connectors": {},
}


class PresetSaveRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)


@router.get("/presets")
async def list_presets(request: Request) -> dict[str, Any]:
    _require_demo_engineer(request)
    return await get_demo_control_service().list_presets()


@router.post("/presets")
async def save_preset(body: PresetSaveRequest, request: Request) -> dict[str, Any]:
    _require_demo_engineer(request)
    return await get_demo_control_service().save_preset(body.name)


@router.post("/presets/{name}/apply")
async def apply_preset(name: str, request: Request) -> dict[str, Any]:
    _require_demo_engineer(request)
    try:
        return await get_demo_control_service().apply_preset(name)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Preset not found: {name}") from None


@router.websocket("/stream")
async def control_stream(websocket: WebSocket) -> None:
    if not settings.demo_mode:
        await websocket.close(code=1008)
        return
    await demo_control_manager.connect(websocket)
    try:
        state = await get_demo_control_service().get_state()
        await websocket.send_json({"type": "state", "state": state})
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        demo_control_manager.disconnect(websocket)
