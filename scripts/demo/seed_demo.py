#!/usr/bin/env python3
"""Idempotent demo data seeder."""

from __future__ import annotations

import asyncio
import hashlib
import os
import sys
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

# Add project roots to path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services" / "api-gateway" / "src"))
sys.path.insert(0, str(ROOT / "services" / "orchestrator" / "src"))
sys.path.insert(0, str(ROOT / "packages" / "shared-python" / "src"))

from aiops_orchestrator import AgentMode
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from api_gateway.database import Base
from api_gateway.models.activity import ActivityEvent
from api_gateway.models.agent import Agent, AgentTask
from api_gateway.models.audit import AuditLogEntry
from api_gateway.models.connector import Connector
from api_gateway.models.llm_observer import LLMInteraction

DEMO_CONNECTORS = [
    ("GitHub Demo", "github"),
    ("Kubernetes Demo", "kubernetes"),
    ("Prometheus Demo", "prometheus"),
    ("PagerDuty Demo", "pagerduty"),
    ("Slack Demo", "slack"),
    ("AWS Demo", "aws"),
    ("Datadog Demo", "datadog"),
    ("ArgoCD Demo", "argocd"),
    ("Jira Demo", "jira"),
    ("Trivy Demo", "trivy"),
]

AGENT_DEFS = [
    ("CI/CD Agent", "cicd", AgentMode.ADVISORY.value),
    ("Monitoring Agent", "monitoring", AgentMode.SUPERVISED.value),
    ("Infrastructure Agent", "infrastructure", AgentMode.SUPERVISED.value),
    ("Security Agent", "security", AgentMode.SUPERVISED.value),
    ("Cost Agent", "cost", AgentMode.ADVISORY.value),
    ("Release Agent", "release", AgentMode.AUTONOMOUS.value),
    ("Testing Agent", "testing", AgentMode.ADVISORY.value),
    ("Documentation Agent", "documentation", AgentMode.ADVISORY.value),
]

TENANT = "demo-seed"


async def _do_seed(session: AsyncSession) -> None:
    existing = await session.execute(select(Agent).limit(1))
    if existing.scalar_one_or_none() is not None:
        print("Demo already seeded — skipping")
        return

    connectors: list[Connector] = []
    for name, ctype in DEMO_CONNECTORS:
        c = Connector(
            name=name,
            connector_type=ctype,
            config={"demo": True},
            last_health_status="healthy",
            last_health_check=datetime.now(UTC),
            tenant_id=TENANT,
        )
        session.add(c)
        connectors.append(c)
    await session.flush()

    agents: list[Agent] = []
    for name, atype, mode in AGENT_DEFS:
        a = Agent(
            name=name,
            agent_type=atype,
            mode=mode,
            environment="staging",
            config={"description": f"Demo {name}"},
            connector_ids=[connectors[0].id] if connectors else None,
            tenant_id=TENANT,
        )
        session.add(a)
        agents.append(a)
    await session.flush()

    cicd = next(a for a in agents if a.agent_type == "cicd")
    pending = AgentTask(
        agent_id=cicd.id,
        status="awaiting_approval",
        mode=AgentMode.SUPERVISED.value,
        input={"description": "Fix CI lint failure", "target": "main"},
        requires_approval=True,
        confidence_score=0.72,
        recommendation={
            "type": "approval_request",
            "title": "Trigger workflow after lint fix",
            "risk_level": "medium",
        },
        tenant_id=TENANT,
    )
    session.add(pending)

    now = datetime.now(UTC)
    prev_hash = "0" * 64
    for i in range(50):
        ts = now - timedelta(days=14 - (i // 4))
        entry_hash = hashlib.sha256(f"{prev_hash}{i}".encode()).hexdigest()
        session.add(
            AuditLogEntry(
                sequence_number=i + 1,
                timestamp=ts,
                actor_type="agent" if i % 3 == 0 else "user",
                actor_id=str(agents[i % len(agents)].id),
                action="agent.task.executed" if i == 49 else f"demo.event.{i}",
                resource_type="agent_task",
                resource_id=str(uuid.uuid4()),
                outcome="success",
                confidence_score=0.92 if i == 49 else None,
                hash_chain=entry_hash,
                previous_hash=prev_hash,
                tenant_id=TENANT,
            )
        )
        prev_hash = entry_hash

    models_providers = [
        ("openai", "gpt-4o-mini", 0.002),
        ("anthropic", "claude-3-5-sonnet", 0.008),
        ("google", "gemini-1.5-flash", 0.001),
    ]
    for i in range(40):
        prov, model, cost = models_providers[i % 3]
        session.add(
            LLMInteraction(
                timestamp=now - timedelta(days=10 - (i // 5)),
                request_id=f"demo-req-{i}",
                agent_id=str(agents[i % len(agents)].id),
                provider=prov,
                model=model,
                prompt_hash=hashlib.sha256(f"prompt-{i}".encode()).hexdigest(),
                prompt_tokens=200 + i * 10,
                completion_tokens=80 + i * 5,
                total_tokens=280 + i * 15,
                cost_usd=cost * (i + 1),
                latency_ms=300 + i * 20,
                status="success",
                tenant_id=TENANT,
            )
        )

    for i in range(15):
        session.add(
            ActivityEvent(
                timestamp=now - timedelta(hours=i * 6),
                event_type="agent.task.completed",
                severity="info",
                title=f"Demo activity event {i}",
                actor_type="agent",
                actor_id=str(agents[i % len(agents)].id),
                agent_id=agents[i % len(agents)].id,
                tenant_id=TENANT,
            )
        )

    await session.commit()
    print(f"Seeded {len(agents)} agents, {len(connectors)} connectors, audit, LLM, activity")


async def seed(session: AsyncSession | None = None) -> None:
    """Populate demo DB with agents, connectors, audit, LLM, and pending approval."""
    if session is not None:
        await _do_seed(session)
        return

    database_url = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://aiops_demo:aiops_demo_password@localhost:5532/aiops_demo",
    )
    engine = create_async_engine(database_url)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with factory() as sess:
        await _do_seed(sess)
    await engine.dispose()


async def main() -> None:
    await seed()


if __name__ == "__main__":
    asyncio.run(main())
