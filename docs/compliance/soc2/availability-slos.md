# SOC 2 Availability TSC — SLO Definitions

Availability Trust Services Criteria A1.1–A1.3 operational targets.

| Service | SLO (30-day) | Error budget | Measurement |
|---------|--------------|--------------|-------------|
| API Gateway | 99.9% | 43.2 min/month | Prometheus `up{job="api-gateway"}` |
| Web Dashboard | 99.5% | 3.6 h/month | Synthetic uptime checks |
| Agent Runtime | 99.0% | 7.2 h/month | Successful agent executions / total |

## RTO / RPO

| Tier | RTO | RPO |
|------|-----|-----|
| Production | 4 hours | 15 minutes |
| Staging | 24 hours | 4 hours |

## Evidence

- Quarterly DR test: `POST /api/v1/dr/tests/run`
- Control tests: `soc2.availability.capacity`, `soc2.availability.dr_bcp`, `soc2.availability.recovery_test`
- Prometheus rules: `infra/prometheus/availability.rules.yml`
