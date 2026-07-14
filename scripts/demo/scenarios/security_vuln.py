"""Security vulnerability scenario — Trivy CVE scan, impact analysis, patching approval."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from ._base import create_approval, publish_event


async def run(session: AsyncSession) -> dict:
    result = await session.execute(select(Agent).where(Agent.agent_type == "security"))
    agent = result.scalar_one_or_none()
    if not agent:
        result = await session.execute(select(Agent).limit(1))
        agent = result.scalar_one_or_none()
    aid = agent.id if agent else None

    # Step 1: Trivy scan result
    await publish_event(
        session,
        event_type="security.vuln.detected",
        title="Trivy scan: CVE-2024-3094 CRITICAL in xz-utils (CVSS 10.0)",
        description="Container image acme/api-gateway:v2.14.1 contains xz-utils 5.6.0 with backdoor vulnerability. Affected layers: 3 of 7. This CVE allows remote code execution via crafted compressed payloads. CISA KEV listed.",
        agent_id=aid,
        severity="critical",
        resource_type="container_image",
        resource_id="acme/api-gateway:v2.14.1",
        metadata={"cve": "CVE-2024-3094", "cvss": 10.0, "package": "xz-utils", "version": "5.6.0", "fix_version": "5.6.1", "kev_listed": True},
        seconds_ago=30,
    )

    # Step 2: Blast radius analysis
    await publish_event(
        session,
        event_type="agent.analysis.complete",
        title="Security Agent: blast radius — 4 production deployments use affected image",
        description="Knowledge graph traversal: xz-utils 5.6.0 → present in base image python:3.12-slim → used by api-gateway, user-service, billing-service, webhook-processor. Total pods at risk: 23 across 3 namespaces. No evidence of active exploitation in last 72h audit logs.",
        agent_id=aid,
        severity="critical",
        resource_type="container_image",
        resource_id="python:3.12-slim",
        metadata={"affected_services": 4, "affected_pods": 23, "namespaces": ["production", "staging", "workers"], "active_exploit": False},
        seconds_ago=25,
    )

    # Step 3: Jira ticket created
    await publish_event(
        session,
        event_type="connector.action",
        title="Jira ticket SEC-847 created — Critical CVE remediation",
        description="Security Agent auto-created Jira issue SEC-847 in project SECURITY with priority P0. Linked to 4 affected service deployments. SLA: 24h for CRITICAL CVE per security policy SP-001.",
        agent_id=aid,
        severity="critical",
        resource_type="jira_issue",
        resource_id="SEC-847",
        metadata={"jira_key": "SEC-847", "priority": "P0", "sla_hours": 24, "policy": "SP-001"},
        seconds_ago=20,
    )

    # Step 4: Recommendation
    await publish_event(
        session,
        event_type="agent.recommendation",
        title="Security Agent recommends: rebuild all 4 images with patched base + rolling deploy",
        description="Proposed remediation: (1) Update base image to python:3.12-slim with xz-utils ≥5.6.1, (2) Rebuild all 4 service images, (3) Rolling deployment to production — zero-downtime via readiness probes, (4) Re-scan to verify fix. ETA: ~35 minutes. Mode: Supervised — requires approval for production deployment.",
        agent_id=aid,
        severity="warning",
        resource_type="deployment",
        resource_id="multi-service-patch",
        metadata={"fix_version": "5.6.1", "services_to_rebuild": 4, "eta_minutes": 35, "strategy": "rolling"},
        seconds_ago=15,
    )

    # Step 5: Approval
    if aid:
        await create_approval(
            session,
            agent_id=aid,
            confidence=0.96,
            input_data={
                "trigger": "trivy_scan",
                "cve": "CVE-2024-3094",
                "cvss": 10.0,
                "affected_services": ["api-gateway", "user-service", "billing-service", "webhook-processor"],
                "affected_pods": 23,
                "active_exploitation": False,
            },
            recommendation={
                "action": "Rebuild 4 images with patched base, rolling deploy to production",
                "risk_level": "medium",
                "estimated_impact": "Eliminates CRITICAL CVE across all services. ~35min rolling deploy, zero downtime.",
                "rollback": "Revert to previous image tags if health checks fail",
                "environment": "production",
            },
        )

    # Step 6: Approval notification
    await publish_event(
        session,
        event_type="approval.requested",
        title="Approval required: deploy patched images for CVE-2024-3094 remediation",
        description="Security Agent requests approval for production rolling deployment of patched images. 24h SLA clock is ticking (22h remaining).",
        agent_id=aid,
        severity="critical",
        resource_type="approval",
        resource_id="pending",
        metadata={"urgency": "critical", "sla_remaining_hours": 22, "requires": "admin+"},
        seconds_ago=10,
    )

    await session.commit()
    return {"message": "Security vulnerability scenario started — 6 events created", "cve": "CVE-2024-3094"}
