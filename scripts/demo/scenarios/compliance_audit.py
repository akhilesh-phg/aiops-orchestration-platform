"""Compliance audit scenario — GDPR evidence collection, DSR processing, approval."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from ._base import create_approval, publish_event


async def run(session: AsyncSession) -> dict:
    result = await session.execute(select(Agent).where(Agent.agent_type == "compliance"))
    agent = result.scalar_one_or_none()
    if not agent:
        result = await session.execute(select(Agent).limit(1))
        agent = result.scalar_one_or_none()
    aid = agent.id if agent else None

    # Step 1: Audit triggered
    await publish_event(
        session,
        event_type="compliance.audit.started",
        title="Quarterly GDPR compliance audit initiated — scanning 12 services",
        description="Compliance Agent started scheduled Q2 audit. Scope: data retention policies, consent records, encryption-at-rest status, access logs, and DSR response times across all production services.",
        agent_id=aid,
        severity="info",
        resource_type="audit",
        resource_id="GDPR-Q2-2024",
        metadata={"framework": "GDPR", "quarter": "Q2-2024", "services_in_scope": 12},
        seconds_ago=30,
    )

    # Step 2: Evidence collection complete
    await publish_event(
        session,
        event_type="agent.analysis.complete",
        title="Compliance Agent: evidence collection 92% complete — 2 findings",
        description="Collected 847 evidence artifacts across 12 services. Findings: (1) user-service retains deleted user PII for 45 days instead of policy-mandated 30 days, (2) billing-service S3 bucket 'invoices-archive' lacks server-side encryption. 10 of 12 services fully compliant.",
        agent_id=aid,
        severity="warning",
        resource_type="audit",
        resource_id="GDPR-Q2-2024",
        metadata={"evidence_count": 847, "findings": 2, "compliant_services": 10, "total_services": 12},
        seconds_ago=25,
    )

    # Step 3: DSR backlog flagged
    await publish_event(
        session,
        event_type="compliance.dsr.overdue",
        title="3 Data Subject Requests overdue — oldest is 8 days past SLA",
        description="GDPR Article 17 (Right to Erasure) requests: DSR-1041 (8 days overdue), DSR-1043 (5 days overdue), DSR-1047 (2 days overdue). Regulation requires response within 30 days; these were submitted 38, 35, and 32 days ago respectively.",
        agent_id=aid,
        severity="critical",
        resource_type="dsr",
        resource_id="DSR-1041",
        metadata={"overdue_count": 3, "oldest_overdue_days": 8, "dsr_type": "erasure", "regulation": "GDPR Art. 17"},
        seconds_ago=20,
    )

    # Step 4: Remediation plan
    await publish_event(
        session,
        event_type="agent.recommendation",
        title="Compliance Agent recommends: fix retention policy + encrypt S3 + process overdue DSRs",
        description="Proposed remediation: (1) Update user-service data retention from 45d → 30d and purge 15d of excess data, (2) Enable AES-256 SSE on invoices-archive bucket, (3) Process 3 overdue DSR erasure requests immediately. Estimated effort: 2 hours automated + manual DSR review.",
        agent_id=aid,
        severity="warning",
        resource_type="audit",
        resource_id="GDPR-Q2-2024",
        metadata={"remediation_items": 3, "automated_effort_hours": 2, "requires_manual_review": True},
        seconds_ago=15,
    )

    # Step 5: Approval for automated fixes
    if aid:
        await create_approval(
            session,
            agent_id=aid,
            mode="supervised",
            confidence=0.83,
            input_data={
                "trigger": "compliance_audit",
                "framework": "GDPR",
                "findings": [
                    "user-service: PII retention 45d (policy: 30d)",
                    "billing-service: S3 bucket unencrypted",
                    "3 overdue DSR erasure requests (oldest: 8d past SLA)",
                ],
                "regulation_risk": "Potential fine under GDPR Art. 83 for DSR SLA breach",
            },
            recommendation={
                "action": "Fix retention policy, enable S3 encryption, process overdue DSRs",
                "risk_level": "medium",
                "estimated_impact": "Achieves full GDPR compliance, clears DSR backlog, eliminates fine risk",
                "rollback": "Retention policy change is irreversible (data purge); S3 encryption can be toggled; DSR processing is permanent",
                "environment": "production",
            },
        )

    # Step 6: Approval notification
    await publish_event(
        session,
        event_type="approval.requested",
        title="Approval required: GDPR compliance remediation (3 items)",
        description="Compliance Agent requests approval for automated remediation of audit findings. Note: DSR processing involves irreversible data deletion — manual review recommended before approval.",
        agent_id=aid,
        severity="critical",
        resource_type="approval",
        resource_id="pending",
        metadata={"urgency": "high", "requires": "admin+", "irreversible_actions": True},
        seconds_ago=10,
    )

    await session.commit()
    return {"message": "Compliance audit scenario started — 6 events created", "audit_id": "GDPR-Q2-2024"}
