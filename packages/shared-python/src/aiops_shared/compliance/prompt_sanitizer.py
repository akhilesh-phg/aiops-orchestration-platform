"""Strip sensitive data from LLM prompts before external API calls."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from aiops_shared.data import DataClassifier, PIIDetector, mask_pii

# Default categories that must never leave the tenant boundary via cloud LLM APIs.
DEFAULT_DENY_CATEGORIES = frozenset(
    {
        "PII",
        "PHI",
        "CREDENTIALS",
        "API_KEYS",
        "RESTRICTED",
        "CONFIDENTIAL",
    }
)

_CREDENTIAL_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*\S+"),
    re.compile(r"-----BEGIN [A-Z ]+-----[\s\S]+?-----END [A-Z ]+-----"),
    re.compile(r"eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"),  # JWT
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]+"),
]


@dataclass
class SanitizationResult:
    sanitized_text: str
    redactions: list[str] = field(default_factory=list)
    blocked: bool = False
    block_reason: str | None = None


class PromptSanitizer:
    """Removes PII, credentials, and deny-listed classifications from LLM prompts."""

    def __init__(
        self,
        deny_categories: frozenset[str] | None = None,
        *,
        block_on_restricted: bool = True,
    ) -> None:
        self.deny_categories = deny_categories or DEFAULT_DENY_CATEGORIES
        self.block_on_restricted = block_on_restricted
        self._classifier = DataClassifier()
        self._pii = PIIDetector()

    def sanitize(self, text: str, *, context: dict[str, Any] | None = None) -> SanitizationResult:
        redactions: list[str] = []
        working = text

        classification = self._classifier.classify(working)
        if classification.classification.value in self.deny_categories:
            if self.block_on_restricted:
                return SanitizationResult(
                    sanitized_text="",
                    redactions=[f"classification:{classification.classification.value}"],
                    blocked=True,
                    block_reason=(
                        f"Content classified as {classification.classification.value} "
                        "and blocked by deny-list"
                    ),
                )
            working = f"[REDACTED:{classification.classification.value}]"
            redactions.append(f"classification:{classification.classification.value}")

        entities = self._pii.detect(working)
        if entities:
            working = mask_pii(working, entities)
            redactions.extend(f"pii:{e.entity_type}" for e in entities)

        for pattern in _CREDENTIAL_PATTERNS:
            if pattern.search(working):
                working = pattern.sub("[REDACTED:CREDENTIAL]", working)
                redactions.append("credential_pattern")

        if context:
            for key in ("api_key", "token", "password", "secret", "credentials"):
                if key in context and context[key]:
                    redactions.append(f"context:{key}")

        return SanitizationResult(
            sanitized_text=working,
            redactions=list(dict.fromkeys(redactions)),
        )
