# SOC 2 Type II Control Mapping

Architecture controls implemented once and mapped to SOC 2 Trust Services Criteria.

| Control | Description | Platform Implementation | Evidence Source |
|---------|-------------|------------------------|-----------------|
| CC6.1 | Logical access controls | Keycloak RBAC + OPA ABAC | Access logs, RBAC exports |
| CC6.2 | User provisioning | Keycloak user management | Access review reports |
| CC6.6 | Network segmentation | K8s NetworkPolicies default-deny | `policies/network/` manifests |
| CC6.7 | Encryption | TLS 1.3, mTLS, Vault transit | Vault audit log |
| CC7.1 | Vulnerability management | Security Agent + Trivy/Snyk | Scan reports |
| CC7.2 | Security monitoring | Falco runtime rules + audit trail | Falco alerts, audit events |
| CC7.3 | Incident response | Monitoring Agent lifecycle | Knowledge graph + audit |
| CC8.1 | Change management | Agent action logs with before/after | Immutable audit log |
| A1.1 | Capacity planning | SLO targets + Prometheus alerts | `docs/compliance/soc2/availability-slos.md` |
| A1.2 | Backup recovery | Automated backup-restore tests | `POST /api/v1/dr/tests/run` |
| A1.3 | Recovery testing | Quarterly DR control tests | `soc2.availability.recovery_test` |
| PI1.1–PI1.5 | Processing integrity | Input/processing/output validation | `framework_controls.yaml` |
| C1.1–C1.2 | Confidentiality | Encryption + retention disposal | Vault + retention engine |
| P1–P8 | Privacy | GDPR-aligned privacy program | `/privacy`, `soc2/privacy-notice.md` |

## Audit Preparation (Phase 3)

- Control documentation: 64 controls documented
- Evidence automation: `/api/v1/compliance/evidence/collect`
- Readiness assessment: `/api/v1/enterprise/certification/readiness`
