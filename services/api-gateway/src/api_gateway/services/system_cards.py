"""System card auto-generation per agent (Article 13 transparency to deployers)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from api_gateway.services.risk_classifier_service import RiskClassifierService

_REPO_ROOT = Path(__file__).resolve().parents[5]
SYSTEM_CARDS_DIR = _REPO_ROOT / "docs" / "compliance" / "system-cards"


class SystemCardGenerator:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._risk = RiskClassifierService(session)

    async def generate_for_agent(self, agent_id: UUID, *, tenant_id: str = "default") -> str:
        result = await self._session.execute(select(Agent).where(Agent.id == agent_id))
        agent = result.scalar_one_or_none()
        if not agent:
            raise ValueError("Agent not found")

        classification = await self._risk.get_classification(
            tenant_id, str(agent.id), agent.environment
        )
        risk_level = classification.risk_level if classification else "minimal"
        annex = classification.annex_iii_category if classification else None
        justification = classification.justification if classification else "Not yet classified"

        content = self._render_markdown(
            agent=agent,
            risk_level=risk_level,
            annex_iii_category=annex,
            justification=justification,
        )
        SYSTEM_CARDS_DIR.mkdir(parents=True, exist_ok=True)
        path = SYSTEM_CARDS_DIR / f"{agent.id}.md"
        path.write_text(content, encoding="utf-8")
        return str(path)

    async def generate_all(self, *, tenant_id: str = "default") -> list[str]:
        result = await self._session.execute(select(Agent))
        paths = []
        for agent in result.scalars().all():
            paths.append(await self.generate_for_agent(agent.id, tenant_id=tenant_id))
        return paths

    def _render_markdown(
        self,
        *,
        agent: Agent,
        risk_level: str,
        annex_iii_category: str | None,
        justification: str,
    ) -> str:
        config = agent.config or {}
        return f"""# System Card: {agent.name}

_Generated: {datetime.now(UTC).isoformat()}_

## Purpose

{config.get("purpose", f"AIOps {agent.agent_type} agent for automated operations.")}

## Intended use

- Environment: `{agent.environment}`
- Operating mode: `{agent.mode}`
- Agent type: `{agent.agent_type}`

## Out-of-scope use

- Prohibited practices under EU AI Act Article 5 (social scoring, manipulative AI, etc.)
- Use cases outside configured connectors and tenant boundaries

## Model & training data summary

- Primary models: configured via platform LLM gateway (OpenAI, Anthropic, Meta Llama)
- RAG datasets: see `dataset_lineage` records linked to vector-store collections

## Evaluation & limitations

- Confidence scoring gates autonomous actions
- Human oversight via Advisory / Supervised / Autonomous modes
- Known limitation: LLM outputs may be inaccurate; verify before production changes

## Risk classification (EU AI Act Annex III)

| Field | Value |
|-------|-------|
| Risk level | **{risk_level}** |
| Annex III category | {annex_iii_category or "N/A"} |
| Justification | {justification} |

## Oversight measures (Article 14)

- Kill switch: per-agent, per-environment, and global scopes
- Approval queue for supervised mode
- Audit log with hash-chain integrity

## Provider

AIOps Orchestration Platform — GPAI-integrating AI system
"""
