"""Agent runtime API."""

from uuid import UUID

from aiops_orchestrator import AgentMode
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.schemas.agents import (
    AgentCreate,
    AgentResponse,
    AgentUpdate,
    PromotionEligibilityResponse,
    TaskCreate,
    TaskResponse,
)
from api_gateway.services.agent_runtime import AgentRuntimeService
from api_gateway.services.mode_promotion import AgentModePromotionService

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])


def _agent_response(agent) -> AgentResponse:
    return AgentResponse(
        id=agent.id,
        name=agent.name,
        agent_type=agent.agent_type,
        mode=agent.mode,
        status=agent.status,
        environment=agent.environment,
        config=agent.config,
        connector_ids=agent.connector_ids,
    )


def _task_response(task) -> TaskResponse:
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


@router.get("", response_model=list[AgentResponse])
async def list_agents(db: AsyncSession = Depends(get_db)) -> list[AgentResponse]:
    service = AgentRuntimeService(db)
    agents = await service.list_agents()
    return [_agent_response(a) for a in agents]


@router.post("", response_model=AgentResponse, status_code=201)
async def create_agent(
    body: AgentCreate,
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    service = AgentRuntimeService(db)
    agent = await service.create_agent(
        name=body.name,
        agent_type=body.agent_type,
        mode=AgentMode(body.mode),
        environment=body.environment,
        config=body.config,
        connector_ids=body.connector_ids,
    )
    return _agent_response(agent)


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return _agent_response(agent)


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: UUID,
    body: AgentUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    user = getattr(request.state, "user", {})
    agent = await service.update_agent(
        agent,
        mode=body.mode,
        environment=body.environment,
        config=body.config,
        connector_ids=body.connector_ids,
        actor_id=user.get("sub", "unknown"),
        session_id=request.headers.get("X-Session-ID"),
        ip_address=request.client.host if request.client else None,
    )
    return _agent_response(agent)


@router.post("/{agent_id}/start", response_model=AgentResponse)
async def start_agent(
    agent_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    user = getattr(request.state, "user", {})
    agent = await service.set_agent_status(
        agent,
        "running",
        actor_id=user.get("sub", "unknown"),
        session_id=request.headers.get("X-Session-ID"),
        ip_address=request.client.host if request.client else None,
    )
    return _agent_response(agent)


@router.post("/{agent_id}/stop", response_model=AgentResponse)
async def stop_agent(
    agent_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    user = getattr(request.state, "user", {})
    agent = await service.set_agent_status(
        agent,
        "stopped",
        actor_id=user.get("sub", "unknown"),
        session_id=request.headers.get("X-Session-ID"),
        ip_address=request.client.host if request.client else None,
    )
    return _agent_response(agent)


@router.post("/{agent_id}/tasks", response_model=TaskResponse, status_code=201)
async def run_agent_task(
    agent_id: UUID,
    body: TaskCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    user = getattr(request.state, "user", {})
    task = await service.run_task(
        agent,
        body.input,
        actor_id=user.get("sub", "anonymous"),
        approved=body.approved,
        user_roles=user.get("roles", []),
    )
    return _task_response(task)


@router.get("/{agent_id}/tasks", response_model=list[TaskResponse])
async def list_agent_tasks(
    agent_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> list[TaskResponse]:
    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    tasks = await service.list_tasks(agent_id)
    return [_task_response(t) for t in tasks]


@router.post("/{agent_id}/tasks/{task_id}/approve", response_model=TaskResponse)
async def approve_task(
    agent_id: UUID,
    task_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    from sqlalchemy import select

    from api_gateway.models.agent import AgentTask

    service = AgentRuntimeService(db)
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    result = await db.execute(select(AgentTask).where(AgentTask.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not task.requires_approval:
        raise HTTPException(status_code=400, detail="Task does not require approval")

    user = getattr(request.state, "user", {})
    task = await service.approve_task(task, agent, approved_by=user.get("sub", "unknown"))
    return _task_response(task)


@router.get("/{agent_id}/promotion", response_model=PromotionEligibilityResponse)
async def evaluate_mode_promotion(
    agent_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> PromotionEligibilityResponse:
    service = AgentModePromotionService(db)
    agent = await AgentRuntimeService(db).get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    eligibility = await service.evaluate(agent_id)
    return PromotionEligibilityResponse(
        agent_id=agent_id,
        current_mode=eligibility.current_mode.value,
        target_mode=eligibility.target_mode.value if eligibility.target_mode else None,
        eligible=eligibility.eligible,
        reason=eligibility.reason,
        metrics=eligibility.metrics,
    )


@router.post("/{agent_id}/promote", response_model=AgentResponse)
async def promote_agent_mode(
    agent_id: UUID,
    force: bool = False,
    db: AsyncSession = Depends(get_db),
) -> AgentResponse:
    service = AgentModePromotionService(db)
    try:
        agent, eligibility = await service.promote(agent_id, force=force)
    except ValueError:
        raise HTTPException(status_code=404, detail="Agent not found") from None
    if not eligibility.eligible and not force:
        raise HTTPException(
            status_code=400,
            detail={"message": "Agent not eligible for promotion", "reason": eligibility.reason},
        )
    return _agent_response(agent)
