"""PII-safe log sanitization middleware helpers."""

from __future__ import annotations

import re
from typing import Any

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
CREDIT_CARD_PATTERN = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
BEARER_PATTERN = re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)
API_KEY_PATTERN = re.compile(
    r"(api[_-]?key|token|secret|password|authorization)\s*[:=]\s*\S+",
    re.IGNORECASE,
)

REDACTED = "[REDACTED]"


def sanitize_string(value: str) -> str:
    value = BEARER_PATTERN.sub(f"Bearer {REDACTED}", value)
    value = API_KEY_PATTERN.sub(rf"\1={REDACTED}", value)
    value = EMAIL_PATTERN.sub(f"{REDACTED}@example.com", value)
    value = SSN_PATTERN.sub(REDACTED, value)
    value = CREDIT_CARD_PATTERN.sub(REDACTED, value)
    return value


def sanitize_value(value: Any) -> Any:
    if isinstance(value, str):
        return sanitize_string(value)
    if isinstance(value, dict):
        return {k: sanitize_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [sanitize_value(v) for v in value]
    return value
