"""Cost spike scenario — AWS cost anomaly, FinOps analysis, right-sizing approval."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.models.agent import Agent
from ._base import create_approval, publish_event


async def run(session: AsyncSession) -> dict:
    result = await session.execute(select(Agent).where(Agent.agent_type == "cost"))
    agent = result.scalar_one_or_none()
    # Fallback: try any agent if cost type doesn't exist
    if not agent:
        result = await session.execute(select(Agent).limit(1))
        agent = result.scalar_one_or_none()
    aid = agent.id if agent else None

    # Step 1: Cost anomaly detected
    await publish_event(
        session,
        event_type="cost.anomaly.detected",
        title="AWS Cost Anomaly: daily spend jumped 340% ($2,847 → $12,527)",
        description="AWS Cost Explorer anomaly detection triggered. Account: acme-prod (123456789012). Service breakdown: EC2 +$6,200, RDS +$2,400, data transfer +$1,080.",
        agent_id=aid,
        severity="critical",
        resource_type="cloud_account",
        resource_id="acme-prod-123456789012",
        metadata={"provider": "aws", "previous_daily": 2847, "current_daily": 12527, "increase_pct": 340},
        seconds_ago=30,
    )

    # Step 2: FinOps agent analysis
    await publish_event(
        session,
        event_type="agent.analysis.complete",
        title="FinOps Agent: root cause — 14 oversized EC2 instances launched by auto-scaling",
        description="Analysis: Auto-scaling group 'api-workers-asg' scaled from 3 to 17 instances (m5.2xlarge @ $0.384/hr each). Trigger: CPU threshold 70% hit during load test that was left running. The load test job (k6-loadtest-staging) has been running for 18 hours.",
        agent_id=aid,
        severity="critical",
        resource_type="autoscaling_group",
        resource_id="api-workers-asg",
        metadata={"instance_type": "m5.2xlarge", "count_before": 3, "count_after": 17, "trigger": "load_test_left_running", "hours_running": 18},
        seconds_ago=25,
    )

    # Step 3: Cross-reference with tagging
    await publish_event(
        session,
        event_type="agent.analysis.complete",
        title="FinOps Agent: 8 of 14 new instances missing cost-allocation tags",
        description="Tag compliance check: 8 instances have no 'team' or 'project' tag — launched by ASG template v2 which lacks tag propagation. This also violates FinOps policy FP-003 (all resources must have cost-allocation tags within 1 hour).",
        agent_id=aid,
        severity="warning",
        resource_type="ec2_instance",
        resource_id="api-workers-asg",
        metadata={"untagged_count": 8, "policy_violation": "FP-003", "missing_tags": ["team", "project"]},
        seconds_ago=20,
    )

    # Step 4: Recommendation
    await publish_event(
        session,
        event_type="agent.recommendation",
        title="FinOps Agent recommends: terminate load test + scale down to 5 replicas",
        description="Proposed actions: (1) Stop k6-loadtest-staging job, (2) Scale api-workers-asg from 17 → 5 instances, (3) Apply missing tags to remaining instances, (4) Update ASG launch template with tag propagation. Estimated savings: ~$8,200/day.",
        agent_id=aid,
        severity="warning",
        resource_type="autoscaling_group",
        resource_id="api-workers-asg",
        metadata={"target_replicas": 5, "estimated_daily_savings": 8200, "actions_count": 4},
        seconds_ago=15,
    )

    # Step 5: Approval
    if aid:
        await create_approval(
            session,
            agent_id=aid,
            confidence=0.91,
            input_data={
                "trigger": "cost_anomaly",
                "provider": "aws",
                "daily_spend_increase": "$2,847 → $12,527 (+340%)",
                "root_cause": "Load test left running 18h, ASG scaled to 17 instances",
                "policy_violation": "FP-003 (missing cost-allocation tags)",
            },
            recommendation={
                "action": "Stop load test, scale ASG 17→5, apply missing tags, fix launch template",
                "risk_level": "low",
                "estimated_impact": "Saves ~$8,200/day, restores normal spend levels",
                "rollback": "Re-scale ASG if traffic requires it",
                "environment": "production",
            },
        )

    # Step 6: Approval notification
    await publish_event(
        session,
        event_type="approval.requested",
        title="Approval required: scale down api-workers and stop load test",
        description="FinOps Agent requests approval to terminate the runaway load test and right-size the auto-scaling group. Estimated savings: $8,200/day.",
        agent_id=aid,
        severity="critical",
        resource_type="approval",
        resource_id="pending",
        metadata={"urgency": "high", "requires": "admin+"},
        seconds_ago=10,
    )

    await session.commit()
    return {"message": "Cost spike scenario started — 6 events created", "daily_overspend": "$9,680"}
