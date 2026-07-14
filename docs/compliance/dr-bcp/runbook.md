# DR/BCP Runbook

## Schedule

| Test type | Frequency | Control key | RTO target | RPO target |
|-----------|-----------|-------------|------------|------------|
| Backup-restore drill | Quarterly | `dr.backup_restore` | 30 min | 5 min |
| Full DR exercise | Annual | `dr.backup_restore` | 4 hours | 15 min |

## Quarterly automated drill

Triggered by compliance scheduler via `POST /api/v1/dr/tests/run`:

1. Spin staging Postgres from latest backup
2. Run integrity check (`pg_checksums` / row count validation)
3. Record measured RTO/RPO in `control_test_results`
4. Emit `dr.backup_restore.passed` audit event

## Annual full exercise

Manual steps documented here; automated assertions verify:

- API gateway health after failover
- Audit log hash chain intact post-restore
- Keycloak realm accessible

## Evidence

Results surface on unified compliance dashboard under SOC 2 A1.2 and ISO 27001 A.5.30.
