"""Slack bot — @mention commands for deploy, status, approve/reject."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.config import settings
from api_gateway.models.agent import Agent, AgentTask
from api_gateway.services.agent_runtime import AgentRuntimeService
from api_gateway.services.approval import ApprovalEngine
from api_gateway.services.transparency import TransparencyService

logger = logging.getLogger(__name__)


class SlackBotService:
    """Handles Slack Events API and slash-command style @mentions."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._agents = AgentRuntimeService(session)
        self._approvals = ApprovalEngine(session)

    def verify_signature(
        self,
        *,
        timestamp: str,
        signature: str,
        body: bytes,
    ) -> bool:
        if not settings.slack_signing_secret:
            return settings.api_env == "development"

        if abs(time.time() - int(timestamp)) > 60 * 5:
            return False

        sig_basestring = f"v0:{timestamp}:{body.decode('utf-8')}"
        computed = (
            "v0="
            + hmac.new(
                settings.slack_signing_secret.encode(),
                sig_basestring.encode(),
                hashlib.sha256,
            ).hexdigest()
        )
        return hmac.compare_digest(computed, signature)

    async def handle_event(self, payload: dict[str, Any]) -> dict[str, Any]:
        if payload.get("type") == "url_verification":
            return {"challenge": payload.get("challenge", "")}

        event = payload.get("event", {})
        if event.get("type") != "app_mention":
            return {"ok": True}

        text = event.get("text", "").lower()
        channel = event.get("channel", "")
        user = event.get("user", "slack-user")

        response_text = await self._dispatch_command(text, user_id=user, channel=channel)
        return {"ok": True, "response": response_text}

    async def handle_slash_command(self, form: dict[str, str]) -> dict[str, Any]:
        command = form.get("command", "")
        text = form.get("text", "").strip().lower()
        user = form.get("user_id", "slack-user")

        response_text = await self._dispatch_command(f"{command} {text}".strip(), user_id=user)
        return {
            "response_type": "ephemeral",
            "text": response_text,
        }

    async def _dispatch_command(self, text: str, *, user_id: str, channel: str = "") -> str:
        transparency = TransparencyService(self._session)
        should_disclose, disclosure = await transparency.check_and_disclose(
            subject_id=user_id,
            channel="slack",
        )
        prefix = f"_{disclosure}_\n\n" if should_disclose else ""

        if "status" in text:
            return prefix + await self._cmd_status()
        if "approve" in text:
            task_id = self._extract_task_id(text)
            if not task_id:
                return prefix + "Usage: `@aiops approve <task-id>`"
            return prefix + await self._cmd_approve(task_id, user_id)
        if "reject" in text:
            task_id = self._extract_task_id(text)
            if not task_id:
                return prefix + "Usage: `@aiops reject <task-id>`"
            return prefix + await self._cmd_reject(task_id, user_id)
        if "deploy" in text or "ci" in text:
            return prefix + await self._cmd_deploy(text)
        if "help" in text or text.strip() in ("", "@aiops"):
            return prefix + self._help_text()
        return prefix + self._help_text()

    async def _cmd_status(self) -> str:
        agents = await self._agents.list_agents()
        pending = await self._approvals.list_pending()
        lines = ["*AIOps Platform Status*", ""]
        for agent in agents:
            lines.append(f"• *{agent.name}* ({agent.agent_type}) — {agent.status} [{agent.mode}]")
        lines.append(f"\n*{len(pending)}* pending approval(s)")
        return "\n".join(lines)

    async def _cmd_approve(self, task_id: str, user_id: str) -> str:
        try:
            task = await self._approvals.approve(UUID(task_id), approved_by=user_id)
            return f"Approved task `{task_id}` — status: {task.status}"
        except Exception as exc:
            return f"Could not approve: {exc}"

    async def _cmd_reject(self, task_id: str, user_id: str) -> str:
        try:
            task = await self._approvals.reject(
                UUID(task_id), rejected_by=user_id, reason="Rejected via Slack"
            )
            return f"Rejected task `{task_id}` — status: {task.status}"
        except Exception as exc:
            return f"Could not reject: {exc}"

    async def _cmd_deploy(self, text: str) -> str:
        result = await self._session.execute(
            select(Agent).where(Agent.agent_type == "cicd").limit(1)
        )
        agent = result.scalar_one_or_none()
        if not agent:
            return "CI/CD agent not configured. Run seed script first."

        parts = text.split()
        repo = parts[-1] if len(parts) > 1 else "main"
        task = await self._agents.run_task(
            agent,
            {
                "description": f"Analyze CI for {repo}",
                "target": repo,
                "owner": "org",
                "repo": repo.split("/")[-1] if "/" in repo else repo,
            },
            actor_id="slack-bot",
        )
        rec = task.recommendation or {}
        confidence = task.confidence_score or 0
        return (
            f"*CI/CD Recommendation* (confidence: {confidence:.0%})\n"
            f"{rec.get('title', 'Analysis complete')}\n"
            f"Task ID: `{task.id}`"
        )

    def _extract_task_id(self, text: str) -> str | None:
        for token in text.split():
            if len(token) >= 32 and "-" in token:
                return token.strip("<>@")
        return None

    def _help_text(self) -> str:
        return (
            "*AIOps Slack Commands*\n"
            "• `@aiops status` — agent status and pending approvals\n"
            "• `@aiops deploy <repo>` — CI/CD failure analysis\n"
            "• `@aiops approve <task-id>` — approve pending action\n"
            "• `@aiops reject <task-id>` — reject pending action"
        )
