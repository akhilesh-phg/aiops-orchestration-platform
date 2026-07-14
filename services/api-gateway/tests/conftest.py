"""Pytest configuration — ensure workspace packages are importable."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

for sub in (
    "services/api-gateway/src",
    "services/orchestrator/src",
    "services/connectors/src",
    "services/fine-tuning/src",
    "services/risk-classifier/src",
    "packages/shared-python/src",
):
    p = str(ROOT / sub)
    if p not in sys.path:
        sys.path.insert(0, p)
