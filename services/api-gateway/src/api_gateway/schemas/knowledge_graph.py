"""Knowledge graph API schemas."""

from pydantic import BaseModel, Field


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    properties: dict = Field(default_factory=dict)


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    type: str
    properties: dict = Field(default_factory=dict)


class KnowledgeGraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    stats: dict[str, int] = Field(default_factory=dict)


class ServiceDependencyCreate(BaseModel):
    source: str
    target: str
    environment: str = "staging"


class IncidentPatternCreate(BaseModel):
    title: str
    service: str
    severity: str = "warning"
    runbook: str | None = None
