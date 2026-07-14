# SOX IT General Controls (ITGC) Mapping

| ITGC domain | Platform control | Evidence |
|-------------|------------------|----------|
| Access | `sox.itgc.access`, `rbac.least_privilege`, `mfa.admin_required` | Access campaigns, Keycloak exports |
| Change management | `sox.itgc.change`, `change.management.cab` | Change tickets + CAB approvals |
| Computer operations | `sox.itgc.operations`, `dr.backup_restore` | DR tests, monitoring alerts |
| Program development | `sox.itgc.development`, `vulnerability.scanning` | CI logs, Semgrep/Trivy |

Tagged for SOX-relevant customer environments via `framework_tags` on tenant configuration.
