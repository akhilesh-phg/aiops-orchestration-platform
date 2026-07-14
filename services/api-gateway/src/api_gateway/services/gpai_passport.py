"""GPAI model passport ingestion and linkage to LLM interactions."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.eu_ai_act import GPAIModelPassport
from api_gateway.models.llm_observer import LLMInteraction

# Provider documentation references (model cards)
_PROVIDER_DEFAULTS: dict[str, dict] = {
    "openai": {
        "training_data_summary_url": "https://platform.openai.com/docs/models",
        "copyright_policy_url": "https://openai.com/policies/terms-of-use",
    },
    "anthropic": {
        "training_data_summary_url": "https://docs.anthropic.com/en/docs/about-claude/model-deprecations",
        "copyright_policy_url": "https://www.anthropic.com/legal/aup",
    },
    "meta": {
        "training_data_summary_url": "https://ai.meta.com/llama/",
        "copyright_policy_url": "https://ai.meta.com/llama/license/",
    },
}


class GPAIPassportService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_or_create_passport(
        self,
        *,
        provider: str,
        model: str,
        version: str | None = None,
    ) -> GPAIModelPassport:
        version = version or "latest"
        result = await self._session.execute(
            select(GPAIModelPassport).where(
                GPAIModelPassport.provider == provider,
                GPAIModelPassport.model == model,
                GPAIModelPassport.version == version,
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing

        defaults = _PROVIDER_DEFAULTS.get(provider.lower(), {})
        row = GPAIModelPassport(
            provider=provider,
            model=model,
            version=version,
            capabilities={"modalities": ["text"], "provider": provider},
            limitations={"known_hallucinations": True, "requires_human_oversight_for_high_risk": True},
            training_data_summary_url=defaults.get("training_data_summary_url"),
            copyright_policy_url=defaults.get("copyright_policy_url"),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def link_interaction(self, interaction_id: UUID, passport_id: UUID) -> None:
        result = await self._session.execute(
            select(LLMInteraction).where(LLMInteraction.id == interaction_id)
        )
        row = result.scalar_one_or_none()
        if row:
            row.model_passport_id = passport_id
            await self._session.flush()

    async def list_passports(self) -> list[GPAIModelPassport]:
        result = await self._session.execute(
            select(GPAIModelPassport).order_by(GPAIModelPassport.ingested_at.desc())
        )
        return list(result.scalars().all())

    async def seed_provider_passports(self) -> list[GPAIModelPassport]:
        seeds = [
            ("openai", "gpt-4o", "2024-05"),
            ("anthropic", "claude-3-5-sonnet", "20241022"),
            ("meta", "llama-3.1-70b", "2024-07"),
        ]
        created = []
        for provider, model, version in seeds:
            created.append(
                await self.get_or_create_passport(provider=provider, model=model, version=version)
            )
        return created
