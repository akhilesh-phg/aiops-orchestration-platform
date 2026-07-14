#!/usr/bin/env python3
"""
End-to-end demo: commit -> CI failure -> agent detects -> suggests fix -> human approves -> redeploy.

Requires API gateway and PostgreSQL (docker compose up). Neo4j optional but recommended.

Usage:
  uv run python scripts/demo_e2e_cicd_flow.py
  API_URL=http://localhost:8000 uv run python scripts/demo_e2e_cicd_flow.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from datetime import UTC, datetime

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from aiops_orchestrator import AgentMode
from api_gateway.database import Base
from api_gateway.models.agent import Agent
from api_gateway.services.agent_runtime import AgentRuntimeService
from api_gateway.services.knowledge_graph import get_knowledge_graph_service

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+asyncpg://aiops:aiops_dev_password@localhost:5432/aiops",
)
API_URL = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")


def _banner(step: str, detail: str) -> None:
    print(f"\n[{datetime.now(UTC).strftime('%H:%M:%S')}] {step}")
    print(f"  {detail}")


async def _ensure_cicd_agent(session: AsyncSession) -> Agent:
    result = await session.execute(
        select(Agent).where(Agent.agent_type == "cicd").limit(1)
    )
    agent = result.scalar_one_or_none()
    if agent:
        agent.mode = AgentMode.SUPERVISED.value
        return agent

    agent = Agent(
        name="CI/CD Agent (Demo)",
        agent_type="cicd",
        mode=AgentMode.SUPERVISED.value,
        environment="staging",
        config={"demo": True},
    )
    session.add(agent)
    await session.flush()
    return agent


async def run_demo() -> int:
    _banner("Step 1", "Simulated git commit pushed to main (acme/api)")
    commit_sha = "a1b2c3d4"
    print(f"  commit: {commit_sha}")

    engine = create_async_engine(DATABASE_URL)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        agent = await _ensure_cicd_agent(session)
        await session.commit()
        await session.refresh(agent)

        _banner("Step 2", "CI pipeline fails — lint error detected")
        task_input = {
            "owner": "acme",
            "repo": "api",
            "ref": "main",
            "commit_sha": commit_sha,
            "workflow_id": "ci.yml",
            "failure_log": (
                "Run npm run lint\n"
                "error  '@typescript-eslint/no-unused-vars' unused import 'foo' in src/auth.ts"
            ),
            "trigger_rebuild": True,
            "environment": agent.environment,
        }

        runtime = AgentRuntimeService(session)
        _banner("Step 3", "CI/CD agent analyzes failure and requests approval")
        task = await runtime.run_task(agent, task_input, actor_id="demo-script")
        await session.commit()

        print(f"  task_id: {task.id}")
        print(f"  status: {task.status}")
        print(f"  confidence: {task.confidence_score}")
        if task.recommendation:
            print(f"  recommendation: {task.recommendation.get('title', 'N/A')}")

        if not task.requires_approval:
            _banner("Note", "Task did not require approval; continuing as advisory completion")
        else:
            _banner("Step 4", "Human operator approves fix and redeploy")
            task = await runtime.approve_task(task, agent, approved_by="demo-operator")
            await session.commit()
            print(f"  final status: {task.status}")
            if task.result:
                print(f"  executed: {task.result.get('executed')}")

        kg = get_knowledge_graph_service()
        try:
            await kg.seed_demo(environment=agent.environment)
            _banner("Step 5", "Knowledge graph updated with deployment and dependencies")
        except Exception as exc:
            _banner("Step 5", f"Knowledge graph skipped ({exc})")

    _banner("Step 6", "Verify via HTTP API (optional)")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            health = await client.get(f"{API_URL}/health")
            print(f"  API health: {health.status_code}")
            kg_resp = await client.get(f"{API_URL}/api/v1/knowledge-graph")
            if kg_resp.status_code == 401:
                print("  knowledge-graph: requires auth (start dashboard or set token)")
            else:
                data = kg_resp.json()
                print(f"  knowledge-graph nodes: {len(data.get('nodes', []))}")
    except httpx.ConnectError:
        print(f"  API not reachable at {API_URL} (stack may be DB-only demo)")

    await engine.dispose()
    _banner("Done", "E2E demo completed — review dashboard Activity and Approvals")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(run_demo()))
    except Exception as exc:
        print(f"Demo failed: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
