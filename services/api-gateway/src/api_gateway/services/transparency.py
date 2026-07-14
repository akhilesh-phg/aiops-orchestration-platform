"""Article 50 transparency — AI interaction disclosure on first contact."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.eu_ai_act import TransparencyDisclosure
from api_gateway.services.audit import AuditService

logger = logging.getLogger(__name__)

DEFAULT_DISCLOSURE = (
    "You are interacting with an AI system operated by the AIOps Orchestration Platform. "
    "AI-generated outputs may be inaccurate. Human oversight is available on request."
)

_SESSION_HOURS = 24


class TransparencyService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)

    def get_disclosure_text(self, tenant_config: dict | None = None) -> str:
        if tenant_config:
            custom = tenant_config.get("ai_disclosure_text")
            if custom:
                return str(custom)
        return DEFAULT_DISCLOSURE

    async def check_and_disclose(
        self,
        *,
        subject_id: str,
        channel: str,
        session_id: str | None = None,
        tenant_config: dict | None = None,
    ) -> tuple[bool, str]:
        """Return (should_show_disclosure, disclosure_text). Records audit event when disclosed."""
        since = datetime.now(UTC) - timedelta(hours=_SESSION_HOURS)
        query = select(TransparencyDisclosure).where(
            TransparencyDisclosure.subject_id == subject_id,
            TransparencyDisclosure.channel == channel,
            TransparencyDisclosure.disclosed_at >= since,
        )
        if session_id:
            query = query.where(TransparencyDisclosure.session_id == session_id)
        result = await self._session.execute(query.limit(1))
        if result.scalar_one_or_none():
            return False, self.get_disclosure_text(tenant_config)

        text = self.get_disclosure_text(tenant_config)
        row = TransparencyDisclosure(
            subject_id=subject_id,
            channel=channel,
            disclosure_text=text,
            session_id=session_id,
        )
        self._session.add(row)
        await self._session.flush()

        audit = AuditService(self._session)
        await audit.record(
            AuditEventCreate(
                actor_type=ActorType.SYSTEM,
                actor_id="transparency-middleware",
                action=AuditEventType.EU_AI_ACT_TRANSPARENCY_DISCLOSURE,
                resource_type="subject",
                resource_id=subject_id,
                outcome=AuditOutcome.SUCCESS,
                metadata={"channel": channel, "session_id": session_id},
            )
        )
        return True, text
