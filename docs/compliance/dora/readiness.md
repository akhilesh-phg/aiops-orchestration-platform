# DORA Readiness Assessment

## Overview

The Digital Operational Resilience Act (DORA) applies to financial entities using ICT services. Finance customers deploying AIOps on critical infrastructure must demonstrate ICT risk management, incident reporting, resilience testing, and third-party oversight.

**Effective date:** 17 January 2025

## Control categories

| Category | Platform control | DORA reference | Status |
|----------|-----------------|----------------|--------|
| ICT risk management | `dora.ict_risk_management` | Art. 5–16 | Implemented |
| Incident reporting | `dora.incident_reporting` | Art. 17–23 (4h / 72h SLAs) | Implemented |
| Resilience testing | `dora.resilience_testing` | Art. 24–27 (TLPT every 3 years) | Implemented |
| Third-party risk | `dora.third_party_risk` | Art. 28–44 | Implemented |
| EU AI Act overlap | `dora.overlap_eu_ai_act` | Overlap with Art. 9 | Implemented |

## ICT supplier register

Export via API:

```
GET /api/v1/dora/ict-suppliers/export
```

The register includes all active vendors with ICT supplier classification, exit strategies, and review dates. Critical third-party providers (cloud, LLM, SaaS) are flagged automatically.

## Incident reporting SLAs

| Stage | SLA | Platform workflow |
|-------|-----|-------------------|
| Initial notification | 4 hours | Linked to `SeriousIncident` + compliance cases |
| Intermediate report | 72 hours | Auto-generated draft notification |
| Final report | As required | Risk register update + audit trail |

## TLPT scheduling

```
POST /api/v1/dora/tlpt/schedule
```

Threat-led penetration testing is scheduled every 3 years per DORA Art. 26.

## EU AI Act overlap

High-risk AI deployments in finance (Annex III critical infrastructure) require both EU AI Act risk management (Art. 9) and DORA ICT risk controls. The platform maps overlapping obligations via `dora.overlap_eu_ai_act`.

## Evidence collection

- ICT supplier register export (quarterly)
- TLPT schedule and results
- Major ICT incident reports with SLA compliance
- Control test results for `dora.*` controls

## Last reviewed

2026-05-24
