# Compliance Evidence Catalog

Automated evidence collection for SOC 2, ISO 27001, HIPAA, and GDPR audits.

| Evidence Type | Source | Framework Mappings | Collection API |
|---------------|--------|-------------------|----------------|
| Access logs | Keycloak + audit service | SOC2-CC6.1, GDPR-Art30 | `POST /compliance/evidence/collect` |
| Change records | Agent runtime | SOC2-CC8.1, SOX-404 | Automated |
| Encryption verification | Vault | SOC2-CC6.7, HIPAA-164.312(e)(2) | Automated |
| Vulnerability scans | Security Agent | SOC2-CC7.1, ISO27001-A.12.6 | Scheduled |
| Access reviews | RBAC | SOC2-CC6.2, ISO27001-A.9.2 | Quarterly |
| Incident response | Monitoring Agent | SOC2-CC7.3, HIPAA-164.308(a)(6) | Event-driven |
| Backup verification | Ops automation | SOC2-A1.2 | Nightly |
| Retention execution | Retention engine | GDPR-Art5 | Nightly |
| Network policy | K8s manifests | SOC2-CC6.6, PCI-DSS-1.2 | On deploy |
| Runtime security | Falco | SOC2-CC7.2, ISO27001-A.12.4 | Continuous |

Export auditor bundle: `POST /api/v1/compliance/evidence/export`
