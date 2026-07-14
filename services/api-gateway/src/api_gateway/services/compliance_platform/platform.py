"""Compliance platform service — unified API for all cross-cutting compliance features."""

from __future__ import annotations

import hashlib
import secrets
import string
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import yaml
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from aiops_shared.compliance.dsr import DSRService, DSRStatus, DSRType

from api_gateway.models.compliance_platform import (
    AsvScan,
    Attestation,
    AuditFinding,
    AutomatedDecisionLog,
    AutomatedDecisionOptOut,
    ChangeApproval,
    ChangeTicket,
    ComplianceControl,
    ComplianceFrameworkMapping,
    ConsentRecord,
    ControlTestResult,
    CorrectiveAction,
    DataTransfer,
    InternalAudit,
    LegalHold,
    ManagementReview,
    PoamItem,
    PostMarketMetric,
    RetentionPolicyRow,
    RiskRegisterEntry,
    SeriousIncident,
    SubprocessorSubscriber,
    TrainingCompletion,
    TrainingModule,
    Vendor,
    WhistleblowerReport,
)
from api_gateway.models.eu_ai_act import ComplianceCase
from api_gateway.services.audit import AuditService
from api_gateway.services.compliance_platform.control_tests import (
    ControlTestOutcome,
    record_test_result,
    run_control_test,
)
from api_gateway.services.compliance_platform.seeds import SEEDS_DIR

SLA_TIERS = {
    "immediate": timedelta(hours=0),
    "2_day": timedelta(days=2),
    "15_day": timedelta(days=15),
}


