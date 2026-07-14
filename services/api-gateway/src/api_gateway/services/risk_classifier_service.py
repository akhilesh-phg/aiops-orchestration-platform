"""Risk classifier service — persists classifications and gates agent execution."""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

from aiops_risk_classifier import RiskClassificationEngine, classify_agent
from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from aiops_shared.risk_classifier import ClassificationCheckResponse, RiskLevel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.config import settings
from api_gateway.models.eu_ai_act import RiskClassification
from api_gateway.services.audit import AuditService

logger = logging.getLogger(__name__)

_CACHE_PREFIX = "risk_classifier:"
_CACHE_TTL = 60


class RiskClassifierService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)
        self._engine = RiskClassificationEngine()
        self._memory_cache: dict[str, tuple[ClassificationCheckResponse, float]] = {}

    def _cache_key(self, tenant_id: str, agent_id: str, environment: str) -> str:
        return f"{tenant_id}:{agent_id}:{environment}"

    async def _get_redis(self):
        try:
            import redis.asyncio as redis

            return redis.from_url(settings.redis_url, decode_responses=True)
        except Exception:
            return None

    async def create_classification(
        self,
        *,
        tenant_id: str,
        agent_id: str,
        environment: str,
        risk_level: str,
        justification: str,
        classified_by: str,
        annex_iii_category: str | None = None,
        valid_until: datetime | None = None,
    ) -> RiskClassification:
        row = RiskClassification(
            tenant_id=tenant_id,
            agent_id=agent_id,
            environment=environment,
            risk_level=risk_level,
            annex_iii_category=annex_iii_category,
            justification=justification,
            classified_by=classified_by,
            valid_until=valid_until,
        )
        self._session.add(row)
        await self._session.flush()
        await self._audit.record(
            AuditEventCreate(
                actor_type=ActorType.USER,
                actor_id=classified_by,
                action=AuditEventType.EU_AI_ACT_CLASSIFICATION_CREATED,
                resource_type="risk_classification",
                resource_id=str(row.id),
                outcome=AuditOutcome.SUCCESS,
                metadata={
                    "tenant_id": tenant_id,
                    "agent_id": agent_id,
                    "environment": environment,
                    "risk_level": risk_level,
                },
            )
        )
        await self._invalidate_cache(tenant_id, agent_id, environment)
        return row

    async def get_classification(
        self, tenant_id: str, agent_id: str, environment: str
    ) -> RiskClassification | None:
        result = await self._session.execute(
            select(RiskClassification)
            .where(
                RiskClassification.tenant_id == tenant_id,
                RiskClassification.agent_id == agent_id,
                RiskClassification.environment == environment,
            )
            .order_by(RiskClassification.classified_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def check(
        self,
        *,
        tenant_id: str,
        agent_id: str,
        environment: str,
        agent_type: str | None = None,
        intent_tags: list[str] | None = None,
        action: str = "execute",
    ) -> ClassificationCheckResponse:
        cache_key = self._cache_key(tenant_id, agent_id, environment)
        cached = await self._get_cached(cache_key)
        if cached:
            return cached

        stored = await self.get_classification(tenant_id, agent_id, environment)
        if stored and stored.valid_until and stored.valid_until < datetime.now(UTC):
            stored = None

        if stored:
            result = self._engine.classify(
                agent_type=agent_type or "unknown",
                environment=environment,
                intent_tags=intent_tags,
                stored_risk_level=stored.risk_level,
                stored_annex_category=stored.annex_iii_category,
                stored_justification=stored.justification,
            )
        else:
            result = classify_agent(
                agent_type=agent_type or "unknown",
                environment=_normalize_env(environment),
                intent_tags=intent_tags,
            )

        response = ClassificationCheckResponse(
            allowed=result.allowed,
            risk_level=RiskLevel(result.risk_level.value),
            annex_iii_category=result.annex_iii_category,
            justification=result.justification,
            force_supervised=result.force_supervised,
        )
        await self._set_cached(cache_key, response)
        if not response.allowed:
            await self._audit.record(
                AuditEventCreate(
                    actor_type=ActorType.SYSTEM,
                    actor_id="risk-classifier",
                    action=AuditEventType.EU_AI_ACT_RISK_EVENT,
                    resource_type="agent",
                    resource_id=agent_id,
                    outcome=AuditOutcome.DENIED,
                    metadata={
                        "action": action,
                        "risk_level": response.risk_level.value,
                        "justification": response.justification,
                    },
                )
            )
        return response

    async def list_classifications(self, tenant_id: str | None = None) -> list[RiskClassification]:
        query = select(RiskClassification).order_by(RiskClassification.classified_at.desc())
        if tenant_id:
            query = query.where(RiskClassification.tenant_id == tenant_id)
        result = await self._session.execute(query.limit(200))
        return list(result.scalars().all())

    async def ensure_default_for_agent(
        self,
        *,
        tenant_id: str,
        agent_id: UUID,
        agent_type: str,
        environment: str,
        classified_by: str = "system",
    ) -> RiskClassification:
        existing = await self.get_classification(tenant_id, str(agent_id), environment)
        if existing:
            return existing
        inferred = classify_agent(agent_type=agent_type, environment=_normalize_env(environment))
        return await self.create_classification(
            tenant_id=tenant_id,
            agent_id=str(agent_id),
            environment=environment,
            risk_level=inferred.risk_level.value,
            annex_iii_category=inferred.annex_iii_category,
            justification=inferred.justification,
            classified_by=classified_by,
            valid_until=datetime.now(UTC) + timedelta(days=365),
        )

    async def _get_cached(self, key: str) -> ClassificationCheckResponse | None:
        client = await self._get_redis()
        if client:
            try:
                raw = await client.get(_CACHE_PREFIX + key)
                if raw:
                    data = json.loads(raw)
                    return ClassificationCheckResponse(**data)
            except Exception:
                logger.debug("Redis cache miss for risk classifier", exc_info=True)
            finally:
                await client.aclose()
        entry = self._memory_cache.get(key)
        if entry and entry[1] > datetime.now(UTC).timestamp():
            return entry[0]
        return None

    async def _set_cached(self, key: str, response: ClassificationCheckResponse) -> None:
        payload = response.model_dump(mode="json")
        payload["risk_level"] = response.risk_level.value
        client = await self._get_redis()
        if client:
            try:
                await client.setex(
                    _CACHE_PREFIX + key,
                    _CACHE_TTL,
                    json.dumps(payload),
                )
                return
            except Exception:
                logger.debug("Redis cache set failed for risk classifier", exc_info=True)
            finally:
                await client.aclose()
        self._memory_cache[key] = (
            response,
            datetime.now(UTC).timestamp() + _CACHE_TTL,
        )

    async def _invalidate_cache(self, tenant_id: str, agent_id: str, environment: str) -> None:
        key = self._cache_key(tenant_id, agent_id, environment)
        self._memory_cache.pop(key, None)
        client = await self._get_redis()
        if client:
            try:
                await client.delete(_CACHE_PREFIX + key)
            finally:
                await client.aclose()


def _normalize_env(environment: str) -> str:
    if environment in ("production", "prod"):
        return "prod"
    return environment
