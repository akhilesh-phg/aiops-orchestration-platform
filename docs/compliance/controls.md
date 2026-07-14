# Unified Control Library

Single source of truth mapping platform controls to all applicable compliance frameworks.

## Frameworks covered

| Framework | Reference style | Example |
|-----------|----------------|---------|
| SOC 2 Type II | Trust Services Criteria | CC6.7 |
| ISO 27001:2022 | Annex A controls | A.8.24 |
| GDPR | Articles | Art. 32 |
| HIPAA | CFR sections | 164.312(a)(1) |
| SOX | ITGC references | ITGC-Change |
| PCI DSS v4.0 | Requirements | 3.5 |
| NIST 800-53 Rev 5 | Controls | SC-28 |
| EU AI Act | Articles / Annexes | Art. 15 |

## API

- `GET /api/v1/compliance/controls` — list all controls (filter `?framework=soc2`)
- `GET /api/v1/compliance/controls/{key}` — single control with mappings
- `POST /api/v1/compliance/controls/{key}/test` — run automated control test
- `GET /api/v1/compliance/posture` — unified multi-framework dashboard data

## Seed data

Controls are seeded from `services/api-gateway/seeds/controls.yaml` on startup (50+ controls).

## Postgres tables

- `compliance_controls` — control catalogue
- `compliance_framework_mappings` — cross-framework mappings
- `control_test_results` — automated test evidence (append-only)
