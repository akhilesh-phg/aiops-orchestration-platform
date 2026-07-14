"""PCI DSS — PAN tokenization and log truncation."""

from __future__ import annotations

import hashlib
import re
import secrets
from typing import Any

PAN_PATTERN = re.compile(r"\b(?:\d[ -]*?){13,19}\b")


def luhn_valid(number: str) -> bool:
    digits = [int(c) for c in re.sub(r"\D", "", number)]
    if len(digits) < 13:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


class PanTokenizerService:
    """Vault FPE-style tokenization (dev: in-memory token map)."""

    def __init__(self) -> None:
        self._token_map: dict[str, str] = {}

    def tokenize(self, pan: str) -> dict[str, Any]:
        digits = re.sub(r"\D", "", pan)
        if not luhn_valid(digits):
            raise ValueError("Invalid PAN (Luhn check failed)")
        token = f"tok_{hashlib.sha256(digits.encode()).hexdigest()[:16]}"
        self._token_map[token] = digits
        return {
            "token": token,
            "last4": digits[-4:],
            "truncated_display": f"****-****-****-{digits[-4:]}",
        }

    def resolve(self, token: str) -> str | None:
        return self._token_map.get(token)

    def truncate_for_log(self, text: str) -> str:
        def _replace(match: re.Match[str]) -> str:
            digits = re.sub(r"\D", "", match.group())
            if len(digits) >= 13 and luhn_valid(digits):
                return f"****-****-****-{digits[-4:]}"
            return match.group()

        return PAN_PATTERN.sub(_replace, text)

    def mask_response(self, data: dict[str, Any]) -> dict[str, Any]:
        """Ensure PAN never appears in API responses."""
        import json

        raw = json.dumps(data)
        return {"data": self.truncate_for_log(raw), "pan_redacted": True}
