"""Annex IV technical documentation report generation (Article 11)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from api_gateway.services.gpai_passport import GPAIPassportService
from api_gateway.services.risk_classifier_service import RiskClassifierService
from api_gateway.services.system_cards import SystemCardGenerator

_REPO_ROOT = Path(__file__).resolve().parents[5]
EXPORT_DIR = _REPO_ROOT / "docs" / "compliance" / "eu_ai_act" / "annex-iv"


class AnnexIVReportService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._risk = RiskClassifierService(session)
        self._cards = SystemCardGenerator(session)
        self._gpai = GPAIPassportService(session)

    async def generate(
        self,
        agent_id: UUID,
        *,
        tenant_id: str = "default",
        fmt: str = "html",
    ) -> dict:
        result = await self._session.execute(select(Agent).where(Agent.id == agent_id))
        agent = result.scalar_one_or_none()
        if not agent:
            raise ValueError("Agent not found")

        await self._cards.generate_for_agent(agent_id, tenant_id=tenant_id)
        classification = await self._risk.get_classification(
            tenant_id, str(agent.id), agent.environment
        )
        passports = await self._gpai.list_passports()

        body = self._render(agent, classification, passports)
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        ext = "html" if fmt == "html" else "md"
        path = EXPORT_DIR / f"{agent.id}.{ext}"
        if fmt == "html":
            html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Annex IV — {agent.name}</title></head>
<body><pre style="font-family: system-ui; white-space: pre-wrap;">{body}</pre></body>
</html>"""
            path.write_text(html, encoding="utf-8")
        else:
            path.write_text(body, encoding="utf-8")

        return {
            "agent_id": str(agent_id),
            "format": fmt,
            "path": str(path),
            "download_uri": f"/api/v1/eu-ai-act/annex-iv/{agent_id}/export?format={fmt}",
            "generated_at": datetime.now(UTC).isoformat(),
        }

    def _render(self, agent, classification, passports) -> str:
        risk = classification.risk_level if classification else "minimal"
        sections = [
            ("1. General description", f"AI system: {agent.name} ({agent.agent_type})"),
            ("2. Detailed description of elements", f"Mode: {agent.mode}, env: {agent.environment}"),
            ("3. Development process", "LangGraph orchestrator + connector framework"),
            ("4. Monitoring, functioning, control", "LLM observer, confidence scoring, kill switch"),
            ("5. Risk management system", f"Risk level: {risk}"),
            ("6. Data governance", "dataset_lineage table + Qdrant payload dataset_id"),
            ("7. Human oversight", "Advisory / Supervised / Autonomous + approval engine"),
            ("8. Accuracy, robustness, cybersecurity", "mTLS, Vault, retries, audit hash chain"),
            ("9. Detailed information for deployers", f"System card: docs/compliance/system-cards/{agent.id}.md"),
        ]
        lines = [
            f"# Annex IV Technical Documentation\n\n_Agent: {agent.name}_\n_Generated: {datetime.now(UTC).isoformat()}_\n"
        ]
        for title, content in sections:
            lines.append(f"## {title}\n\n{content}\n")
        if passports:
            lines.append("## GPAI model passports\n")
            for p in passports[:5]:
                lines.append(f"- {p.provider}/{p.model} v{p.version}")
        return "\n".join(lines)
