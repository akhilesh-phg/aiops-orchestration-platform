from aiops_orchestrator.agents.cicd import CICDAgent
from aiops_orchestrator.agents.cost import CostAgent
from aiops_orchestrator.agents.documentation import DocumentationAgent
from aiops_orchestrator.agents.infrastructure import InfrastructureAgent
from aiops_orchestrator.agents.monitoring import MonitoringAgent
from aiops_orchestrator.agents.release import ReleaseAgent
from aiops_orchestrator.agents.security import SecurityAgent
from aiops_orchestrator.agents.testing import TestingAgent

AGENT_REGISTRY: dict[str, type] = {
    "cicd": CICDAgent,
    "monitoring": MonitoringAgent,
    "infrastructure": InfrastructureAgent,
    "security": SecurityAgent,
    "cost": CostAgent,
    "documentation": DocumentationAgent,
    "testing": TestingAgent,
    "release": ReleaseAgent,
}

PHASE1_AGENTS = frozenset({"cicd", "monitoring"})
PHASE2_AGENTS = frozenset(
    {"infrastructure", "security", "cost", "documentation", "testing", "release"}
)

__all__ = [
    "AGENT_REGISTRY",
    "PHASE1_AGENTS",
    "PHASE2_AGENTS",
    "CICDAgent",
    "MonitoringAgent",
    "InfrastructureAgent",
    "SecurityAgent",
    "CostAgent",
    "DocumentationAgent",
    "TestingAgent",
    "ReleaseAgent",
]
