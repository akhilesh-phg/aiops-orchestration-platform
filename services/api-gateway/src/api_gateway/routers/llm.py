"""LLM observability API."""

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from api_gateway.database import get_db
from api_gateway.models.llm_observer import LLMInteraction
from api_gateway.services.audit import AuditService

router = APIRouter(prefix="/api/v1/llm", tags=["llm"])


@router.get("/interactions")
async def list_llm_interactions(
    limit: int = Query(default=50, le=500),
    offset: int = Query(default=0, ge=0),
    agent_id: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    query = select(LLMInteraction).order_by(LLMInteraction.timestamp.desc())
    if agent_id:
        query = query.where(LLMInteraction.agent_id == agent_id)
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    interactions = list(result.scalars().all())
    return [
        {
            "id": str(i.id),
            "timestamp": i.timestamp.isoformat(),
            "request_id": i.request_id,
            "agent_id": i.agent_id,
            "provider": i.provider,
            "model": i.model,
            "prompt_tokens": i.prompt_tokens,
            "completion_tokens": i.completion_tokens,
            "total_tokens": i.total_tokens,
            "cost_usd": i.cost_usd,
            "latency_ms": i.latency_ms,
            "status": i.status,
        }
        for i in interactions
    ]


@router.post("/prompts/access")
async def log_prompt_inspector_access(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Audit-log access to the prompt inspector (Admin+ gated in UI)."""
    user = getattr(request.state, "user", {})
    audit = AuditService(db)
    await audit.record(
        AuditEventCreate(
            actor_type=ActorType.USER,
            actor_id=user.get("sub", "unknown"),
            action="llm.prompt_inspector.accessed",
            resource_type="llm",
            resource_id="prompt_inspector",
            outcome=AuditOutcome.SUCCESS,
            metadata={"path": "/llm/prompts"},
            session_id=request.headers.get("X-Session-ID"),
            ip_address=request.client.host if request.client else None,
        )
    )
    return {"status": "logged"}


@router.get("/summary")
async def llm_summary(
    db: AsyncSession = Depends(get_db),
) -> dict:
    result = await db.execute(
        select(
            func.count(LLMInteraction.id).label("total_calls"),
            func.sum(LLMInteraction.total_tokens).label("total_tokens"),
            func.sum(LLMInteraction.cost_usd).label("total_cost_usd"),
            func.avg(LLMInteraction.latency_ms).label("avg_latency_ms"),
        )
    )
    row = result.one()
    return {
        "total_calls": row.total_calls or 0,
        "total_tokens": int(row.total_tokens or 0),
        "total_cost_usd": round(float(row.total_cost_usd or 0), 4),
        "avg_latency_ms": round(float(row.avg_latency_ms or 0), 2),
    }
