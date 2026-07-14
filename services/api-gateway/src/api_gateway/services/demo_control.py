"""Redis-backed demo control state for the engineer control panel."""

from __future__ import annotations

import json
import logging
from copy import deepcopy
from typing import Any

import redis.asyncio as aioredis

from api_gateway.config import settings

logger = logging.getLogger(__name__)

REDIS_KEY = "demo:control:state"
PRESETS_KEY = "demo:control:presets"
STATE_TTL_SECONDS = 4 * 3600

DEFAULT_STATE: dict[str, Any] = {
    "scenario": {"active": None, "paused": False, "current_step": 0},
    "connectors": {},
    "agents": {},
    "llm": {"mode": "mock", "next_canned_response": None, "latency_ms": 400},
    "branding": {
        "client_name": "Purplehornbill Demo",
        "theme_preset": "enterprise-blue",
        "hide_banner": False,
        "logo_url": None,
    },
    "rbac": {"impersonate_user": None},
    "feature_gates": {},
    "audit": {"tamper_injected": False},
    "time": {"offset_seconds": 0},
}


class DemoControlService:
    def __init__(self) -> None:
        self._redis: aioredis.Redis | None = None

    async def _client(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(settings.redis_url, decode_responses=True)
        return self._redis

    async def get_state(self) -> dict[str, Any]:
        client = await self._client()
        raw = await client.get(REDIS_KEY)
        if not raw:
            return deepcopy(DEFAULT_STATE)
        return json.loads(raw)

    async def set_state(self, state: dict[str, Any]) -> dict[str, Any]:
        client = await self._client()
        await client.set(REDIS_KEY, json.dumps(state), ex=STATE_TTL_SECONDS)
        await self._broadcast(state)
        return state

    async def patch_state(self, updates: dict[str, Any]) -> dict[str, Any]:
        state = await self.get_state()
        _deep_merge(state, updates)
        return await self.set_state(state)

    async def reset_state(self) -> dict[str, Any]:
        return await self.set_state(deepcopy(DEFAULT_STATE))

    async def _broadcast(self, state: dict[str, Any]) -> None:
        try:
            from api_gateway.websocket.demo_control_manager import demo_control_manager

            await demo_control_manager.broadcast(state)
        except Exception as exc:
            logger.debug("Demo control broadcast skipped: %s", exc)

    async def list_presets(self) -> dict[str, Any]:
        client = await self._client()
        raw = await client.get(PRESETS_KEY)
        if not raw:
            return {}
        return json.loads(raw)

    async def save_preset(self, name: str, state: dict[str, Any] | None = None) -> dict[str, Any]:
        presets = await self.list_presets()
        presets[name] = state if state is not None else await self.get_state()
        client = await self._client()
        await client.set(PRESETS_KEY, json.dumps(presets), ex=STATE_TTL_SECONDS)
        return presets

    async def apply_preset(self, name: str) -> dict[str, Any]:
        presets = await self.list_presets()
        if name not in presets:
            raise KeyError(name)
        return await self.set_state(deepcopy(presets[name]))


def _deep_merge(base: dict[str, Any], updates: dict[str, Any]) -> None:
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value


_demo_control: DemoControlService | None = None


def get_demo_control_service() -> DemoControlService:
    global _demo_control
    if _demo_control is None:
        _demo_control = DemoControlService()
    return _demo_control