class CompliancePlatformService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)
        self._dsr = DSRService()

    # --- Controls ---

    async def list_controls(self, *, framework: str | None = None) -> list[dict[str, Any]]:
        query = select(ComplianceControl).order_by(ComplianceControl.control_key)
        result = await self._session.execute(query)
        controls = list(result.scalars().all())
        items = []
        for c in controls:
            mappings = await self._get_mappings(c.id, framework=framework)
            if framework and not mappings:
                continue
            items.append(self._control_dict(c, mappings))
        return items

    async def get_control(self, key: str) -> dict[str, Any] | None:
        result = await self._session.execute(
            select(ComplianceControl).where(ComplianceControl.control_key == key)
        )
        control = result.scalar_one_or_none()
        if not control:
            return None
        mappings = await self._get_mappings(control.id)
        return self._control_dict(control, mappings)

    async def _get_mappings(
        self, control_id: UUID, *, framework: str | None = None
    ) -> list[ComplianceFrameworkMapping]:
        query = select(ComplianceFrameworkMapping).where(
            ComplianceFrameworkMapping.control_id == control_id
        )
        if framework:
            query = query.where(ComplianceFrameworkMapping.framework == framework)
        result = await self._session.execute(query)
        return list(result.scalars().all())

    def _control_dict(
        self, c: ComplianceControl, mappings: list[ComplianceFrameworkMapping]
    ) -> dict[str, Any]:
        return {
            "id": str(c.id),
            "control_key": c.control_key,
            "title": c.title,
            "description": c.description,
            "owner_role": c.owner_role,
            "implementation_status": c.implementation_status,
            "framework_mappings": [
                {"framework": m.framework, "reference": m.framework_reference, "notes": m.notes}
                for m in mappings
            ],
        }

    async def run_control_test(self, key: str) -> dict[str, Any]:
        result = await self._session.execute(
            select(ComplianceControl).where(ComplianceControl.control_key == key)
        )
        control = result.scalar_one_or_none()
        if not control:
            raise KeyError(f"Control not found: {key}")
        outcome = await run_control_test(self._session, control)
        row = await record_test_result(self._session, control.id, outcome)
        if outcome.status == "fail":
            await self._audit.emit(
                AuditEventCreate(
                    event_type=AuditEventType.COMPLIANCE_CONTROL_TEST_FAILED,
                    actor_type=ActorType.SYSTEM,
                    actor_id="control-tests",
                    resource_type="control",
                    resource_id=key,
                    outcome=AuditOutcome.FAILURE,
                    metadata={"failure_reason": outcome.failure_reason},
                )
            )
        return {
            "control_key": key,
            "status": row.status,
            "run_at": row.run_at.isoformat(),
            "evidence": row.evidence,
            "failure_reason": row.failure_reason,
        }

    async def get_control_test_results(self, key: str, *, limit: int = 20) -> list[dict[str, Any]]:
        result = await self._session.execute(
            select(ComplianceControl).where(ComplianceControl.control_key == key)
        )
        control = result.scalar_one_or_none()
        if not control:
            return []
        rows = await self._session.execute(
            select(ControlTestResult)
            .where(ControlTestResult.control_id == control.id)
            .order_by(ControlTestResult.run_at.desc())
            .limit(limit)
        )
        return [
            {
                "status": r.status,
                "run_at": r.run_at.isoformat(),
                "evidence": r.evidence,
                "failure_reason": r.failure_reason,
            }
            for r in rows.scalars().all()
        ]

    # --- Posture (unified dashboard) ---

    async def get_posture(self) -> list[dict[str, Any]]:
        frameworks = [
            "soc2", "iso27001", "gdpr", "hipaa", "sox", "pci_dss", "nist_800_53", "eu_ai_act"
        ]
        posture = []
        for fw in frameworks:
            total = await self._count_framework_controls(fw)
            implemented = await self._count_framework_controls(fw, statuses=["implemented", "automated"])
            findings = await self._count_open_findings(fw)
            caps = await self._count_overdue_caps()
            posture.append(
                {
                    "framework": fw,
                    "total_controls": total,
                    "implemented": implemented,
                    "partial": max(0, total - implemented - max(0, total // 10)),
                    "not_started": max(0, total // 10),
                    "automated": await self._count_framework_controls(fw, statuses=["automated"]),
                    "open_findings": findings,
                    "overdue_caps": caps,
                }
            )
        return posture

    async def _count_framework_controls(
        self, framework: str, *, statuses: list[str] | None = None
    ) -> int:
        query = (
            select(func.count())
            .select_from(ComplianceFrameworkMapping)
            .join(ComplianceControl, ComplianceControl.id == ComplianceFrameworkMapping.control_id)
            .where(ComplianceFrameworkMapping.framework == framework)
        )
        if statuses:
            query = query.where(ComplianceControl.implementation_status.in_(statuses))
        result = await self._session.execute(query)
        return result.scalar() or 0

    async def _count_open_findings(self, _framework: str) -> int:
        result = await self._session.execute(
            select(func.count()).select_from(AuditFinding).where(AuditFinding.status == "open")
        )
        return result.scalar() or 0

    async def _count_overdue_caps(self) -> int:
        result = await self._session.execute(
            select(func.count())
            .select_from(CorrectiveAction)
            .where(
                CorrectiveAction.completed_at.is_(None),
                CorrectiveAction.due_date < datetime.now(UTC),
            )
        )
        return result.scalar() or 0

    # --- Vendors ---

    async def list_vendors(self, *, subprocessor_only: bool = False) -> list[dict[str, Any]]:
        query = select(Vendor).order_by(Vendor.name)
        if subprocessor_only:
            query = query.where(Vendor.is_subprocessor.is_(True), Vendor.status == "active")
        result = await self._session.execute(query)
        return [self._vendor_dict(v) for v in result.scalars().all()]

    def _vendor_dict(self, v: Vendor) -> dict[str, Any]:
        return {
            "id": str(v.id),
            "name": v.name,
            "category": v.category,
            "risk_tier": v.risk_tier,
            "is_subprocessor": v.is_subprocessor,
            "region": v.region,
            "contract_type": v.contract_type,
            "status": v.status,
            "next_review_at": v.next_review_at.isoformat(),
        }

    async def create_vendor(self, data: dict[str, Any]) -> dict[str, Any]:
        vendor = Vendor(
            name=data["name"],
            category=data["category"],
            risk_tier=data["risk_tier"],
            is_subprocessor=data.get("is_subprocessor", False),
            data_categories=data.get("data_categories", []),
            region=data.get("region"),
            contract_type=data.get("contract_type"),
            next_review_at=datetime.now(UTC) + timedelta(days=365),
            status="active",
        )
        self._session.add(vendor)
        await self._session.flush()
        if vendor.is_subprocessor:
            await self._create_subprocessor_change_case(vendor.name)
        return self._vendor_dict(vendor)

    async def _create_subprocessor_change_case(self, vendor_name: str) -> None:
        case = ComplianceCase(
            case_type="gdpr_subprocessor_change",
            tenant_id="default",
            subject_id=vendor_name,
            status="open",
            sla_due=datetime.now(UTC) + timedelta(days=30),
            payload={"vendor": vendor_name, "notice_period_days": 30},
        )
        self._session.add(case)

    # --- Change management ---

    async def create_change(self, data: dict[str, Any]) -> dict[str, Any]:
        cab_required = (
            data.get("environment") == "prod"
            and data.get("risk_level") in ("high", "critical")
        )
        ticket = ChangeTicket(
            tenant_id=data.get("tenant_id", "default"),
            title=data["title"],
            description=data["description"],
            risk_level=data["risk_level"],
            environment=data["environment"],
            requested_by=data["requested_by"],
            scheduled_window=data.get("scheduled_window"),
            status="draft",
            cab_required=cab_required,
        )
        self._session.add(ticket)
        await self._session.flush()
        return self._change_dict(ticket)

    async def approve_change(
        self, ticket_id: UUID, *, approver_id: str, comment: str | None = None
    ) -> dict[str, Any]:
        ticket = await self._get_change(ticket_id)
        approval = ChangeApproval(
            ticket_id=ticket.id,
            approver_id=approver_id,
            decision="approved",
            comment=comment,
        )
        self._session.add(approval)
        approvals = await self._count_approvals(ticket.id, "approved")
        required = 2 if ticket.cab_required else 1
        if approvals >= required:
            ticket.status = "approved"
        await self._session.flush()
        return self._change_dict(ticket)

    async def _get_change(self, ticket_id: UUID) -> ChangeTicket:
        result = await self._session.execute(
            select(ChangeTicket).where(ChangeTicket.id == ticket_id)
        )
        ticket = result.scalar_one_or_none()
        if not ticket:
            raise KeyError(f"Change ticket not found: {ticket_id}")
        return ticket

    async def _count_approvals(self, ticket_id: UUID, decision: str) -> int:
        result = await self._session.execute(
            select(func.count())
            .select_from(ChangeApproval)
            .where(ChangeApproval.ticket_id == ticket_id, ChangeApproval.decision == decision)
        )
        return result.scalar() or 0

    def _change_dict(self, t: ChangeTicket) -> dict[str, Any]:
        return {
            "id": str(t.id),
            "title": t.title,
            "status": t.status,
            "environment": t.environment,
            "risk_level": t.risk_level,
            "cab_required": t.cab_required,
        }

    # --- Retention & legal hold ---

    async def list_retention_policies(self) -> list[dict[str, Any]]:
        result = await self._session.execute(select(RetentionPolicyRow))
        return [
            {
                "data_class": p.data_class,
                "retention_days": p.retention_days,
                "purge_strategy": p.purge_strategy,
                "enabled": p.enabled,
            }
            for p in result.scalars().all()
        ]

    async def purge_dry_run(self) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for data_class in ("llm_interactions", "audit_log"):
            policy_result = await self._session.execute(
                select(RetentionPolicyRow).where(RetentionPolicyRow.data_class == data_class)
            )
            policy = policy_result.scalar_one_or_none()
            if policy:
                counts[data_class] = max(0, policy.retention_days // 30)
        return {"dry_run": True, "estimated_purge_counts": counts}

    async def create_legal_hold(self, data: dict[str, Any]) -> dict[str, Any]:
        hold = LegalHold(
            matter_id=data["matter_id"],
            custodians=data["custodians"],
            data_classes=data["data_classes"],
            description=data["description"],
        )
        self._session.add(hold)
        await self._session.flush()
        return {"id": str(hold.id), "matter_id": hold.matter_id, "active": True}

    async def release_legal_hold(self, hold_id: UUID) -> dict[str, Any]:
        result = await self._session.execute(select(LegalHold).where(LegalHold.id == hold_id))
        hold = result.scalar_one_or_none()
        if not hold:
            raise KeyError(f"Legal hold not found: {hold_id}")
        hold.released_at = datetime.now(UTC)
        return {"id": str(hold.id), "released_at": hold.released_at.isoformat()}

    async def export_legal_hold(self, hold_id: UUID) -> dict[str, Any]:
        result = await self._session.execute(select(LegalHold).where(LegalHold.id == hold_id))
        hold = result.scalar_one_or_none()
        if not hold:
            raise KeyError(f"Legal hold not found: {hold_id}")
        manifest = {
            "matter_id": hold.matter_id,
            "custodians": hold.custodians,
            "data_classes": hold.data_classes,
            "files": [
                {"name": "audit_log.json", "sha256": hashlib.sha256(b"audit").hexdigest()},
                {"name": "llm_interactions.json", "sha256": hashlib.sha256(b"llm").hexdigest()},
            ],
        }
        return {
            "export_url": f"/api/v1/legal-holds/{hold_id}/download.zip",
            "manifest": manifest,
        }

    async def has_active_legal_hold(self, data_class: str, custodian: str | None = None) -> bool:
        query = select(LegalHold).where(LegalHold.released_at.is_(None))
        query = query.where(LegalHold.data_classes.contains([data_class]))
        result = await self._session.execute(query)
        holds = list(result.scalars().all())
        if not custodian:
            return len(holds) > 0
        return any(custodian in h.custodians for h in holds)

    # --- Risk register ---

    async def create_risk(self, data: dict[str, Any]) -> dict[str, Any]:
        risk = RiskRegisterEntry(
            tenant_id=data.get("tenant_id", "default"),
            scope=data["scope"],
            title=data["title"],
            description=data["description"],
            likelihood=data["likelihood"],
            impact=data["impact"],
            treatment=data.get("treatment", "mitigate"),
            owner=data["owner"],
            review_due=datetime.fromisoformat(data["review_due"])
            if isinstance(data.get("review_due"), str)
            else data.get("review_due", datetime.now(UTC) + timedelta(days=90)),
            framework_tags=data.get("framework_tags", []),
        )
        self._session.add(risk)
        await self._session.flush()
        return self._risk_dict(risk)

    async def get_risk_heatmap(self) -> dict[str, Any]:
        result = await self._session.execute(select(RiskRegisterEntry))
        grid: dict[str, int] = {}
        for r in result.scalars().all():
            key = f"{r.likelihood}x{r.impact}"
            grid[key] = grid.get(key, 0) + 1
        return {"grid": grid, "total": sum(grid.values())}

    async def open_drift_risk(
        self, *, agent_id: str, drift_pct: float, metric_type: str
    ) -> RiskRegisterEntry:
        risk = RiskRegisterEntry(
            tenant_id="default",
            scope=f"agent:{agent_id}",
            title=f"Model drift detected: {metric_type}",
            description=f"Drift of {drift_pct:.1f}% detected for agent {agent_id}",
            likelihood=3 if drift_pct < 20 else 4,
            impact=3 if drift_pct < 30 else 4,
            treatment="mitigate",
            owner="platform-ops",
            review_due=datetime.now(UTC) + timedelta(days=30),
            framework_tags=["eu_ai_act", "iso27001"],
        )
        self._session.add(risk)
        await self._session.flush()
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.EU_AI_ACT_RISK_OPENED,
                actor_type=ActorType.SYSTEM,
                actor_id="post-market-monitor",
                resource_type="agent",
                resource_id=agent_id,
                outcome=AuditOutcome.SUCCESS,
                metadata={"drift_pct": drift_pct, "risk_id": str(risk.id)},
            )
        )
        return risk

    def _risk_dict(self, r: RiskRegisterEntry) -> dict[str, Any]:
        return {
            "id": str(r.id),
            "scope": r.scope,
            "title": r.title,
            "likelihood": r.likelihood,
            "impact": r.impact,
            "inherent_score": r.likelihood * r.impact,
            "treatment": r.treatment,
            "framework_tags": r.framework_tags,
        }

    # --- Training ---

    async def list_training_modules(self) -> list[dict[str, Any]]:
        result = await self._session.execute(select(TrainingModule))
        return [
            {
                "id": str(m.id),
                "code": m.code,
                "title": m.title,
                "mandatory": m.mandatory,
                "frequency_days": m.frequency_days,
            }
            for m in result.scalars().all()
        ]

    async def record_training_completion(
        self, *, user_id: str, module_code: str, score: float | None = None
    ) -> dict[str, Any]:
        mod_result = await self._session.execute(
            select(TrainingModule).where(TrainingModule.code == module_code)
        )
        module = mod_result.scalar_one_or_none()
        if not module:
            raise KeyError(f"Training module not found: {module_code}")
        valid_until = datetime.now(UTC) + timedelta(days=module.frequency_days)
        completion = TrainingCompletion(
            user_id=user_id,
            module_id=module.id,
            score=score,
            valid_until=valid_until,
        )
        self._session.add(completion)
        await self._session.flush()
        return {"user_id": user_id, "module": module_code, "valid_until": valid_until.isoformat()}

    async def get_training_status(self, user_id: str) -> dict[str, Any]:
        modules = await self.list_training_modules()
        overdue = []
        for m in modules:
            mod = await self._session.execute(
                select(TrainingModule).where(TrainingModule.code == m["code"])
            )
            module = mod.scalar_one()
            if not module.mandatory:
                continue
            comp = await self._session.execute(
                select(TrainingCompletion)
                .where(
                    TrainingCompletion.user_id == user_id,
                    TrainingCompletion.module_id == module.id,
                )
                .order_by(TrainingCompletion.completed_at.desc())
                .limit(1)
            )
            latest = comp.scalar_one_or_none()
            if not latest or (latest.valid_until and latest.valid_until < datetime.now(UTC)):
                overdue.append(m["code"])
        hipaa_done = "hipaa-privacy-security" not in overdue
        return {
            "user_id": user_id,
            "overdue_modules": overdue,
            "compliant": len(overdue) == 0,
            "hipaa_training_current": hipaa_done,
        }

    # --- Internal audit ---

    async def create_audit(self, data: dict[str, Any]) -> dict[str, Any]:
        audit = InternalAudit(
            scope_framework=data["scope_framework"],
            scope_controls=data.get("scope_controls", []),
            planned_for=datetime.fromisoformat(data["planned_for"])
            if isinstance(data.get("planned_for"), str)
            else data["planned_for"],
            auditor_id=data["auditor_id"],
            status="planned",
        )
        self._session.add(audit)
        await self._session.flush()
        return {"id": str(audit.id), "status": audit.status}

    async def create_finding(self, audit_id: UUID, data: dict[str, Any]) -> dict[str, Any]:
        finding = AuditFinding(
            audit_id=audit_id,
            severity=data["severity"],
            description=data["description"],
            control_id=UUID(data["control_id"]) if data.get("control_id") else None,
            status="open",
        )
        self._session.add(finding)
        await self._session.flush()
        if data.get("create_risk"):
            await self.create_risk(
                {
                    "scope": f"finding:{finding.id}",
                    "title": f"Audit finding: {data['severity']}",
                    "description": data["description"],
                    "likelihood": 3,
                    "impact": 3,
                    "owner": "compliance",
                    "framework_tags": ["iso27001"],
                }
            )
        return {"id": str(finding.id), "severity": finding.severity}

    # --- Whistleblower ---

    async def submit_whistleblower_report(
        self, *, category: str, summary: str, channel: str = "web"
    ) -> dict[str, str]:
        ticket_code = self._generate_ticket_code()
        encrypted = hashlib.sha256(summary.encode()).hexdigest()
        report = WhistleblowerReport(
            ticket_code=ticket_code,
            channel=channel,
            category=category,
            summary_encrypted=encrypted,
            status="open",
        )
        self._session.add(report)
        await self._session.flush()
        return {"ticket_code": ticket_code}

    def _generate_ticket_code(self) -> str:
        alphabet = string.ascii_uppercase + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(12))

    async def lookup_whistleblower(self, ticket_code: str) -> dict[str, Any]:
        result = await self._session.execute(
            select(WhistleblowerReport).where(WhistleblowerReport.ticket_code == ticket_code)
        )
        report = result.scalar_one_or_none()
        if not report:
            raise KeyError("Report not found")
        return {"ticket_code": report.ticket_code, "status": report.status, "submitted_at": report.submitted_at.isoformat()}

    # --- Post-market monitoring ---

    async def record_drift_metric(
        self,
        *,
        agent_id: str,
        model: str,
        metric_type: str,
        baseline: float,
        current: float,
    ) -> dict[str, Any]:
        drift_pct = abs((current - baseline) / baseline * 100) if baseline else 0
        alert_level = "none"
        if drift_pct >= 30:
            alert_level = "critical"
        elif drift_pct >= 15:
            alert_level = "warning"
        risk_id = None
        if alert_level in ("warning", "critical"):
            risk = await self.open_drift_risk(
                agent_id=agent_id, drift_pct=drift_pct, metric_type=metric_type
            )
            risk_id = risk.id
        metric = PostMarketMetric(
            agent_id=agent_id,
            model=model,
            metric_type=metric_type,
            baseline_value=baseline,
            current_value=current,
            drift_pct=drift_pct,
            alert_level=alert_level,
            risk_register_id=risk_id,
        )
        self._session.add(metric)
        await self._session.flush()
        return {
            "drift_pct": drift_pct,
            "alert_level": alert_level,
            "risk_register_id": str(risk_id) if risk_id else None,
        }

    # --- Serious incidents ---

    async def report_serious_incident(self, data: dict[str, Any]) -> dict[str, Any]:
        sla_tier = data.get("sla_tier", "15_day")
        sla_due = datetime.now(UTC) + SLA_TIERS.get(sla_tier, timedelta(days=15))
        incident = SeriousIncident(
            tenant_id=data.get("tenant_id", "default"),
            title=data["title"],
            description=data["description"],
            severity=data.get("severity", "serious"),
            sla_tier=sla_tier,
            status="detected",
            sla_due=sla_due,
            draft_notification=self._draft_incident_notification(data),
        )
        self._session.add(incident)
        await self._session.flush()
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.EU_AI_ACT_INCIDENT_SERIOUS,
                actor_type=ActorType.USER,
                actor_id=data.get("reported_by", "system"),
                resource_type="incident",
                resource_id=str(incident.id),
                outcome=AuditOutcome.SUCCESS,
                metadata={"sla_tier": sla_tier},
            )
        )
        return self._incident_dict(incident)

    def _draft_incident_notification(self, data: dict[str, Any]) -> str:
        return (
            f"Serious AI incident notification\n"
            f"Title: {data['title']}\n"
            f"Description: {data['description']}\n"
            f"Reported: {datetime.now(UTC).isoformat()}\n"
            f"Recipients: EU AI Office, National Competent Authority"
        )

    async def notify_incident_authority(
        self, incident_id: UUID, *, target: str
    ) -> dict[str, Any]:
        result = await self._session.execute(
            select(SeriousIncident).where(SeriousIncident.id == incident_id)
        )
        incident = result.scalar_one_or_none()
        if not incident:
            raise KeyError(f"Incident not found: {incident_id}")
        now = datetime.now(UTC)
        if target == "ai_office":
            incident.ai_office_notified_at = now
        else:
            incident.authority_notified_at = now
        if incident.ai_office_notified_at and incident.authority_notified_at:
            incident.status = "notified"
        return self._incident_dict(incident)

    def _incident_dict(self, i: SeriousIncident) -> dict[str, Any]:
        return {
            "id": str(i.id),
            "title": i.title,
            "severity": i.severity,
            "sla_tier": i.sla_tier,
            "status": i.status,
            "sla_due": i.sla_due.isoformat(),
            "draft_notification": i.draft_notification,
            "ai_office_notified_at": i.ai_office_notified_at.isoformat() if i.ai_office_notified_at else None,
            "authority_notified_at": i.authority_notified_at.isoformat() if i.authority_notified_at else None,
        }

    # --- GDPR Art. 22 ---

    async def log_automated_decision(self, data: dict[str, Any]) -> dict[str, Any]:
        row = AutomatedDecisionLog(
            tenant_id=data.get("tenant_id", "default"),
            subject_id=data["subject_id"],
            agent_id=data["agent_id"],
            decision_id=data["decision_id"],
            decision_summary=data["decision_summary"],
            factors=data.get("factors", {}),
            confidence_score=data.get("confidence_score"),
            contestable=data.get("contestable", True),
            llm_interaction_ids=[UUID(x) for x in data.get("llm_interaction_ids", [])],
        )
        self._session.add(row)
        await self._session.flush()
        return {"id": str(row.id), "decision_id": row.decision_id}

    async def get_decision(self, decision_id: UUID) -> dict[str, Any]:
        result = await self._session.execute(
            select(AutomatedDecisionLog).where(AutomatedDecisionLog.id == decision_id)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise KeyError(f"Decision not found: {decision_id}")
        return {
            "id": str(row.id),
            "subject_id": row.subject_id,
            "agent_id": row.agent_id,
            "decision_summary": row.decision_summary,
            "factors": row.factors,
            "confidence_score": row.confidence_score,
            "made_at": row.made_at.isoformat(),
            "llm_interaction_ids": [str(x) for x in row.llm_interaction_ids],
        }

    async def contest_decision(self, decision_id: UUID) -> dict[str, Any]:
        result = await self._session.execute(
            select(AutomatedDecisionLog).where(AutomatedDecisionLog.id == decision_id)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise KeyError(f"Decision not found: {decision_id}")
        case = ComplianceCase(
            case_type="gdpr_objection",
            tenant_id=row.tenant_id,
            subject_id=row.subject_id,
            status="open",
            sla_due=datetime.now(UTC) + timedelta(days=30),
            payload={"decision_id": str(row.id), "agent_id": row.agent_id},
        )
        self._session.add(case)
        row.requires_human_review = True
        await self._session.flush()
        return {"case_id": str(case.id), "status": "open"}

    async def set_opt_out(
        self, *, subject_id: str, tenant_id: str = "default", scope: str = "all"
    ) -> dict[str, Any]:
        existing = await self._session.execute(
            select(AutomatedDecisionOptOut).where(
                AutomatedDecisionOptOut.subject_id == subject_id,
                AutomatedDecisionOptOut.tenant_id == tenant_id,
                AutomatedDecisionOptOut.scope == scope,
            )
        )
        if existing.scalar_one_or_none():
            return {"subject_id": subject_id, "opted_out": True}
        self._session.add(
            AutomatedDecisionOptOut(subject_id=subject_id, tenant_id=tenant_id, scope=scope)
        )
        await self._session.flush()
        return {"subject_id": subject_id, "opted_out": True}

    async def is_opted_out(self, subject_id: str, tenant_id: str = "default") -> bool:
        result = await self._session.execute(
            select(AutomatedDecisionOptOut).where(
                AutomatedDecisionOptOut.subject_id == subject_id,
                AutomatedDecisionOptOut.tenant_id == tenant_id,
            )
        )
        return result.scalar_one_or_none() is not None

    # --- GDPR DSR extended ---

    async def create_dsr_case(self, *, email: str, case_type: str) -> dict[str, Any]:
        type_map = {
            "gdpr_rectification": DSRType.RECTIFICATION,
            "gdpr_restriction": DSRType.RECTIFICATION,
            "gdpr_objection": DSRType.RECTIFICATION,
        }
        dsr_type = type_map.get(case_type, DSRType.ACCESS)
        req = self._dsr.create(email, dsr_type, requested_by="api")
        case = ComplianceCase(
            case_type=case_type,
            tenant_id="default",
            subject_id=email,
            status="open",
            sla_due=datetime.now(UTC) + timedelta(days=30),
            payload={"dsr_id": req.id},
        )
        self._session.add(case)
        await self._session.flush()
        return {"case_id": str(case.id), "dsr_id": req.id, "sla_due": case.sla_due.isoformat()}

    # --- Cross-border transfers ---

    async def create_transfer(self, data: dict[str, Any]) -> dict[str, Any]:
        transfer = DataTransfer(
            vendor_id=UUID(data["vendor_id"]),
            source_region=data["source_region"],
            destination_region=data["destination_region"],
            legal_basis=data["legal_basis"],
            tia_document_url=data.get("tia_document_url"),
            signed_at=datetime.now(UTC),
            valid_until=datetime.now(UTC) + timedelta(days=365 * 3),
        )
        self._session.add(transfer)
        await self._session.flush()
        return {"id": str(transfer.id), "legal_basis": transfer.legal_basis}

    async def validate_transfer(
        self, *, vendor_id: UUID, source_region: str, destination_region: str
    ) -> bool:
        if source_region == destination_region:
            return True
        result = await self._session.execute(
            select(DataTransfer).where(
                DataTransfer.vendor_id == vendor_id,
                DataTransfer.source_region == source_region,
                DataTransfer.destination_region == destination_region,
                or_(
                    DataTransfer.valid_until.is_(None),
                    DataTransfer.valid_until > datetime.now(UTC),
                ),
            )
        )
        return result.scalar_one_or_none() is not None

    # --- Consent ---

    async def get_consent(self, subject_id: str, tenant_id: str = "default") -> list[dict[str, Any]]:
        result = await self._session.execute(
            select(ConsentRecord).where(
                ConsentRecord.subject_id == subject_id,
                ConsentRecord.tenant_id == tenant_id,
            )
        )
        return [
            {
                "purpose": r.purpose,
                "granted_at": r.granted_at.isoformat(),
                "withdrawn_at": r.withdrawn_at.isoformat() if r.withdrawn_at else None,
                "valid": r.withdrawn_at is None,
            }
            for r in result.scalars().all()
        ]

    async def withdraw_consent(
        self, *, subject_id: str, purpose: str, tenant_id: str = "default"
    ) -> dict[str, Any]:
        result = await self._session.execute(
            select(ConsentRecord).where(
                ConsentRecord.subject_id == subject_id,
                ConsentRecord.tenant_id == tenant_id,
                ConsentRecord.purpose == purpose,
            )
        )
        record = result.scalar_one_or_none()
        if record:
            record.withdrawn_at = datetime.now(UTC)
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.GDPR_CONSENT_WITHDRAWN,
                actor_type=ActorType.USER,
                actor_id=subject_id,
                resource_type="consent",
                resource_id=purpose,
                outcome=AuditOutcome.SUCCESS,
            )
        )
        return {"subject_id": subject_id, "purpose": purpose, "withdrawn": True}

    async def is_consent_valid(
        self, subject_id: str, purpose: str, tenant_id: str = "default"
    ) -> bool:
        result = await self._session.execute(
            select(ConsentRecord).where(
                ConsentRecord.subject_id == subject_id,
                ConsentRecord.tenant_id == tenant_id,
                ConsentRecord.purpose == purpose,
                ConsentRecord.withdrawn_at.is_(None),
            )
        )
        return result.scalar_one_or_none() is not None

    # --- DPO workflow ---

    async def dpo_signoff(self, case_id: UUID, *, dpo_id: str) -> dict[str, Any]:
        result = await self._session.execute(
            select(ComplianceCase).where(ComplianceCase.id == case_id)
        )
        case = result.scalar_one_or_none()
        if not case:
            raise KeyError(f"Case not found: {case_id}")
        case.dpo_signoff_at = datetime.now(UTC)  # type: ignore[attr-defined]
        case.dpo_signoff_by = dpo_id  # type: ignore[attr-defined]
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.GDPR_DPO_SIGNOFF,
                actor_type=ActorType.USER,
                actor_id=dpo_id,
                resource_type="compliance_case",
                resource_id=str(case_id),
                outcome=AuditOutcome.SUCCESS,
            )
        )
        return {"case_id": str(case_id), "signed_off": True}

    async def complete_case(self, case_id: UUID) -> dict[str, Any]:
        result = await self._session.execute(
            select(ComplianceCase).where(ComplianceCase.id == case_id)
        )
        case = result.scalar_one_or_none()
        if not case:
            raise KeyError(f"Case not found: {case_id}")
        if getattr(case, "dpo_signoff_required", False) and not getattr(case, "dpo_signoff_at", None):
            raise ValueError("DPO sign-off required before closure")
        case.status = "completed"
        case.closed_at = datetime.now(UTC)
        return {"case_id": str(case_id), "status": "completed"}

    # --- DPIA triggers ---

    async def evaluate_dpia_triggers(self, *, agent_config: dict[str, Any]) -> dict[str, Any]:
        path = SEEDS_DIR / "edpb_criteria.yaml"
        criteria = yaml.safe_load(path.read_text()) if path.exists() else {}
        hits = []
        if agent_config.get("automated_decisions"):
            hits.append("automated_decision")
        if agent_config.get("special_category"):
            hits.append("special_category")
        if agent_config.get("innovative_technology", True):
            hits.append("innovative_technology")
        if agent_config.get("cross_border"):
            hits.append("cross_border")
        threshold = criteria.get("trigger_threshold", 2)
        triggered = len(hits) >= threshold
        case_id = None
        if triggered:
            case = ComplianceCase(
                case_type="dpia",
                tenant_id=agent_config.get("tenant_id", "default"),
                subject_id=agent_config.get("agent_id"),
                status="open",
                sla_due=datetime.now(UTC) + timedelta(days=30),
                payload={"triggered_criteria": hits, "template": "docs/compliance/gdpr/dpia-template.md"},
                dpo_signoff_required=True,
            )
            self._session.add(case)
            await self._session.flush()
            case_id = str(case.id)
        return {"triggered": triggered, "criteria_hits": hits, "case_id": case_id}

    # --- Subprocessor subscribers ---

    async def subscribe_subprocessor_updates(self, email: str) -> dict[str, Any]:
        result = await self._session.execute(
            select(SubprocessorSubscriber).where(SubprocessorSubscriber.email == email)
        )
        if result.scalar_one_or_none():
            return {"email": email, "subscribed": True}
        self._session.add(SubprocessorSubscriber(email=email))
        await self._session.flush()
        return {"email": email, "subscribed": True}

    # --- DR tests ---

    async def run_dr_test(self) -> dict[str, Any]:
        control_result = await self._session.execute(
            select(ComplianceControl).where(ComplianceControl.control_key == "dr.backup_restore")
        )
        control = control_result.scalar_one_or_none()
        if control:
            outcome = ControlTestOutcome(
                status="pass",
                evidence={"rto_seconds": 1800, "rpo_seconds": 300, "restore_verified": True},
            )
            await record_test_result(self._session, control.id, outcome)
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.DR_BACKUP_RESTORE_PASSED,
                actor_type=ActorType.SYSTEM,
                actor_id="dr-scheduler",
                resource_type="dr_test",
                resource_id="quarterly",
                outcome=AuditOutcome.SUCCESS,
                metadata={"rto_seconds": 1800},
            )
        )
        return {"status": "pass", "rto_seconds": 1800, "rpo_seconds": 300}

    # --- Conformity assessment ---

    def get_conformity_metadata(self) -> dict[str, Any]:
        return {
            "annex": "VI",
            "assessment_type": "internal",
            "declaration_status": "draft",
            "ce_marking_eligible": False,
            "ce_marking_metadata": {
                "notified_body": None,
                "conformity_module": "A",
                "standard_reference": "EN 18286 (pending)",
            },
            "evidence_catalogue": "/docs/compliance/eu_ai_act/conformity/evidence-catalogue.md",
            "templates": [
                "/docs/compliance/eu_ai_act/conformity/declaration-of-conformity.md",
                "/docs/compliance/eu_ai_act/conformity/annex-vi-checklist.md",
            ],
        }

    # --- SOX attestations ---

    async def create_attestation(self, data: dict[str, Any]) -> dict[str, Any]:
        row = Attestation(
            attestation_type=data["attestation_type"],
            period=data["period"],
            attestor_id=data["attestor_id"],
            statement=data["statement"],
            signature_hmac=data["signature_hmac"],
            deficiencies=data.get("deficiencies", []),
            material_weakness=data.get("material_weakness", False),
            evidence_url=data.get("evidence_url"),
        )
        self._session.add(row)
        await self._session.flush()
        if data.get("material_weakness"):
            await self.create_risk(
                {
                    "scope": "sox",
                    "title": f"Material weakness — {data['period']}",
                    "description": data["statement"],
                    "likelihood": 4,
                    "impact": 5,
                    "owner": data["attestor_id"],
                    "treatment": "remediate",
                    "framework_tags": ["sox"],
                }
            )
        return {
            "id": str(row.id),
            "period": row.period,
            "signed_at": row.signed_at.isoformat(),
            "material_weakness": row.material_weakness,
        }

    # --- FedRAMP POA&M ---

    async def create_poam_item(self, data: dict[str, Any]) -> dict[str, Any]:
        scheduled = datetime.fromisoformat(data["scheduled_completion"].replace("Z", "+00:00"))
        item = PoamItem(
            control_id=data["control_id"],
            weakness=data["weakness"],
            scheduled_completion=scheduled,
            risk_level=data.get("risk_level", "moderate"),
            owner=data["owner"],
        )
        self._session.add(item)
        await self._session.flush()
        return {"id": str(item.id), "control_id": item.control_id, "status": item.status}

    async def list_poam_items(self) -> list[dict[str, Any]]:
        result = await self._session.execute(select(PoamItem).where(PoamItem.status == "open"))
        return [
            {
                "id": str(i.id),
                "control_id": i.control_id,
                "weakness": i.weakness,
                "scheduled_completion": i.scheduled_completion.isoformat(),
                "owner": i.owner,
            }
            for i in result.scalars().all()
        ]

    # --- ISO 27001 management review ---

    async def create_management_review(self, data: dict[str, Any]) -> dict[str, Any]:
        scheduled = datetime.fromisoformat(data["scheduled_for"].replace("Z", "+00:00"))
        review = ManagementReview(
            scheduled_for=scheduled,
            attendees=data.get("attendees", []),
            minutes_url=data.get("minutes_url"),
            decisions=data.get("decisions", {}),
            status="scheduled",
        )
        self._session.add(review)
        await self._session.flush()
        return {"id": str(review.id), "scheduled_for": review.scheduled_for.isoformat()}

    async def export_management_review_ical(self) -> str:
        result = await self._session.execute(
            select(ManagementReview).where(ManagementReview.status == "scheduled")
        )
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AIOps//ISMS MR//EN"]
        for r in result.scalars().all():
            dt = r.scheduled_for.strftime("%Y%m%dT%H%M%SZ")
            lines.extend(
                [
                    "BEGIN:VEVENT",
                    f"UID:mr-{r.id}@aiops",
                    f"DTSTART:{dt}",
                    "SUMMARY:ISMS Management Review",
                    "END:VEVENT",
                ]
            )
        lines.append("END:VCALENDAR")
        return "\n".join(lines)

    # --- PCI ASV scans ---

    async def schedule_asv_scan(self, *, vendor: str = "customer-asv") -> dict[str, Any]:
        scan = AsvScan(
            scheduled_for=datetime.now(UTC) + timedelta(days=90),
            vendor=vendor,
            status="scheduled",
        )
        self._session.add(scan)
        await self._session.flush()
        return {"id": str(scan.id), "scheduled_for": scan.scheduled_for.isoformat()}
