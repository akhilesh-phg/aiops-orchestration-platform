# Risk Assessment Methodology (ISO 31000)

## Scope

Shared risk methodology for EU AI Act Art. 9, ISO 27001 Clause 6.1, SOC 2 CC3.2, and SOX risk assessment.

## Likelihood × Impact matrix

| | Impact 1 | Impact 2 | Impact 3 | Impact 4 | Impact 5 |
|---|----------|----------|----------|----------|----------|
| **Likelihood 5** | 5 | 10 | 15 | 20 | 25 |
| **Likelihood 4** | 4 | 8 | 12 | 16 | 20 |
| **Likelihood 3** | 3 | 6 | 9 | 12 | 15 |
| **Likelihood 2** | 2 | 4 | 6 | 8 | 10 |
| **Likelihood 1** | 1 | 2 | 3 | 4 | 5 |

**Inherent score** = likelihood × impact (1–25).

## Treatment options

- **Accept** — documented acceptance by risk owner
- **Mitigate** — implement controls to reduce likelihood or impact
- **Transfer** — insurance or contractual transfer
- **Avoid** — discontinue the activity

## Review cycle

- Agent/asset risks: quarterly (`review_due`)
- Vendor risks: annual (aligned with vendor review schedule)
- Post-market drift: auto-opens risk within 24h

## API

- `POST /api/v1/risks` — create risk entry
- `GET /api/v1/risks/heatmap` — 5×5 aggregation grid
