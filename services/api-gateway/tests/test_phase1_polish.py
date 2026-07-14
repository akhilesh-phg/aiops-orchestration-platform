"""Phase 1 polish — knowledge graph, reporting, and demo helpers."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from api_gateway.schemas.knowledge_graph import KnowledgeGraphResponse
from api_gateway.schemas.reports import ActivityReportResponse
from api_gateway.services.knowledge_graph import KnowledgeGraphService
from api_gateway.services.reports import ReportService


def test_knowledge_graph_demo_fallback():
    service = KnowledgeGraphService()
    service._driver = None  # noqa: SLF001
    graph = service._demo_fallback()
    assert isinstance(graph, KnowledgeGraphResponse)
    assert len(graph.nodes) >= 3
    assert any(n.type == "Service" for n in graph.nodes)
    assert any(e.type == "DEPENDS_ON" for e in graph.edges)


@pytest.mark.asyncio
async def test_report_service_with_no_agents():
    session = AsyncMock()
    agents_result = MagicMock()
    agents_result.scalars.return_value.all.return_value = []
    session.execute = AsyncMock(return_value=agents_result)

    events_result = MagicMock()
    events_result.all.return_value = []
    session.execute.side_effect = [agents_result, events_result]

    service = ReportService(session)
    report = await service.agent_activity_summary(period_days=7)
    assert isinstance(report, ActivityReportResponse)
    assert report.period_days == 7
    assert report.total_agents == 0
    assert report.total_tasks == 0
    assert report.generated_at <= datetime.now(UTC)
