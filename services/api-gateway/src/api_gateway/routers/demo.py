"""Demo API endpoints — only mounted when settings.demo_mode is True."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.config import settings
from api_gateway.database import get_db
from api_gateway.middleware.demo_tenant import get_current_tenant_id
from api_gateway.services import llm_fake

router = APIRouter(tags=["demo"])

_ROOT = Path(__file__).resolve().parents[5]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def _require_demo() -> None:
    if not settings.demo_mode:
        raise HTTPException(status_code=404, detail="Not found")


def _require_role(user: dict, *roles: str) -> None:
    user_roles = set(user.get("roles", []))
    if not user_roles.intersection(roles):
        raise HTTPException(status_code=403, detail="Insufficient permissions")


@router.get("/api/v1/info")
async def platform_info() -> dict[str, Any]:
    return {
        "demo": settings.demo_mode,
        "mock_connectors": settings.mock_connectors,
        "mock_llm": settings.mock_llm,
        "version": settings.api_version,
        "tenant_id": get_current_tenant_id(),
        "env": settings.api_env,
    }


@router.get("/api/v1/demo/tenant")
async def get_demo_tenant(request: Request) -> dict[str, str | None]:
    _require_demo()
    tenant = getattr(request.state, "demo_tenant_id", None) or get_current_tenant_id()
    return {"tenant_id": tenant}


class ResetResponse(BaseModel):
    message: str
    scope: str


@router.post("/api/v1/demo/reset")
async def reset_demo(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> ResetResponse:
    _require_demo()
    user = getattr(request.state, "user", {})
    _require_role(user, "super_admin")

    from api_gateway.models.activity import ActivityEvent
    from api_gateway.models.agent import Agent, AgentTask
    from api_gateway.models.audit import AuditLogEntry
    from api_gateway.models.connector import Connector
    from api_gateway.models.llm_observer import LLMInteraction

    for model in (ActivityEvent, AgentTask, Agent, Connector, LLMInteraction):
        await db.execute(delete(model))
    await db.execute(delete(AuditLogEntry))
    await db.commit()

    seed_mod = importlib.import_module("scripts.demo.seed_demo")
    await seed_mod.seed(db)

    return ResetResponse(message="Demo environment reset", scope="all")


@router.post("/api/v1/demo/scenarios/{name}/start")
async def start_scenario(name: str, request: Request, db: AsyncSession = Depends(get_db)) -> dict:
    _require_demo()
    user = getattr(request.state, "user", {})
    _require_role(user, "admin", "super_admin", "demo_engineer")

    try:
        mod = importlib.import_module(f"scripts.demo.scenarios.{name}")
    except ModuleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown scenario: {name}") from exc

    result = await mod.run(db)
    return {"scenario": name, "status": "started", **result}


class UseRealLlmRequest(BaseModel):
    enabled: bool = True


@router.post("/api/v1/demo/llm/use-real")
async def toggle_real_llm(body: UseRealLlmRequest, request: Request) -> dict:
    _require_demo()
    user = getattr(request.state, "user", {})
    _require_role(user, "super_admin")
    llm_fake.set_use_real(body.enabled)
    return {"mock_llm": not body.enabled, "use_real": body.enabled}


@router.get("/api/v1/demo/scenarios")
async def list_scenarios() -> dict[str, list[str]]:
    _require_demo()
    return {
        "scenarios": [
            "cicd_failure",
            "prod_incident",
            "cost_spike",
            "security_vuln",
            "compliance_audit",
        ]
    }
