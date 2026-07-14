"""LLM routing — enforce local-only models for ITAR/export-controlled content."""

from __future__ import annotations

from aiops_shared.data.classifier import ClassificationResult, ExportControlTag


LOCAL_ONLY_MODELS = frozenset({"llama-3.1", "llama3", "local/llama"})


def select_model(
    classification: ClassificationResult,
    requested_model: str,
) -> tuple[str, str | None]:
    """Return (model, denial_reason). denial_reason set when external model blocked."""
    if classification.export_control == ExportControlTag.ITAR:
        if requested_model.lower() not in LOCAL_ONLY_MODELS and not requested_model.startswith("local/"):
            return "llama-3.1", "itar_local_only"
        return requested_model, None
    if classification.llm_routing == "local_only":
        if requested_model.lower() not in LOCAL_ONLY_MODELS:
            return "llama-3.1", "export_control_local_only"
    return requested_model, None
