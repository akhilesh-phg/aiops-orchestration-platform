# Data Residency Enforcement

## Overview

Data residency is enforced at the storage layer beyond configuration-only settings.

## Mechanisms

1. **Postgres row-level residency** — `residency_region` column on `llm_interactions` and `audit_log`; session sets `app.tenant_region` via `SET LOCAL`.
2. **S3/GCS bucket pinning** — bucket names include region suffix (e.g., `aiops-evidence-eu-west-1`).
3. **NetworkPolicy egress** — default-deny with allowlist for in-region endpoints only.

## Deployment

Set `tenant.region` in Helm `values.yaml`. Template validation fails if empty:

```yaml
tenant:
  region: eu-west-1  # required
```

## Cross-border transfers

When `vendor.region` differs from `tenant.region`, a valid `data_transfers` record (SCCs, adequacy, or BCRs) is required before LLM routing.
