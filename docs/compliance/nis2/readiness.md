# NIS2 Directive Readiness

The Network and Information Security Directive 2 (NIS2) applies to essential and important entities operating critical digital infrastructure. The platform implements risk management measures, incident reporting SLAs, supply chain security, and management body accountability controls.

## Control categories

| Category | Control key | Reference | Status |
|----------|-------------|-----------|--------|
| Risk management | `nis2.risk_management` | Art. 21 | Implemented |
| Incident reporting | `nis2.incident_reporting` | Art. 23 | Implemented |
| Supply chain security | `nis2.supply_chain_security` | Art. 21(2)(d) | Implemented |
| Management accountability | `nis2.management_accountability` | Art. 20 | Implemented |

## Incident reporting workflow

Significant incidents open a three-stage case with auto-generated drafts:

| Stage | SLA | Draft content |
|-------|-----|---------------|
| Early warning | 24 hours | Initial assessment summary |
| Notification | 72 hours | Impact and cross-border assessment |
| Final report | 30 days | Root cause, remediation, lessons learned |

```
POST /api/v1/nis2/incidents
GET  /api/v1/nis2/incidents/{case_id}
POST /api/v1/nis2/incidents/{case_id}/stages/complete
```

## Supply chain security

Checklist: `docs/compliance/nis2/supply-chain-checklist.md`

```
GET /api/v1/nis2/supply-chain/checklist
GET /api/v1/nis2/readiness
```

## Management body accountability

Executive oversight of cybersecurity measures is tracked via `nis2.management_accountability` control evidence and quarterly management review records in the compliance platform.

## Last reviewed

2026-05-25
