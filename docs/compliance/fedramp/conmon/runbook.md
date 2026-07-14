# FedRAMP Continuous Monitoring (ConMon)

| Activity | Frequency | Owner | Evidence |
|----------|-----------|-------|----------|
| Vulnerability scanning | Monthly | Security | Trivy/Snyk reports |
| POA&M review | Monthly | ISSO | `poam_items` table |
| Control testing | Quarterly | Compliance | `control_test_results` |
| SSP update | Annual | ISSO | `POST /api/v1/fedramp/ssp/generate` |

**POA&M:** `POST /api/v1/fedramp/poam`  
**Baseline:** NIST 800-53 Rev 5 Moderate (325 controls mapped).
