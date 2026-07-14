# Demo Playbook — AIOps Orchestration Platform

Quick-reference companion for sales engineers. For full step-by-step procedures (start, vary parameters, end, reset), see **[DEMO_OPERATION_MANUAL.md](./DEMO_OPERATION_MANUAL.md)**.

Operational guide for the Purplehornbill demo (local laptop kit or hosted `demo.purplehornbill.com`).

## Environments

| Flavor | URL | Start |
|--------|-----|-------|
| Local sales kit | http://localhost:3100 | `make demo-up` |
| Hosted demo | https://demo.purplehornbill.com | Deployed via `.github/workflows/demo-deploy.yml` (environment: `demo`) |

Both use the same codebase with `DEMO_MODE=true`, mock connectors, and mock LLM. Production stacks are isolated (separate compose project, namespace, DB, realm, image tags).

## Demo users (realm `aiops-demo`)

| Role | Username | Password | MFA |
|------|----------|----------|-----|
| Super Admin | superadmin | SuperAdminDemo! | Pre-seeded TOTP |
| Admin | admin | AdminDemo! | Pre-seeded TOTP |
| Operator | operator | OperatorDemo! | — |
| Viewer | viewer | ViewerDemo! | — |

MFA secret (admin/superadmin): `JBSWY3DPEHPK3PXP` — add via [totp.app.link](https://totp.app.link/JBSWY3DPEHPK3PXP).

## Demo Engineer Control Panel

URL: `/demo/console` (requires `demo_engineer` or `super_admin` in the demo realm).

Use a **second monitor** during presentations. Keyboard shortcut **Cmd/Ctrl + `.`** minimizes the console to a floating pill for screen sharing.

| Tab | Purpose |
|-----|---------|
| Scenarios | Start / pause / step / replay scripted narratives |
| Connectors | Force health, latency, error rate, mock/real mode |
| Agents | Mode, confidence override, routing preview, force outcome |
| LLM | Mock/real toggle, pin next response, inject cost spike |
| RBAC | Impersonation hints + MFA seed copy |
| Branding | Client name, theme, hide banner for recordings |
| Feature Gates | Live Starter → Pro → Enterprise progression |
| Audit | Inject tamper, verify chain |
| Time | Offset “now” so seeded data looks fresh |
| Reset | Granular or full demo reset |

**Presets:** Save named control state (e.g. “Acme Corp pre-meeting”) and apply in one click. **Copy state JSON** shares exact settings with a colleague.

## Scenario launcher

URL: `/demo` (operator+). Five one-click scenarios:

1. **cicd_failure** — CI/CD lint failure → supervised approval → redeploy  
2. **prod_incident** — Alert → KG correlation → scale approval  
3. **cost_spike** — AWS spend spike → rightsizing  
4. **security_vuln** — CVE → Jira → approval below 0.85 confidence  
5. **compliance_audit** — Evidence, DSR, audit verify  

## Pre-demo checklist (5 minutes)

1. Run `make demo-up` (local) or confirm hosted health: `GET /health` and `GET /api/v1/info` → `"demo": true`.  
2. Log in as **superadmin** and open `/demo/console`.  
3. Apply your saved preset (or reset console state).  
4. Confirm banner: “Purplehornbill DEMO environment”.  
5. Optional: set **Branding → client name** for the prospect.  
6. Hide banner if recording (**Branding → hide banner**).  
7. Run one scenario dry-run on `/demo` and confirm Approvals + Audit update.

## During the demo

- Use **Scenario → Pause → Step** to narrate beats without rushing automation.  
- Lower **agent confidence** below 0.85 live to show approval routing.  
- Force a connector **unhealthy** to show degraded health in Connectors + downstream approvals.  
- **Inject audit tamper** then open `/audit` → verify chain fails → wait for auto-revert (~60s).  
- Flip **feature gates** and open `/settings/features` to show tier progression.

## Post-demo / reset

- **super_admin:** `POST /api/v1/demo/reset` or Reset tab → **all** (see [DEMO_RESET.md](./DEMO_RESET.md)).  
- Hosted: tenants idle > 4h are purged by `tenant-gc` CronJob; full reseed at 02:00 UTC (`nightly-reseed`).

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Console 404 | Not in demo mode — check `info.demo` on login page network tab |
| Console 403 | Need `demo_engineer` role (superadmin has it in demo realm) |
| Stale data | `make demo-reset` or hosted nightly reseed |
| MFA fails | Use seeded secret `JBSWY3DPEHPK3PXP`, not enrollment QR |
| Port conflict with prod | Demo uses offset ports (3100, 8100, 5532) — see `infra/demo/docker-compose.demo.yml` |

## Related docs

- **[DEMO_OPERATION_MANUAL.md](./DEMO_OPERATION_MANUAL.md)** — comprehensive start-to-finish operations guide  
- [DEMO_SCRIPT.md](./DEMO_SCRIPT.md) — 15-minute live narrative  
- [DEMO_RESET.md](./DEMO_RESET.md) — reset procedures  
- [PLATFORM_MANUAL.md](../PLATFORM_MANUAL.md) — full product reference
