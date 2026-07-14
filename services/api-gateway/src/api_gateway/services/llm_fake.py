"""In-process fake LLM provider for demo mode."""

from __future__ import annotations

import asyncio
import hashlib
import time
import uuid
from typing import Any

# Module-level overrides consumed by control panel
_next_response: str | None = None
_latency_ms: int = 400
_inject_cost_usd: float | None = None
_inject_token_count: int | None = None
_use_real: bool = False


def set_next_response(text: str | None) -> None:
    global _next_response
    _next_response = text


def set_latency_ms(ms: int) -> None:
    global _latency_ms
    _latency_ms = ms


def set_inject_cost(cost_usd: float, tokens: int) -> None:
    global _inject_cost_usd, _inject_token_count
    _inject_cost_usd = cost_usd
    _inject_token_count = tokens


def set_use_real(enabled: bool) -> None:
    global _use_real
    _use_real = enabled


def is_use_real() -> bool:
    return _use_real


CANNED_RESPONSES: dict[str, str] = {
    "cicd_failure": (
        "The CI pipeline failed due to a lint error in `src/api/handlers.py` line 42. "
        "Recommend fixing the unused import and re-triggering the workflow."
    ),
    "prod_incident": (
        "Correlated HighCPU alert with recent deployment of api-gateway. "
        "Recommend scaling replicas from 2 to 4 and monitoring p99 latency."
    ),
    "cost_spike": (
        "AWS spend increased 38% driven by m5.2xlarge instances in us-east-1. "
        "Recommend rightsizing to m5.xlarge for estimated $760/month savings."
    ),
    "security_vuln": (
        "Critical CVE-2024-1234 in openssl requires immediate base image update. "
        "Confidence below production threshold — route to approval."
    ),
    "compliance_audit": (
        "Evidence collection 78% complete. Two controls pending: access review and "
        "encryption-at-rest verification. Audit chain integrity verified."
    ),
    "default": (
        "Based on current telemetry and knowledge graph context, I recommend "
        "a supervised rollout with human approval before production changes."
    ),
}


async def fake_completion(
    *,
    messages: list[dict[str, Any]] | str,
    model: str = "gpt-4o-mini",
    provider: str = "openai",
    scenario: str | None = None,
) -> dict[str, Any]:
    """Return a canned LLM response with realistic token/cost metrics."""
    global _next_response, _inject_cost_usd, _inject_token_count

    await asyncio.sleep(_latency_ms / 1000.0)

    text = _next_response
    if text:
        _next_response = None
    else:
        text = CANNED_RESPONSES.get(scenario or "", CANNED_RESPONSES["default"])

    prompt = str(messages)
    prompt_tokens = _inject_token_count or max(120, len(prompt) // 4)
    completion_tokens = max(80, len(text) // 4)
    cost = _inject_cost_usd if _inject_cost_usd is not None else round(
        (prompt_tokens * 0.000003 + completion_tokens * 0.000006), 4
    )
    _inject_cost_usd = None
    _inject_token_count = None

    return {
        "id": str(uuid.uuid4()),
        "model": model,
        "provider": provider,
        "choices": [{"message": {"role": "assistant", "content": text}}],
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
        },
        "cost_usd": cost,
        "latency_ms": _latency_ms,
        "prompt_hash": hashlib.sha256(prompt.encode()).hexdigest(),
    }


def register_fake_litellm_callbacks(session_factory: Any) -> None:
    """Register LiteLLM callbacks that short-circuit to the fake provider."""
    import litellm

    from api_gateway.services.llm_observer import LLMObserverService

    async def fake_success(kwargs: dict, response_obj: Any, start_time: float, end_time: float) -> None:
        if is_use_real():
            return
        request_id = kwargs.get("litellm_call_id") or str(uuid.uuid4())
        scenario = kwargs.get("metadata", {}).get("scenario")
        result = await fake_completion(
            messages=kwargs.get("messages", ""),
            model=kwargs.get("model", "gpt-4o-mini"),
            provider=kwargs.get("custom_llm_provider", "openai"),
            scenario=scenario,
        )
        latency_ms = (end_time - start_time) * 1000 if end_time > start_time else result["latency_ms"]

        async with session_factory() as session:
            service = LLMObserverService(session)
            await service.record_interaction(
                request_id=request_id,
                provider=result["provider"],
                model=result["model"],
                prompt=str(kwargs.get("messages", "")),
                prompt_tokens=result["usage"]["prompt_tokens"],
                completion_tokens=result["usage"]["completion_tokens"],
                cost_usd=result["cost_usd"],
                latency_ms=latency_ms,
                status="success",
                metadata={"demo": True, "fake_llm": True},
            )
            await session.commit()

    async def fake_failure(kwargs: dict, response_obj: Any, start_time: float, end_time: float) -> None:
        if is_use_real():
            return
        request_id = kwargs.get("litellm_call_id") or str(uuid.uuid4())
        latency_ms = (end_time - start_time) * 1000

        async with session_factory() as session:
            service = LLMObserverService(session)
            await service.record_interaction(
                request_id=request_id,
                provider=kwargs.get("custom_llm_provider", "openai"),
                model=kwargs.get("model", "unknown"),
                prompt=str(kwargs.get("messages", "")),
                prompt_tokens=0,
                completion_tokens=0,
                cost_usd=0.0,
                latency_ms=latency_ms,
                status="failure",
                error_message=str(response_obj),
                metadata={"demo": True, "fake_llm": True},
            )
            await session.commit()

    litellm.success_callback = [fake_success]
    litellm.failure_callback = [fake_failure]
