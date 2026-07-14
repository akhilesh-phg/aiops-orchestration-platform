"""AML transaction monitoring rules engine — alerts, SAR/CTR, CDD/EDD onboarding."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome

from api_gateway.models.compliance_platform import AmlAlert, AmlTransaction, LegalHold, SarFiling
from api_gateway.models.eu_ai_act import ComplianceCase
from api_gateway.services.audit import AuditService

AML_RETENTION_DAYS = 1825  # 5 years
AML_DATA_CLASS = "aml_records"
FINANCE_AGENT_IDS = frozenset({"finance-agent", "finance-customer-agent"})
TEMPLATES_DIR = Path(__file__).resolve().parents[6] / "docs" / "compliance" / "aml"

HIGH_RISK_COUNTRIES = {"IR", "KP", "SY", "CU", "RU", "BY"}


class AmlRulesEngine:
    RULES = [
        {
            "id": "large_amount",
            "name": "Large transaction threshold",
            "severity": "medium",
            "check": "large_amount",
            "threshold": 10000.0,
        },
        {
            "id": "velocity",
            "name": "Transaction velocity",
            "severity": "high",
            "check": "velocity",
            "window_hours": 24,
            "count_threshold": 5,
            "amount_threshold": 25000.0,
        },
        {
            "id": "structuring",
            "name": "Structuring pattern",
            "severity": "high",
            "check": "structuring",
            "window_hours": 24,
            "count_threshold": 3,
            "amount_min": 9000.0,
            "amount_max": 9999.99,
        },
        {
            "id": "geography_risk",
            "name": "High-risk geography",
            "severity": "high",
            "check": "geography_risk",
        },
    ]

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)

    async def ingest_agent_action(self, data: dict[str, Any]) -> dict[str, Any]:
        """Monitor finance-customer agent actions as AML transactions."""
        agent_id = data.get("agent_id", "")
        if agent_id and agent_id not in FINANCE_AGENT_IDS:
            return {
                "monitored": False,
                "reason": "agent_not_in_finance_scope",
                "agent_id": agent_id,
            }
        txn_data = {
            "tenant_id": data.get("tenant_id", "default"),
            "customer_id": data["customer_id"],
            "amount": float(data.get("amount", 0)),
            "currency": data.get("currency", "USD"),
            "direction": data.get("direction", "outbound"),
            "country": data.get("country"),
            "agent_id": agent_id or "finance-agent",
            "metadata": {
                **(data.get("metadata") or {}),
                "action_type": data.get("action_type"),
                "action_id": data.get("action_id"),
            },
        }
        result = await self.ingest_transaction(txn_data)
        result["monitored"] = True
        return result

    async def ingest_transaction(self, data: dict[str, Any]) -> dict[str, Any]:
        txn = AmlTransaction(
            tenant_id=data.get("tenant_id", "default"),
            customer_id=data["customer_id"],
            agent_id=data.get("agent_id"),
            amount=float(data["amount"]),
            currency=data.get("currency", "USD"),
            direction=data.get("direction", "outbound"),
            country=data.get("country"),
            transaction_metadata=data.get("metadata", {}),
            occurred_at=data.get("occurred_at", datetime.now(UTC)),
        )
        self._session.add(txn)
        await self._session.flush()
        alerts = await self._evaluate(txn)
        sar = None
        hold = None
        if alerts:
            sar = await self._create_sar_draft(txn, alerts[0])
            hold = await self._apply_retention_hold(txn, alerts[0])
            for alert in alerts:
                await self._audit.emit(
                    AuditEventCreate(
                        event_type=AuditEventType.AML_ALERT_CREATED,
                        actor_type=ActorType.SYSTEM,
                        actor_id="aml-rules-engine",
                        resource_type="aml_alert",
                        resource_id=alert["id"],
                        outcome=AuditOutcome.SUCCESS,
                        metadata={"rule_id": alert["rule_id"], "customer_id": txn.customer_id},
                    )
                )
        return {
            "transaction_id": str(txn.id),
            "amount": txn.amount,
            "currency": txn.currency,
            "alerts": alerts,
            "sar_filing": sar,
            "retention_days": AML_RETENTION_DAYS,
            "retention_hold": hold is not None,
            "legal_hold_id": hold["id"] if hold else None,
        }

    async def _evaluate(self, txn: AmlTransaction) -> list[dict[str, Any]]:
        alerts: list[dict[str, Any]] = []
        for rule in self.RULES:
            triggered, detail = await self._check_rule(txn, rule)
            if not triggered:
                continue
            alert = AmlAlert(
                transaction_id=txn.id,
                rule_id=rule["id"],
                rule_name=rule["name"],
                severity=rule["severity"],
                status="open",
                alert_metadata=detail,
            )
            self._session.add(alert)
            await self._session.flush()
            alerts.append(
                {
                    "id": str(alert.id),
                    "rule_id": rule["id"],
                    "rule_name": rule["name"],
                    "severity": rule["severity"],
                    "detail": detail,
                }
            )
        return alerts

    async def _check_rule(
        self, txn: AmlTransaction, rule: dict[str, Any]
    ) -> tuple[bool, dict[str, Any]]:
        check = rule["check"]
        if check == "large_amount":
            if txn.amount >= rule["threshold"]:
                return True, {"amount": txn.amount, "threshold": rule["threshold"]}
            return False, {}
        if check == "geography_risk":
            if txn.country and txn.country.upper() in HIGH_RISK_COUNTRIES:
                return True, {"country": txn.country}
            return False, {}
        window_start = datetime.now(UTC) - timedelta(hours=rule["window_hours"])
        result = await self._session.execute(
            select(AmlTransaction).where(
                AmlTransaction.tenant_id == txn.tenant_id,
                AmlTransaction.customer_id == txn.customer_id,
                AmlTransaction.occurred_at >= window_start,
            )
        )
        recent = list(result.scalars().all())
        if check == "velocity":
            total = sum(t.amount for t in recent)
            if len(recent) >= rule["count_threshold"] or total >= rule["amount_threshold"]:
                return True, {"count": len(recent), "total_amount": total}
            return False, {}
        if check == "structuring":
            band = [
                t
                for t in recent
                if rule["amount_min"] <= t.amount <= rule["amount_max"]
            ]
            if len(band) >= rule["count_threshold"]:
                return True, {"structuring_count": len(band)}
            return False, {}
        return False, {}

    async def _create_sar_draft(
        self, txn: AmlTransaction, alert: dict[str, Any]
    ) -> dict[str, Any]:
        from uuid import UUID

        filing_type = "ctr" if alert["rule_id"] == "large_amount" else "sar"
        template_name = "ctr-template.md" if filing_type == "ctr" else "sar-template.md"
        template_path = TEMPLATES_DIR / template_name
        template_hint = template_path.read_text() if template_path.exists() else filing_type.upper()
        draft = (
            f"{filing_type.upper()} Draft\n"
            f"Customer: {txn.customer_id}\n"
            f"Amount: {txn.amount} {txn.currency}\n"
            f"Rule: {alert['rule_name']}\n"
            f"Detected: {datetime.now(UTC).isoformat()}\n\n"
            f"Template reference:\n{template_hint[:500]}"
        )
        filing = SarFiling(
            alert_id=UUID(alert["id"]),
            filing_type=filing_type,
            status="draft",
            draft_content=draft,
        )
        self._session.add(filing)
        await self._session.flush()
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.AML_SAR_DRAFTED,
                actor_type=ActorType.SYSTEM,
                actor_id="aml-rules-engine",
                resource_type="sar_filing",
                resource_id=str(filing.id),
                outcome=AuditOutcome.SUCCESS,
                metadata={"filing_type": filing_type, "customer_id": txn.customer_id},
            )
        )
        return {
            "id": str(filing.id),
            "filing_type": filing_type,
            "status": filing.status,
            "draft_content": draft,
        }

    async def _apply_retention_hold(
        self, txn: AmlTransaction, alert: dict[str, Any]
    ) -> dict[str, Any]:
        """5-year AML retention hold via legal-hold engine (blocks purge of aml_records)."""
        hold = LegalHold(
            matter_id=f"aml-{txn.customer_id}-{alert['rule_id']}",
            custodians=[txn.customer_id],
            data_classes=[AML_DATA_CLASS],
            description=(
                f"AML retention hold: {alert['rule_name']} "
                f"({AML_RETENTION_DAYS}-day retention per BSA/AML requirements)"
            ),
        )
        self._session.add(hold)
        await self._session.flush()
        return {"id": str(hold.id), "matter_id": hold.matter_id, "data_classes": hold.data_classes}

    async def list_filings(
        self, *, status: str | None = None, filing_type: str | None = None
    ) -> list[dict[str, Any]]:
        query = select(SarFiling).order_by(SarFiling.created_at.desc())
        if status:
            query = query.where(SarFiling.status == status)
        if filing_type:
            query = query.where(SarFiling.filing_type == filing_type)
        result = await self._session.execute(query)
        return [
            {
                "id": str(f.id),
                "alert_id": str(f.alert_id),
                "filing_type": f.filing_type,
                "status": f.status,
                "created_at": f.created_at.isoformat(),
                "filed_at": f.filed_at.isoformat() if f.filed_at else None,
            }
            for f in result.scalars().all()
        ]

    async def get_filing(self, filing_id: str) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(SarFiling).where(SarFiling.id == UUID(filing_id))
        )
        filing = result.scalar_one_or_none()
        if not filing:
            raise KeyError(f"SAR/CTR filing not found: {filing_id}")
        return {
            "id": str(filing.id),
            "alert_id": str(filing.alert_id),
            "filing_type": filing.filing_type,
            "status": filing.status,
            "draft_content": filing.draft_content,
            "filed_at": filing.filed_at.isoformat() if filing.filed_at else None,
        }

    async def submit_filing(
        self, filing_id: str, *, submitted_by: str
    ) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(SarFiling).where(SarFiling.id == UUID(filing_id))
        )
        filing = result.scalar_one_or_none()
        if not filing:
            raise KeyError(f"SAR/CTR filing not found: {filing_id}")
        if filing.status not in ("draft", "pending_review"):
            raise ValueError(f"Cannot submit filing in status: {filing.status}")
        filing.status = "filed"
        filing.filed_at = datetime.now(UTC)
        alert_result = await self._session.execute(
            select(AmlAlert).where(AmlAlert.id == filing.alert_id)
        )
        alert = alert_result.scalar_one_or_none()
        if alert:
            alert.status = "filed"
        return {
            **await self.get_filing(filing_id),
            "submitted_by": submitted_by,
        }

    async def resolve_alert(
        self, alert_id: str, *, resolved_by: str, resolution: str
    ) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(AmlAlert).where(AmlAlert.id == UUID(alert_id))
        )
        alert = result.scalar_one_or_none()
        if not alert:
            raise KeyError(f"AML alert not found: {alert_id}")
        alert.status = resolution
        alert.alert_metadata = {
            **(alert.alert_metadata or {}),
            "resolved_by": resolved_by,
            "resolved_at": datetime.now(UTC).isoformat(),
        }
        return {
            "id": str(alert.id),
            "status": alert.status,
            "resolved_by": resolved_by,
        }

    async def open_cdd_case(self, *, customer_id: str, tenant_id: str = "default") -> dict[str, Any]:
        checklist = TEMPLATES_DIR / "cdd-checklist.md"
        checklist_text = checklist.read_text() if checklist.exists() else "CDD checklist"
        case = ComplianceCase(
            case_type="cdd",
            tenant_id=tenant_id,
            subject_id=customer_id,
            status="open",
            sla_due=datetime.now(UTC) + timedelta(days=30),
            payload={"checklist": checklist_text, "stage": "cdd"},
        )
        self._session.add(case)
        await self._session.flush()
        return {"case_id": str(case.id), "case_type": "cdd", "status": case.status}

    async def escalate_to_edd(
        self, *, case_id: str, reason: str
    ) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(ComplianceCase).where(ComplianceCase.id == UUID(case_id))
        )
        case = result.scalar_one_or_none()
        if not case:
            raise KeyError(f"Case not found: {case_id}")
        checklist = TEMPLATES_DIR / "edd-checklist.md"
        checklist_text = checklist.read_text() if checklist.exists() else "EDD checklist"
        case.case_type = "edd"
        case.payload = {
            **(case.payload or {}),
            "stage": "edd",
            "edd_reason": reason,
            "checklist": checklist_text,
        }
        case.sla_due = datetime.now(UTC) + timedelta(days=14)
        return {"case_id": str(case.id), "case_type": "edd", "status": case.status}

    async def list_alerts(self, *, status: str | None = None) -> list[dict[str, Any]]:
        query = select(AmlAlert).order_by(AmlAlert.created_at.desc())
        if status:
            query = query.where(AmlAlert.status == status)
        result = await self._session.execute(query)
        return [
            {
                "id": str(a.id),
                "transaction_id": str(a.transaction_id),
                "rule_id": a.rule_id,
                "rule_name": a.rule_name,
                "severity": a.severity,
                "status": a.status,
                "created_at": a.created_at.isoformat(),
            }
            for a in result.scalars().all()
        ]

    async def transaction_summary(self, *, tenant_id: str = "default") -> dict[str, Any]:
        count_result = await self._session.execute(
            select(func.count()).select_from(AmlTransaction).where(AmlTransaction.tenant_id == tenant_id)
        )
        alert_result = await self._session.execute(
            select(func.count()).select_from(AmlAlert).where(AmlAlert.status == "open")
        )
        return {
            "transaction_count": count_result.scalar_one(),
            "open_alerts": alert_result.scalar_one(),
            "retention_days": AML_RETENTION_DAYS,
        }
