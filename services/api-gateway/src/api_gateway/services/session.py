"""Session management with Redis — idle timeout and concurrent session limits."""

from __future__ import annotations

import json
import logging
import time
import uuid
from typing import Any

import redis.asyncio as redis

from api_gateway.config import settings

logger = logging.getLogger(__name__)


class SessionService:
    """Tracks user sessions in Redis with configurable idle timeout."""

    def __init__(self) -> None:
        self._redis: redis.Redis | None = None

    async def _client(self) -> redis.Redis:
        if self._redis is None:
            self._redis = redis.from_url(settings.redis_url, decode_responses=True)
        return self._redis

    def _session_key(self, session_id: str) -> str:
        return f"session:{session_id}"

    def _user_sessions_key(self, user_id: str) -> str:
        return f"user_sessions:{user_id}"

    async def create_session(
        self,
        user_id: str,
        claims: dict[str, Any],
        access_token_ttl: int | None = None,
        *,
        mfa_pending: bool = False,
    ) -> str:
        client = await self._client()
        session_id = str(uuid.uuid4())
        ttl = access_token_ttl or settings.session_idle_timeout_seconds
        now = time.time()

        session_data = {
            "user_id": user_id,
            "created_at": now,
            "last_activity": now,
            "roles": claims.get("roles", []),
            "email": claims.get("email"),
            "mfa_pending": mfa_pending,
        }

        pipe = client.pipeline()
        pipe.setex(self._session_key(session_id), ttl, json.dumps(session_data))
        pipe.sadd(self._user_sessions_key(user_id), session_id)
        pipe.expire(self._user_sessions_key(user_id), settings.session_max_lifespan_seconds)

        # Enforce concurrent session limit
        sessions = await client.smembers(self._user_sessions_key(user_id))
        if len(sessions) > settings.session_max_concurrent:
            excess = len(sessions) - settings.session_max_concurrent
            for old_id in list(sessions)[:excess]:
                await self.invalidate_session(old_id, user_id)

        await pipe.execute()
        return session_id

    async def touch_session(self, session_id: str) -> bool:
        """Refresh idle timeout; return False if session expired."""
        client = await self._client()
        key = self._session_key(session_id)
        raw = await client.get(key)
        if not raw:
            return False

        data = json.loads(raw)
        data["last_activity"] = time.time()
        await client.setex(
            key,
            settings.session_idle_timeout_seconds,
            json.dumps(data),
        )
        return True

    async def clear_mfa_pending(self, session_id: str) -> bool:
        client = await self._client()
        key = self._session_key(session_id)
        raw = await client.get(key)
        if not raw:
            return False
        data = json.loads(raw)
        data["mfa_pending"] = False
        data["last_activity"] = time.time()
        await client.setex(key, settings.session_idle_timeout_seconds, json.dumps(data))
        return True

    async def get_session(self, session_id: str) -> dict[str, Any] | None:
        client = await self._client()
        raw = await client.get(self._session_key(session_id))
        if not raw:
            return None
        return json.loads(raw)

    async def invalidate_session(self, session_id: str, user_id: str | None = None) -> None:
        client = await self._client()
        if user_id:
            await client.srem(self._user_sessions_key(user_id), session_id)
        await client.delete(self._session_key(session_id))

    async def invalidate_all_user_sessions(self, user_id: str) -> None:
        client = await self._client()
        sessions = await client.smembers(self._user_sessions_key(user_id))
        for sid in sessions:
            await client.delete(self._session_key(sid))
        await client.delete(self._user_sessions_key(user_id))
