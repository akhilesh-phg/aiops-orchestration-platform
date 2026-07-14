# Platform Upgrade and Versioning Strategy (GA)

## Versioning Model

- **Semantic versioning**: `MAJOR.MINOR.PATCH`
- **Helm chart version** tracks platform release
- **API version**: `/api/v1/` with sunset headers for deprecated endpoints

## Upgrade Channels

| Channel | Description | Audience |
|---------|-------------|----------|
| `stable` | Production-ready releases | All customers |
| `beta` | Pre-release with new features | Pilot customers |

## Canary Upgrade Procedure

1. Deploy canary release to dedicated namespace: `helm upgrade aiops-canary ./infra/helm/aiops-platform -f values-canary.yaml`
2. Route 5% traffic via Traefik weighted service
3. Monitor error rates, LLM latency, audit trail integrity for 24 hours
4. Promote to production: `helm upgrade aiops ./infra/helm/aiops-platform`
5. Rollback if needed: `helm rollback aiops <revision>`

## Air-Gapped Upgrades

1. Mirror new images to Harbor registry
2. Transfer Helm chart tarball via approved media
3. Apply with `values-airgapped.yaml` overrides
4. Verify Vault Shamir unseal after upgrade

## Database Migrations

```bash
cd services/api-gateway
alembic upgrade head
```

## Release Notifications

- Slack digest on upgrade completion (via Slack connector)
- Release notes published to `/api/v1/enterprise/upgrade/strategy`

## RTO / RPO Targets

| Tier | RTO | RPO |
|------|-----|-----|
| Enterprise HA | 1 hour | 15 minutes |
| Standard | 4 hours | 1 hour |
| Evaluation | 24 hours | 24 hours |
