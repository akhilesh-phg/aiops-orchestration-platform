#!/usr/bin/env python3
"""Purge demo tenants idle longer than DEMO_TENANT_IDLE_HOURS (hosted demo CronJob)."""

from __future__ import annotations

import asyncio
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services" / "api-gateway" / "src"))

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from api_gateway.models.activity import ActivityEvent


async def main() -> None:
    idle_hours = int(os.environ.get("DEMO_TENANT_IDLE_HOURS", "4"))
    database_url = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://aiops_demo:aiops_demo@localhost:5532/aiops_demo",
    )
    cutoff = datetime.now(UTC) - timedelta(hours=idle_hours)

    engine = create_async_engine(database_url)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    purged = 0
    async with session_factory() as db:
        result = await db.execute(
            select(ActivityEvent.tenant_id)
            .where(ActivityEvent.tenant_id.isnot(None))
            .group_by(ActivityEvent.tenant_id)
        )
        tenant_ids = [row[0] for row in result.all() if row[0]]

        for tenant_id in tenant_ids:
            last = await db.execute(
                select(ActivityEvent.timestamp)
                .where(ActivityEvent.tenant_id == tenant_id)
                .order_by(ActivityEvent.timestamp.desc())
                .limit(1)
            )
            row = last.scalar_one_or_none()
            if row is None or row < cutoff:
                await db.execute(delete(ActivityEvent).where(ActivityEvent.tenant_id == tenant_id))
                purged += 1
        await db.commit()

    await engine.dispose()
    print(f"tenant-gc: purged {purged} idle tenant(s) (idle>{idle_hours}h)")


if __name__ == "__main__":
    asyncio.run(main())
