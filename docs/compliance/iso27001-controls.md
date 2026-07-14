# ISO 27001 ISMS Control Mapping

Statement of Applicability (SoA) reference for AIOps Platform deployments.

| Annex A | Control | Implementation |
|---------|---------|----------------|
| A.9.2 | User access provisioning | Keycloak + RBAC roles |
| A.9.4 | Access rights review | Quarterly access review via compliance API |
| A.12.1 | Operational procedures | Deployment runbook, upgrade guide |
| A.12.3 | Backup | Automated backups with 90-day retention |
| A.12.4 | Logging | Immutable hash-chained audit trail |
| A.12.6 | Vulnerability management | Trivy, Snyk connectors + Security Agent |
| A.16 | Incident management | Monitoring Agent + incident post-mortems |

## ISMS Artifacts

- Risk register: maintained per customer deployment
- Policies: security, access control, data handling
- Statement of Applicability: maps 93 Annex A controls
