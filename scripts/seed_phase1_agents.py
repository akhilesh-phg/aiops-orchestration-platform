#!/usr/bin/env python3
"""Seed default Phase 1 agents (CI/CD + Monitoring) in advisory mode."""

import asyncio
import os

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from aiops_orchestrator import AgentMode
from api_gateway.models.agent import Agent
from api_gateway.database import Base


async def seed() -> None:
    database_url = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://aiops:aiops_dev_password@localhost:5432/aiops",
    )
    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        defaults = [
            Agent(
                name="CI/CD Agent",
                agent_type="cicd",
                mode=AgentMode.ADVISORY.value,
                environment="staging",
                config={"description": "Build failure analysis and fix suggestions"},
            ),
            Agent(
                name="Monitoring & Incident Agent",
                agent_type="monitoring",
                mode=AgentMode.ADVISORY.value,
                environment="staging",
                config={"description": "Alert correlation and incident triage"},
            ),
        ]
        for agent in defaults:
            session.add(agent)
        await session.commit()
        print(f"Seeded {len(defaults)} agents")


if __name__ == "__main__":
    asyncio.run(seed())
