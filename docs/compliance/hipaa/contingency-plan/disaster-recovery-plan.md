# HIPAA Contingency Plan — Disaster Recovery Plan

| Metric | Target |
|--------|--------|
| RTO | 4 hours |
| RPO | 15 minutes |

**Procedure:** Failover to warm standby region; restore Postgres from latest verified backup; replay audit hash chain validation.

**Runbook:** `docs/compliance/dr-bcp/runbook.md`
