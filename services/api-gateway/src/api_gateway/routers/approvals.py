"""Human-in-the-loop approval queue API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.models.agent import Agent
from api_gateway.schemas.approvals import ApprovalDecision, ApprovalItemResponse
from api_gateway.schemas.agents import TaskResponse
from api_gateway.services.approval import ApprovalEngine

router = APIRouter(prefix="/api/v1/approvals", tags=["approvals"])


def _risk_level(confidence: float | None) -> str | None:
    if confidence is None:
        return None
    if confidence >= 0.85:
        return "low"
    if confidence >= 0.60:
        return "medium"
    return "high"


async def _enrich_approval(task, db: AsyncSession) -> ApprovalItemResponse:
    agent_result = await db.execute(select(Agent).where(Agent.id == task.agent_id))
    agent = agent_result.scalar_one_or_none()
    rec = task.recommendation or {}
    return ApprovalItemResponse(
        id=task.id,
        agent_id=task.agent_id,
        agent_name=agent.name if agent else None,
        agent_type=agent.agent_type if agent else None,
        status=task.status,
        confidence_score=task.confidence_score,
        risk_level=rec.get("risk_level") or _risk_level(task.confidence_score),
        recommendation=task.recommendation,
        input=task.input,
        created_at=task.created_at,
    )


@router.get("", response_model=list[ApprovalItemResponse])
async def list_pending_approvals(
    db: AsyncSession = Depends(get_db),
) -> list[ApprovalItemResponse]:
    engine = ApprovalEngine(db)
    tasks = await engine.list_pending()
    return [await _enrich_approval(t, db) for t in tasks]


@router.post("/{task_id}/approve", response_model=TaskResponse)
async def approve_task(
    task_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    user = getattr(request.state, "user", {})
    engine = ApprovalEngine(db)
    try:
        task = await engine.approve(
            task_id,
            approved_by=user.get("sub", "unknown"),
            session_id=request.headers.get("X-Session-ID"),
            ip_address=request.client.host if request.client else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return TaskResponse(
        id=task.id,
        agent_id=task.agent_id,
        status=task.status,
        mode=task.mode,
        input=task.input,
        result=task.result,
        recommendation=task.recommendation,
        confidence_score=task.confidence_score,
        requires_approval=task.requires_approval,
        error=task.error,
    )


@router.post("/{task_id}/reject", response_model=TaskResponse)
async def reject_task(
    task_id: UUID,
    body: ApprovalDecision,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    user = getattr(request.state, "user", {})
    engine = ApprovalEngine(db)
    try:
        task = await engine.reject(
            task_id,
            rejected_by=user.get("sub", "unknown"),
            reason=body.reason,
            session_id=request.headers.get("X-Session-ID"),
            ip_address=request.client.host if request.client else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return TaskResponse(
        id=task.id,
        agent_id=task.agent_id,
        status=task.status,
        mode=task.mode,
        input=task.input,
        result=task.result,
        recommendation=task.recommendation,
        confidence_score=task.confidence_score,
        requires_approval=task.requires_approval,
        error=task.error,
    )
