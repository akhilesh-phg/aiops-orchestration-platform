# Demo Reset Guide

How to return the demo environment to a known-good state between prospects, after a dry run, or when data looks stale.

## Quick reference

| Scope | Who | Command / UI |
|-------|-----|----------------|
| Full demo data | super_admin | `make demo-reset` (local) or Console → Reset → **all** |
| Console overrides only | demo_engineer | Console → **Reset console state only** |
| Hosted nightly | system | CronJob `nightly-reseed` (02:00 UTC) |
| Idle tenants (hosted) | system | CronJob `tenant-gc` (every 30 min, >4h idle) |

## Local laptop kit

### Full reset (recommended between sessions)

```bash
make demo-reset
```

This runs `scripts/demo/demo-reset.sh`, which:

1. Truncates demo database tables (agents, connectors, audit, activity, LLM, etc.)
2. Re-runs `scripts/demo/seed_demo.py`
3. Resets demo Vault paths under `secret/demo/*` only
4. Clears Redis demo control state

Cold start from scratch:

```bash
make demo-down   # removes volumes
make demo-up
```

### What is NOT touched

- Production compose (`make up` / port 3000, 8000, 5432)
- Production Keycloak realm `aiops`
- Files under `infra/demo/` (fixtures, realm JSON)

## API reset (super_admin)

```bash
curl -X POST "$API_URL/api/v1/demo/reset" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Session-ID: $SESSION_ID"
```

Expect completion within **30 seconds**. Re-run any scenario afterward.

## Demo Engineer Control Panel

URL: `/demo/console` → **Reset** tab.

| Scope | Effect |
|-------|--------|
| **all** | Full `POST /api/v1/demo/reset` + console defaults |
| **audit** | Clears tamper flag; does not truncate audit table alone — use **all** for empty audit |
| **kg** | Knowledge graph control overrides |
| **llm** | Mock LLM pins and cost injects |
| **approvals** | Pending approval overrides |
| **agents** | Per-agent confidence/mode overrides |
| **connectors** | Force-status / latency overrides |

**Reset console state only** clears Redis `demo:control:state` without reseeding Postgres.

## Hosted demo (`demo.purplehornbill.com`)

### Per-session

Each login receives a **tenant_id**. Data is filtered to that tenant in demo mode. Sign out and sign in for a fresh tenant on shared hosted demo.

### Automated maintenance

Configured in `infra/helm/aiops-platform/values-demo.yaml`:

| CronJob | Schedule | Action |
|---------|----------|--------|
| `tenant-gc` | `*/30 * * * *` | Purge tenants idle > 4 hours (`scripts/demo/tenant_gc.py`) |
| `nightly-reseed` | `0 2 * * *` | Run `scripts/demo/seed_demo.py` |

Deploy via `.github/workflows/demo-deploy.yml` (GitHub environment **demo** — cannot target production).

### Manual hosted reset

```bash
kubectl -n aiops-demo create job --from=cronjob/aiops-demo-nightly-reseed manual-reseed-$(date +%s)
```

## Audit chain after reset

After **all** reset, verify:

```bash
curl "$API_URL/api/v1/audit/verify?limit=100"
```

Expected: `"valid": true`.

If tamper was injected from the console, wait ~60 seconds for auto-revert or run **all** reset.

## When to reset

- After **inject tamper** demo  
- After lowering confidence / forcing failures for a “bad day” story  
- Before recording a video (reset + branding preset)  
- When approvals or KG look inconsistent  
- Hosted: prospect reports “someone else’s” data (wrong tenant — sign out/in instead)

## Safety

- `POST /api/v1/demo/reset` returns **404** when `DEMO_MODE` is false (production).  
- Production Helm `values.yaml` must not set `DEMO_MODE` (enforced in CI).  
- Demo reset never runs against the production database name `aiops` on port 5432.
