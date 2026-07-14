"""Kill-switch primitive — per-agent, per-environment, global (Article 14)."""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from uuid import UUID

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.config import settings
from api_gateway.models.agent import Agent
from api_gateway.models.eu_ai_act import KillSwitch
from api_gateway.services.audit import AuditService

logger = logging.getLogger(__name__)

_REDIS_CHANNEL = "kill_switch"
_MEMORY_ACTIVE: list[KillSwitch] = []


class KillSwitchService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)

    async def activate(
        self,
        *,
        scope: str,
        target: str | None,
        reason: str,
        activated_by: str,
    ) -> KillSwitch:
        row = KillSwitch(
            scope=scope,
            target=target,
            active=True,
            activated_by=activated_by,
            reason=reason,
        )
        self._session.add(row)
        await self._session.flush()
        await self._publish_state()
        await self._audit.record(
            AuditEventCreate(
                actor_type=ActorType.USER,
                actor_id=activated_by,
                action=AuditEventType.EU_AI_ACT_KILL_SWITCH_TRIGGERED,
                resource_type="kill_switch",
                resource_id=str(row.id),
                outcome=AuditOutcome.SUCCESS,
                metadata={"scope": scope, "target": target, "reason": reason},
            )
        )
        if scope == "agent" and target:
            await self._stop_agent(target)
        return row

    async def release(self, switch_id: UUID, *, released_by: str) -> KillSwitch:
        result = await self._session.execute(
            select(KillSwitch).where(KillSwitch.id == switch_id)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise ValueError("Kill switch not found")
        if not row.active:
            return row
        row.active = False
        row.released_at = datetime.now(UTC)
        row.released_by = released_by
        await self._session.flush()
        await self._publish_state()
        await self._audit.record(
            AuditEventCreate(
                actor_type=ActorType.USER,
                actor_id=released_by,
                action=AuditEventType.EU_AI_ACT_KILL_SWITCH_RELEASED,
                resource_type="kill_switch",
                resource_id=str(row.id),
                outcome=AuditOutcome.SUCCESS,
                metadata={"scope": row.scope, "target": row.target},
            )
        )
        return row

    async def list_active(self) -> list[KillSwitch]:
        result = await self._session.execute(
            select(KillSwitch).where(KillSwitch.active.is_(True)).order_by(KillSwitch.activated_at.desc())
        )
        return list(result.scalars().all())

    async def is_blocked(
        self,
        *,
        agent_id: str,
        environment: str,
    ) -> tuple[bool, str | None]:
        active = await self.list_active()
        _MEMORY_ACTIVE.clear()
        _MEMORY_ACTIVE.extend(active)
        for switch in active:
            if switch.scope == "global":
                return True, switch.reason
            if switch.scope == "environment" and switch.target == environment:
                return True, switch.reason
            if switch.scope == "agent" and switch.target == agent_id:
                return True, switch.reason
        return False, None

    async def _stop_agent(self, agent_id: str) -> None:
        try:
            aid = UUID(agent_id)
        except ValueError:
            return
        result = await self._session.execute(select(Agent).where(Agent.id == aid))
        agent = result.scalar_one_or_none()
        if agent:
            agent.status = "stopped"
            await self._session.flush()

    async def _publish_state(self) -> None:
        active = await self.list_active()
        payload = json.dumps(
            [{"id": str(s.id), "scope": s.scope, "target": s.target} for s in active]
        )
        try:
            import redis.asyncio as redis

            client = redis.from_url(settings.redis_url, decode_responses=True)
            await client.publish(_REDIS_CHANNEL, payload)
            await client.set("kill_switch:active", payload, ex=3600)
            await client.aclose()
        except Exception:
            logger.debug("Kill switch pub/sub unavailable", exc_info=True)
