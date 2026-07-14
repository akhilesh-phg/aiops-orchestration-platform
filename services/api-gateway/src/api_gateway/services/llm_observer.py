"""LLM observability service with LiteLLM callback integration."""

from __future__ import annotations

import hashlib
import logging
import time
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.compliance import PromptSanitizer

from api_gateway.models.llm_observer import LLMInteraction

logger = logging.getLogger(__name__)
_prompt_sanitizer = PromptSanitizer()


class LLMObserverService:
    """Persists LLM interaction records for cost and latency tracking."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record_interaction(
        self,
        *,
        request_id: str,
        provider: str,
        model: str,
        prompt: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost_usd: float,
        latency_ms: float,
        status: str,
        agent_id: str | None = None,
        task_id: str | None = None,
        error_message: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> LLMInteraction:
        sanitized = _prompt_sanitizer.sanitize(prompt)
        safe_prompt = sanitized.sanitized_text if not sanitized.blocked else "[BLOCKED]"
        prompt_hash = hashlib.sha256(safe_prompt.encode()).hexdigest()
        interaction = LLMInteraction(
            request_id=request_id,
            agent_id=agent_id,
            task_id=task_id,
            provider=provider,
            model=model,
            prompt_hash=prompt_hash,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            cost_usd=cost_usd,
            latency_ms=latency_ms,
            status=status,
            error_message=error_message,
            interaction_metadata={
                **(metadata or {}),
                "sanitized": True,
                "redactions": sanitized.redactions,
                "blocked": sanitized.blocked,
            },
        )
        self._session.add(interaction)
        await self._session.flush()
        return interaction


class LiteLLMObserverCallback:
    """LiteLLM success/failure callback that records interactions to the database."""

    def __init__(self, session_factory: Any) -> None:
        self._session_factory = session_factory
        self._pending: dict[str, float] = {}

    def _start_timer(self, request_id: str) -> None:
        self._pending[request_id] = time.perf_counter()

    def _elapsed_ms(self, request_id: str) -> float:
        start = self._pending.pop(request_id, None)
        if start is None:
            return 0.0
        return (time.perf_counter() - start) * 1000

    async def async_log_success_event(self, kwargs: dict, response_obj: Any, start_time: float, end_time: float) -> None:
        request_id = kwargs.get("litellm_call_id") or str(uuid.uuid4())
        latency_ms = (end_time - start_time) * 1000

        usage = getattr(response_obj, "usage", None)
        prompt_tokens = getattr(usage, "prompt_tokens", 0) if usage else 0
        completion_tokens = getattr(usage, "completion_tokens", 0) if usage else 0

        async with self._session_factory() as session:
            service = LLMObserverService(session)
            await service.record_interaction(
                request_id=request_id,
                provider=kwargs.get("custom_llm_provider", "unknown"),
                model=kwargs.get("model", "unknown"),
                prompt=str(kwargs.get("messages", "")),
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost_usd=kwargs.get("response_cost", 0.0) or 0.0,
                latency_ms=latency_ms,
                status="success",
                metadata={"litellm_call_id": request_id},
            )
            await session.commit()

    async def async_log_failure_event(self, kwargs: dict, response_obj: Any, start_time: float, end_time: float) -> None:
        request_id = kwargs.get("litellm_call_id") or str(uuid.uuid4())
        latency_ms = (end_time - start_time) * 1000

        async with self._session_factory() as session:
            service = LLMObserverService(session)
            await service.record_interaction(
                request_id=request_id,
                provider=kwargs.get("custom_llm_provider", "unknown"),
                model=kwargs.get("model", "unknown"),
                prompt=str(kwargs.get("messages", "")),
                prompt_tokens=0,
                completion_tokens=0,
                cost_usd=0.0,
                latency_ms=latency_ms,
                status="failure",
                error_message=str(response_obj),
                metadata={"litellm_call_id": request_id},
            )
            await session.commit()


def register_litellm_callbacks(session_factory: Any) -> LiteLLMObserverCallback:
    """Register LiteLLM callbacks for automatic LLM interaction logging."""
    import litellm

    callback = LiteLLMObserverCallback(session_factory)
    litellm.success_callback = [callback.async_log_success_event]
    litellm.failure_callback = [callback.async_log_failure_event]
    logger.info("LiteLLM observer callbacks registered")
    return callback
