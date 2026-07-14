# Demo Acceptance Checklist (Plan §12)

Status as of implementation of control panel, hosted deploy, and docs.

## Automated (CI / local commands)

| Item | Status | Evidence |
|------|--------|----------|
| Production `values.yaml` has no `DEMO_MODE` | Pass | `test_prod_helm_values_no_demo_mode` |
| `demo_engineer` not in prod Keycloak realm | Pass | `test_prod_keycloak_realm_has_no_demo_engineer_role` |
| Demo control routes not mounted when `demo_mode=false` | Pass | `test_demo_control_routes_not_mounted_when_demo_off` |
| `infra/demo/.helmignore` exists | Pass | `test_infra_demo_has_helmignore` |
| Demo compose isolated (`aiops-demo`, port 5532) | Pass | `test_demo_compose_project_isolated` |
| `values-demo.yaml` exists with `DEMO_MODE` | Pass | `infra/helm/aiops-platform/values-demo.yaml` |
| `demo-deploy.yml` uses `environment: demo` | Pass | `.github/workflows/demo-deploy.yml` |
| Demo docs present | Pass | `DEMO_PLAYBOOK.md`, `DEMO_SCRIPT.md`, `DEMO_RESET.md` |
| `/demo/console` page exists | Pass | `apps/web/src/app/(dashboard)/demo/console/page.tsx` |
| Web app typecheck | Run | `pnpm --filter @aiops/web exec tsc --noEmit` |

## Manual (requires running stack)

| Item | How to verify |
|------|----------------|
| `make demo-up` < 5 min on fresh laptop | Run `make demo-up`; open http://localhost:3100 |
| `make up` alongside demo (no port collision) | Run both; confirm 3000 vs 3100 |
| Four demo users login + MFA | Use credentials in `DEMO_PLAYBOOK.md` |
| All dashboard pages non-empty | Walk routes after seed |
| 5 scenarios end-to-end | `/demo` or console Scenarios tab |
| `GET /api/v1/audit/verify` valid after scenario | Audit page → verify |
| `POST /api/v1/demo/reset` < 30s | super_admin reset |
| Hosted demo TLS + tenant + banner | https://demo.purplehornbill.com after deploy |
| Control panel: connector unhealthy → approvals | Console Connectors tab |
| Control panel: confidence < 0.85 → approval | Console Agents tab |
| Control panel: pin LLM, impersonate, gates, tamper, preset | Console tabs per `DEMO_PLAYBOOK.md` |

## Sign-off

- [ ] Sales engineer dry-run completed using `DEMO_SCRIPT.md`
- [ ] Hosted `demo` GitHub environment protection configured
- [ ] Cloudflare DNS `demo.purplehornbill.com` → cluster ingress
