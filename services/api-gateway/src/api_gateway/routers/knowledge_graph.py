"""Knowledge graph API — service dependencies and incident patterns."""

from fastapi import APIRouter, Depends, Query

from api_gateway.schemas.knowledge_graph import (
    IncidentPatternCreate,
    KnowledgeGraphResponse,
    ServiceDependencyCreate,
)
from api_gateway.services.knowledge_graph import get_knowledge_graph_service

router = APIRouter(prefix="/api/v1/knowledge-graph", tags=["knowledge-graph"])


@router.get("", response_model=KnowledgeGraphResponse)
async def get_knowledge_graph(
    environment: str | None = Query(default=None),
) -> KnowledgeGraphResponse:
    service = get_knowledge_graph_service()
    return await service.get_graph(environment=environment)


@router.post("/seed", response_model=KnowledgeGraphResponse)
async def seed_knowledge_graph(
    environment: str = Query(default="staging"),
) -> KnowledgeGraphResponse:
    service = get_knowledge_graph_service()
    return await service.seed_demo(environment=environment)


@router.post("/dependencies", status_code=201)
async def add_dependency(body: ServiceDependencyCreate) -> dict:
    service = get_knowledge_graph_service()
    await service.add_dependency(
        source=body.source,
        target=body.target,
        environment=body.environment,
    )
    return {"status": "created", "source": body.source, "target": body.target}


@router.post("/incidents", status_code=201)
async def record_incident(body: IncidentPatternCreate) -> dict:
    service = get_knowledge_graph_service()
    incident_id = await service.record_incident(
        title=body.title,
        service=body.service,
        severity=body.severity,
        runbook=body.runbook,
    )
    return {"status": "created", "incident_id": incident_id}


@router.get("/impact/{service_name}")
async def get_impact_analysis(
    service_name: str,
    environment: str | None = Query(default=None),
) -> dict:
    service = get_knowledge_graph_service()
    return await service.get_impact_analysis(service_name, environment=environment)


@router.get("/incidents/correlated")
async def get_correlated_incidents(
    environment: str | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
) -> list[dict]:
    service = get_knowledge_graph_service()
    return await service.correlate_incidents(environment=environment, limit=limit)
