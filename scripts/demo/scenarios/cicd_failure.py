"""CI/CD failure scenario — workflow failure, lint diagnosis, supervised approval."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from ._base import create_approval, publish_event


async def run(session: AsyncSession) -> dict:
    result = await session.execute(select(Agent).where(Agent.agent_type == "cicd"))
    agent = result.scalar_one_or_none()
    aid = agent.id if agent else None

    # Step 1: Webhook received
    await publish_event(
        session,
        event_type="connector.webhook",
        title="GitHub webhook received — push to main by demo-dev",
        description="Repository: acme/api-gateway, branch: main, commit: a3f7c21",
        agent_id=aid,
        severity="info",
        resource_type="repository",
        resource_id="acme/api-gateway",
        metadata={"commit": "a3f7c21", "branch": "main", "author": "demo-dev"},
        seconds_ago=25,
    )

    # Step 2: Workflow failure detected
    await publish_event(
        session,
        event_type="cicd.workflow.failed",
        title="GitHub workflow run #7421 failed — lint stage error in handlers.py",
        description="ESLint rule no-unused-vars triggered on line 42. Build aborted at lint stage after 47s.",
        agent_id=aid,
        severity="warning",
        resource_type="workflow_run",
        resource_id="demo-7421",
        metadata={"workflow": "ci.yml", "stage": "lint", "duration_s": 47, "file": "src/handlers.py", "line": 42},
        seconds_ago=20,
    )

    # Step 3: Agent diagnosis
    await publish_event(
        session,
        event_type="agent.analysis.complete",
        title="CI/CD Agent diagnosed lint failure — unused import on handlers.py:42",
        description="Root cause: 'import { Logger } from utils' is imported but never used. Auto-fix available: remove the unused import. Confidence: 0.94.",
        agent_id=aid,
        severity="info",
        resource_type="workflow_run",
        resource_id="demo-7421",
        metadata={"confidence": 0.94, "fix_type": "remove_unused_import", "risk": "low"},
        seconds_ago=15,
    )

    # Step 4: Agent recommendation
    await publish_event(
        session,
        event_type="agent.recommendation",
        title="CI/CD Agent recommends auto-fix: remove unused import and re-run pipeline",
        description="Proposed action: Create PR #312 with the fix, trigger re-run of workflow #7421. Mode: Supervised — requires human approval before execution.",
        agent_id=aid,
        severity="info",
        resource_type="workflow_run",
        resource_id="demo-7421",
        metadata={"proposed_pr": 312, "action": "auto_fix_and_rerun"},
        seconds_ago=10,
    )

    # Step 5: Create approval request
    if aid:
        await create_approval(
            session,
            agent_id=aid,
            confidence=0.94,
            input_data={
                "trigger": "workflow_failure",
                "workflow_run_id": "demo-7421",
                "repository": "acme/api-gateway",
                "failure_stage": "lint",
                "file": "src/handlers.py",
                "line": 42,
                "error": "no-unused-vars: 'Logger' is defined but never used",
            },
            recommendation={
                "action": "Create PR to remove unused import and re-trigger CI",
                "fix": "Remove `import { Logger } from 'utils'` from handlers.py:42",
                "risk_level": "low",
                "estimated_impact": "Unblocks pipeline, no production impact",
                "rollback": "Revert PR if tests fail",
            },
        )

    # Step 6: Approval pending notification
    await publish_event(
        session,
        event_type="approval.requested",
        title="Approval required: CI/CD Agent fix for workflow #7421",
        description="The CI/CD Agent is requesting approval to create a PR fixing the lint error. Review in the Approvals page.",
        agent_id=aid,
        severity="warning",
        resource_type="approval",
        resource_id="pending",
        metadata={"requires": "operator+"},
        seconds_ago=5,
    )

    await session.commit()
    return {"message": "CI failure scenario started — 6 events created", "workflow_run_id": "demo-7421"}
