"""Production incident scenario — Prometheus alert, correlation, PagerDuty, K8s scale approval."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from ._base import create_approval, publish_event


async def run(session: AsyncSession) -> dict:
    result = await session.execute(select(Agent).where(Agent.agent_type == "monitoring"))
    agent = result.scalar_one_or_none()
    aid = agent.id if agent else None

    # Step 1: Alert fires
    await publish_event(
        session,
        event_type="connector.alert",
        title="Prometheus alert: HighCPU on api-gateway (92% for 5m)",
        description="Alert rule: container_cpu_usage > 0.9 for 5 minutes. Namespace: production, pod: api-gateway-7f8b9c-xk2p4.",
        agent_id=aid,
        severity="critical",
        resource_type="pod",
        resource_id="api-gateway-7f8b9c-xk2p4",
        metadata={"alertname": "HighCPU", "cpu_percent": 92, "duration_min": 5, "namespace": "production"},
        seconds_ago=30,
    )

    # Step 2: Agent correlates with knowledge graph
    await publish_event(
        session,
        event_type="agent.analysis.complete",
        title="Monitoring Agent: correlated HighCPU with 3x traffic spike from EU region",
        description="Knowledge graph traversal: api-gateway → depends_on → user-service → receives_traffic_from → EU-loadbalancer. EU traffic up 312% in last 15 minutes (likely marketing campaign launch). Memory pressure building — OOM kill predicted within 20 minutes.",
        agent_id=aid,
        severity="critical",
        resource_type="service",
        resource_id="api-gateway",
        metadata={"traffic_increase_pct": 312, "source_region": "EU", "oom_eta_min": 20, "kg_hops": 3},
        seconds_ago=25,
    )

    # Step 3: PagerDuty incident created
    await publish_event(
        session,
        event_type="connector.action",
        title="PagerDuty incident PD-DEMO-001 created — on-call notified",
        description="Incident assigned to on-call engineer. Severity: P1. Summary includes agent's root cause analysis and recommended action.",
        agent_id=aid,
        severity="critical",
        resource_type="incident",
        resource_id="PD-DEMO-001",
        metadata={"pagerduty_id": "PD-DEMO-001", "severity": "P1", "oncall": "demo-engineer"},
        seconds_ago=20,
    )

    # Step 4: Agent recommendation
    await publish_event(
        session,
        event_type="agent.recommendation",
        title="Monitoring Agent recommends: scale api-gateway from 3 → 6 replicas",
        description="Based on traffic pattern analysis, scaling to 6 replicas will reduce CPU to ~46% and prevent OOM. Estimated cost impact: +$12.40/hour. Mode: Supervised — requires approval for production scaling.",
        agent_id=aid,
        severity="warning",
        resource_type="deployment",
        resource_id="api-gateway",
        metadata={"current_replicas": 3, "target_replicas": 6, "estimated_cpu_after": 46, "cost_delta_hr": 12.40},
        seconds_ago=15,
    )

    # Step 5: Create approval
    if aid:
        await create_approval(
            session,
            agent_id=aid,
            confidence=0.87,
            input_data={
                "trigger": "prometheus_alert",
                "alert": "HighCPU",
                "pod": "api-gateway-7f8b9c-xk2p4",
                "cpu_percent": 92,
                "root_cause": "312% EU traffic spike, OOM predicted in 20min",
            },
            recommendation={
                "action": "Scale api-gateway deployment from 3 to 6 replicas",
                "risk_level": "medium",
                "estimated_impact": "CPU drops to ~46%, prevents OOM. Cost: +$12.40/hr",
                "rollback": "kubectl scale deployment api-gateway --replicas=3",
                "environment": "production",
            },
        )

    # Step 6: Approval pending
    await publish_event(
        session,
        event_type="approval.requested",
        title="Approval required: scale api-gateway to 6 replicas in production",
        description="Monitoring Agent is requesting approval for a production scaling action. Time-sensitive: OOM predicted in ~15 minutes.",
        agent_id=aid,
        severity="critical",
        resource_type="approval",
        resource_id="pending",
        metadata={"urgency": "high", "requires": "admin+"},
        seconds_ago=10,
    )

    await session.commit()
    return {"message": "Production incident scenario started — 6 events created", "incident_id": "PD-DEMO-001"}
