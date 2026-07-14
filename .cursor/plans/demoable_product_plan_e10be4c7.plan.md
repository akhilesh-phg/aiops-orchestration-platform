---
name: Demoable Product Plan
overview: Ship a fully demoable AIOps Orchestration Platform with two co-existing flavors — a one-command local sales kit and a hosted single-tenant demo — both built on a new isolated `demo` profile that adds mock connectors, a mock LLM, seeded narratives, a visible demo banner, tenant-per-session isolation, a Demo Engineer Control Panel, and a "reset demo" path, without touching production code paths or environments.
todos:
  - id: flags_and_isolation
    content: Add demo_mode/mock_connectors/mock_llm settings flags, infra/demo/ scaffolding (compose, env, postgres init, vault init), Makefile demo-up/demo-down/demo-reset targets, and CI guard that prod build has no demo artifacts
    status: completed
  - id: demo_keycloak_realm
    content: Author infra/demo/keycloak/realm-aiops-demo.json with four pre-enrolled non-temporary users, pre-seeded TOTP for admin/superadmin, relaxed brute-force, and demo redirect URIs
    status: completed
  - id: demo_connectors
    content: Build services/connectors/src/aiops_connectors/demo/*_demo.py for the 10 demo-visible types + a Placeholder for the rest, with fixture-driven read+write semantics, and a registry resolver gated by mock_connectors
    status: completed
  - id: orchestrator_execute_real
    content: Evolve orchestrator _execute to walk plan steps and invoke ConnectorService.execute_action when a connector is bound; gate behind EXECUTE_CONNECTOR_STEPS flag (default off in prod, on in demo)
    status: completed
  - id: mock_llm_and_demo_router
    content: Implement services/api-gateway/src/api_gateway/services/llm_fake.py, routers/demo.py with /info, /reset, /scenarios, /llm/use-real, and tenant-per-session middleware behind demo_mode flag
    status: completed
  - id: alembic_tenant_column
    content: Create Alembic migration 003_demo_tenant_id adding nullable tenant_id columns and conditional SQLAlchemy filter listener active only in demo
    status: completed
  - id: seed_and_scenarios
    content: Write scripts/demo/seed_demo.py (idempotent) and scripts/demo/scenarios/*.py for cicd_failure, prod_incident, cost_spike, security_vuln, compliance_audit
    status: completed
  - id: ui_demo_surface
    content: Add apps/web/src/components/demo/{DemoBanner,DemoCredentialsCard,ScenarioLauncher} plus /demo route and tenant chip + super_admin reset button, rendered only when GET /api/v1/info reports demo:true
    status: completed
  - id: control_panel_backend
    content: Implement /api/v1/demo/control/* endpoints (state get/patch, per-connector overrides, agent overrides, LLM overrides, time-travel, impersonate, feature gates, audit chain tamper) backed by a Redis-stored DemoControlState; protect with demo_engineer role
    status: completed
  - id: control_panel_ui
    content: Build apps/web/src/app/(dashboard)/demo/console/page.tsx (Demo Engineer Control Panel) with tabbed sections (Scenarios, Connectors, Agents, LLM, RBAC, Branding, Audit, Time, Reset), keyboard-hide for screen sharing, and live state via WebSocket
    status: completed
  - id: hosted_deploy
    content: Author infra/helm/aiops-platform/values-demo.yaml, .github/workflows/demo-deploy.yml (env protected), tenant-gc and nightly-reseed CronJobs, Cloudflare DNS + cert-manager TLS for demo.purplehornbill.com
    status: completed
  - id: docs_and_acceptance
    content: Write docs/demo/DEMO_PLAYBOOK.md, DEMO_SCRIPT.md (15-minute narrative), DEMO_RESET.md, and run the acceptance checklist in section 12 of the plan
    status: completed
isProject: false
---

# Demoable Product Plan — AIOps Orchestration Platform

## 1. Goals and non-goals

**Goals**

- A client can log in to a running demo and exercise: roles (viewer/operator/admin/super_admin), MFA flow, agents (all 8), connectors (real-looking but mocked), approvals, audit + chain verify, knowledge graph, LLM cost, compliance, reports, settings, and the marketing site.
- Agents perform real read AND write actions against mock systems so the “executed” status is meaningful, not a stub.
- Two shipping flavors from the same codebase: (a) `./demo-up.sh` laptop kit; (b) hosted single-tenant URL (e.g. `demo.purplehornbill.com`).
- Hard isolation from production code, files, env, volumes, ports, and secrets — no demo data can leak into production deploys and vice versa.

**Non-goals**

- No real customer connectors. No real billing. No real LLM calls by default. No multi-tenant SaaS sales infra (that comes later).
- Not changing the production architecture or default configs.

---

## 2. High-level architecture

```mermaid
flowchart LR
  subgraph local [Local Sales Kit]
    Laptop[demo-up.sh] --> DemoCompose
  end

  subgraph hosted [Hosted Demo demo.purplehornbill.com]
    DNS[Cloudflare] --> Traefik
    Traefik --> WebD[Next.js dashboard demo build]
    Traefik --> ApiD[FastAPI api-gateway DEMO_MODE=true]
    WebD --> ApiD
  end

  subgraph stack [Demo Stack same in both]
    ApiD --> KCd[Keycloak realm aiops-demo]
    ApiD --> VaultD[Vault dev mode demo paths]
    ApiD --> PG[(Postgres demo DB)]
    ApiD --> Redis[(Redis demo)]
    ApiD --> Neo4j[(Neo4j demo)]
    ApiD --> OPA[OPA]
    ApiD --> Fix[Fake LLM service]
    ApiD --> ConnD[Demo Connectors github-demo k8s-demo etc]
  end

  Reset[Reset button super_admin only] --> ApiD
```



The demo stack is a sibling of the prod stack — same images and code, but launched through a separate compose project (`aiops-demo`) with its own `.env.demo`, port range, volumes, Keycloak realm, and database name. The only code added to the production paths is opt-in (registry entries, a `settings.demo_mode` flag, and a few demo-only routers gated by env).

---

## 3. File and environment isolation (the safety rail)

Everything demo-specific lives under a dedicated folder so it can never be accidentally rolled into a prod deploy.


| Path                                                   | Purpose                                                                                                                                                                 |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `infra/demo/docker-compose.demo.yml`                   | Sibling compose; sets `COMPOSE_PROJECT_NAME=aiops-demo`, port offset (3100/8100/8180/8280/5532/6479/7574/7787) and volumes prefixed `aiops-demo-*`                      |
| `infra/demo/.env.demo.example`                         | Demo defaults: `API_ENV=demo`, `DEMO_MODE=true`, `MOCK_CONNECTORS=true`, `MOCK_LLM=true`, separate DB/realm                                                             |
| `infra/demo/keycloak/realm-aiops-demo.json`            | Realm `aiops-demo`, four pre-enrolled users with permanent (non-temporary) passwords, MFA pre-seeded TOTP secret so admin/superadmin can demo MFA without QR enrollment |
| `infra/demo/vault/init-demo.sh`                        | Demo Vault paths under `secret/demo/*`; never writes to `secret/*`                                                                                                      |
| `infra/demo/postgres/init-demo.sql`                    | Creates `aiops_demo` DB and role                                                                                                                                        |
| `infra/demo/fixtures/`                                 | JSON fixtures consumed by demo connectors and seed scripts                                                                                                              |
| `infra/helm/aiops-platform/values-demo.yaml`           | Helm values overlay for the hosted demo cluster (separate namespace `aiops-demo`, separate ingress host, `featureGates` opens everything)                               |
| `services/connectors/src/aiops_connectors/demo/`       | `*_demo.py` connector variants (one per real connector)                                                                                                                 |
| `services/api-gateway/src/api_gateway/routers/demo.py` | `/api/v1/demo/*` admin endpoints (reset, seed, scenarios) — only mounted when `settings.demo_mode=True`                                                                 |
| `scripts/demo/`                                        | `demo-up.sh`, `demo-down.sh`, `seed_demo_scenario.py`, `simulate_incident.py`, `simulate_cost_spike.py`, `reset_demo.py`                                                |
| `apps/web/src/components/demo/`                        | DemoBanner, DemoCredentialsCard, ScenarioLauncher (rendered only when API reports `demo_mode: true`)                                                                    |
| `docs/demo/`                                           | `DEMO_PLAYBOOK.md`, `DEMO_SCRIPT.md` (sales narrative), `DEMO_RESET.md`                                                                                                 |


A new top-level rule: anything containing `DEMO_MODE=true` or path matching `infra/demo/**` is excluded from production Helm and CI image promotion via existing `.dockerignore` plus a new `infra/demo/.helmignore`.

---

## 4. Code changes (production-safe, opt-in)

### 4.1 Settings flags

Extend `[services/api-gateway/src/api_gateway/config.py](services/api-gateway/src/api_gateway/config.py)` with three opt-in flags (default `False`):

- `demo_mode: bool = False` — exposes `/api/v1/demo/*`, `GET /api/v1/info` returns `{"demo": true, ...}` so the UI can show the banner, and disables real outbound writes from connectors as a belt-and-braces.
- `mock_connectors: bool = False` — when true, `create_connector` from registry transparently redirects real connector types to their `*_demo` variant (see §4.2).
- `mock_llm: bool = False` — LiteLLM callbacks short-circuit to the in-process fake provider (see §4.4).

All three are wired through `Settings` and read from `.env.demo`. Default prod behavior is unchanged.

### 4.2 Demo connector variants (chosen approach)

Add `services/connectors/src/aiops_connectors/demo/` with one mock per real connector (start with the 10 demo-visible ones and stub the rest as “coming soon” shells so the catalog still lists 31):

- `github_demo.py`, `kubernetes_demo.py`, `prometheus_demo.py`, `pagerduty_demo.py`, `slack_demo.py` (Phase 1 visible)
- `aws_demo.py`, `datadog_demo.py`, `argocd_demo.py`, `jira_demo.py`, `trivy_demo.py` (Phase 2 visible)
- One-class “PlaceholderDemoConnector” reused for the rest, returning fixture data scoped per type.

Each demo connector inherits `BaseConnector`, reads from `infra/demo/fixtures/<connector>.json`, supports the same `authenticate/health_check/list_capabilities/execute` contract, and returns ActionResults that include believable identifiers (`workflow_run_id=demo-7421`, pod names, alert ids). Crucially, demo connectors implement WRITE actions too: `trigger_workflow` advances a fixture state machine so the “before/after” shows up across subsequent reads (drives the agent read–write story).

Registry change in `[services/connectors/src/aiops_connectors/registry.py](services/connectors/src/aiops_connectors/registry.py)`: add an alternate `DEMO_CONNECTOR_TYPES` map and a helper `resolve_connector_cls(type, demo_mode)` that picks the demo class when `settings.mock_connectors`. No existing call sites change.

### 4.3 Orchestrator actually executes connectors in demo

Current `_execute` in `[services/orchestrator/src/aiops_orchestrator/graph.py](services/orchestrator/src/aiops_orchestrator/graph.py)` returns a hard-coded `{"executed": True, ...}`. For a believable demo, evolve it to walk `plan["steps"]` and, when the step has `action` + `params` and a connector is bound to the agent, invoke `ConnectorService.execute_action`. Wrap in try/except so failures still complete the state machine. In production this is also an upgrade (currently stubbed), so this becomes a real product improvement gated by feature flag `EXECUTE_CONNECTOR_STEPS` (default off in prod, on in demo) to avoid surprising existing customers.

### 4.4 Mock LLM provider

New `services/api-gateway/src/api_gateway/services/llm_fake.py` returning canned, scenario-aware recommendations and synthesized token/cost numbers, so `/llm` summary, prompt-hash audit, and cost trend look populated. When `MOCK_LLM=true`, `register_litellm_callbacks` registers a routing wrapper that bypasses LiteLLM transport. Super_admin can flip a runtime setting `POST /api/v1/demo/llm/use-real` to swap to real provider mid-demo (defaults to mock).

### 4.5 Demo API endpoints (gated by `settings.demo_mode`)

`services/api-gateway/src/api_gateway/routers/demo.py`:


| Endpoint                                   | Role        | Purpose                                                                                                          |
| ------------------------------------------ | ----------- | ---------------------------------------------------------------------------------------------------------------- |
| `GET /api/v1/info`                         | public      | Returns `{demo: bool, scenario: str, version, tenant_id}` so UI shows banner                                     |
| `POST /api/v1/demo/reset`                  | super_admin | Truncates demo tables, re-runs seeds, wipes demo Vault path, no-op for prod (refuses if `demo_mode=false`)       |
| `POST /api/v1/demo/scenarios/{name}/start` | admin       | Triggers scripted narratives: `cicd_failure`, `prod_incident`, `cost_spike`, `security_vuln`, `compliance_audit` |
| `POST /api/v1/demo/llm/use-real`           | super_admin | Toggle mock LLM off for live demo                                                                                |
| `GET /api/v1/demo/tenant`                  | any auth    | Returns current session’s demo tenant_id (for hosted)                                                            |


### 4.6 Tenant-per-session isolation (hosted only)

For the hosted demo, every login is assigned a fresh `tenant_id` (derived from Keycloak `sub` + login epoch). All multi-row queries in agents, audit, activity, knowledge graph, LLM, and approvals get a `tenant_id` filter via a SQLAlchemy event listener configured only when `demo_mode=true` (no schema change in prod — add a nullable `tenant_id` column on existing tables in a new Alembic migration `003_demo_tenant_id` that defaults to `NULL` in prod and is set by middleware only in demo). A nightly job inside the demo namespace purges tenants idle > 4h.

### 4.7 UI changes (web app only when demo mode is on)

In `[apps/web/src/lib/api.ts](apps/web/src/lib/api.ts)` add `fetchInfo()` and a top-of-tree provider that loads it once. New components:

- `DemoBanner` — sticky top bar “You are using the Purplehornbill DEMO environment — all data is simulated.”
- `DemoCredentialsCard` — login page widget listing the four demo users with one-click “Fill credentials” buttons.
- `ScenarioLauncher` — a `/demo` route only visible to operator+; cards labeled “Trigger CI failure”, “Page incident”, “Run cost analysis”, etc. that POST to `/api/v1/demo/scenarios/*` then deep-link to the relevant dashboard page.
- Tenant chip in the header showing tenant_id and a “Reset my demo” button visible only to super_admin.

The marketing site at `apps/website` gets a single new CTA on the homepage: **“Try the live demo →”** linking to the hosted URL.

### 4.8 Demo Engineer Control Panel

A dedicated console at `/demo/console` (web) backed by `/api/v1/demo/control/`* (API) that lets the sales/demo engineer **alter demo parameters live** during a presentation, without touching code, env files, or restarting the stack. It is hidden in production (route 404s when `info.demo=false`) and gated to a new realm role `demo_engineer` (auto-granted to `super_admin`).

#### 4.8.1 Backing state model

All overrides live in a single Redis key `demo:control:state` (JSON), authoritative across replicas of the API. A SQLAlchemy snapshot to `demo_control_state` table (demo DB only) gives durability across container restarts. State shape:

```
{
  "scenario":   { "active": "cicd_failure" | null, "paused": false, "current_step": 3 },
  "connectors": { "<connector_id>": { "force_status": "healthy|degraded|unhealthy",
                                       "latency_ms": 0, "error_rate": 0.0, "mode": "mock|real" } },
  "agents":     { "<agent_id>":     { "mode_override": "advisory|supervised|autonomous",
                                       "confidence_override": 0.62, "force_outcome": "success|failure|approval" } },
  "llm":        { "mode": "mock|real", "next_canned_response": "...", "latency_ms": 800,
                   "inject_cost_usd": 12.40, "inject_token_count": 5400 },
  "branding":   { "client_name": "Acme Corp", "theme_preset": "enterprise-blue",
                   "hide_banner": false, "logo_url": "..." },
  "rbac":       { "impersonate_user": "operator" | null },
  "feature_gates": { "fine_tuning": true, "sso_saml": true, ... },
  "audit":      { "tamper_injected": false },
  "time":       { "offset_seconds": -86400 }   // shift "now" for demo freshness
}
```

A SQLAlchemy/middleware shim consults this state on each request (cached for 5s) so overrides take effect without a process restart.

#### 4.8.2 Backend endpoints (all require `demo_engineer` role)


| Method  | Path                                                | Effect                                                                                                                      |
| ------- | --------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `GET`   | `/api/v1/demo/control/state`                        | Returns the full state JSON                                                                                                 |
| `PATCH` | `/api/v1/demo/control/state`                        | Deep-merge updates and broadcasts over WebSocket                                                                            |
| `POST`  | `/api/v1/demo/control/scenarios/{name}/start`       | Start a scripted scenario                                                                                                   |
| `POST`  | `/api/v1/demo/control/scenarios/pause`              | Pause the scenario between steps (allows narrating)                                                                         |
| `POST`  | `/api/v1/demo/control/scenarios/step`               | Advance one beat (great for live presenting)                                                                                |
| `POST`  | `/api/v1/demo/control/scenarios/replay`             | Re-run the last scenario from scratch                                                                                       |
| `POST`  | `/api/v1/demo/control/connectors/{id}/force-status` | Set healthy/degraded/unhealthy                                                                                              |
| `POST`  | `/api/v1/demo/control/connectors/{id}/flip-mode`    | Toggle a single connector to real or mock                                                                                   |
| `POST`  | `/api/v1/demo/control/agents/{id}/override`         | Set mode/confidence/outcome override                                                                                        |
| `POST`  | `/api/v1/demo/control/llm/next-response`            | Pin the next LLM response text/cost/latency                                                                                 |
| `POST`  | `/api/v1/demo/control/llm/inject-cost-spike`        | Insert a realistic high-cost interaction                                                                                    |
| `POST`  | `/api/v1/demo/control/audit/inject-tamper`          | Break the audit hash chain on purpose (then `/audit/verify` fails — useful to demo integrity detection); auto-revert toggle |
| `POST`  | `/api/v1/demo/control/feature-gates`                | Toggle modules live (`fine_tuning`, `sso_saml`, `air_gapped_mode`, etc.)                                                    |
| `POST`  | `/api/v1/demo/control/rbac/impersonate`             | Mint a short-lived JWT for `viewer/operator/admin/super_admin` (audit-logged, demo realm only)                              |
| `POST`  | `/api/v1/demo/control/branding`                     | Set client name, theme preset, hide banner                                                                                  |
| `POST`  | `/api/v1/demo/control/time/offset`                  | Shift the platform's "now" used in seeded data, so demos always look "today"                                                |
| `POST`  | `/api/v1/demo/control/reset/{scope}`                | Granular reset: `all`, `audit`, `kg`, `llm`, `approvals`, `agents`, `connectors`                                            |
| `WS`    | `/api/v1/demo/control/stream`                       | Live state updates to the console UI                                                                                        |


Every control action records an audit event with `actor_type=demo_engineer` so the demo itself remains observable in `/audit`. In prod (`demo_mode=false`) the entire router is not mounted.

#### 4.8.3 Where overrides take effect

- **Connector force-status / latency**: `ConnectorService.test_connector` and `execute_action` read overrides before each call and inject the configured status or `asyncio.sleep`.
- **Agent confidence override**: `_plan` in `services/orchestrator/src/aiops_orchestrator/graph.py` replaces `confidence_score` with the override if present for that agent_id, so a single click can push a task below 0.85 and trigger approval routing live.
- **Agent mode override**: short-circuits the DB read in `AgentRuntimeService.run_task`.
- **LLM next-canned-response**: the fake provider reads and consumes the override.
- **Feature gates**: existing `/api/v1/enterprise/modules/{id}` is reused under the hood; the control panel is a friendlier wrapper.
- **Impersonation**: calls Keycloak token-exchange against the demo realm (token-exchange is enabled only in the demo realm).

#### 4.8.4 UI (`/demo/console`)

A full-page console in `apps/web/src/app/(dashboard)/demo/console/page.tsx`, organized as tabs in a left rail (so the demo engineer can keep it on a second monitor while presenting the main dashboard on the primary):


| Tab               | Controls                                                                                                                                                                               |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Scenarios**     | Start / Pause / Step / Replay buttons for each of the 5 scripted scenarios with a progress bar and step description                                                                    |
| **Connectors**    | Table of all connectors, columns for status pill, latency slider (0–5000ms), error-rate slider (0–100%), mock/real toggle, "Reset fixture" button                                      |
| **Agents**        | Per-agent mode dropdown, confidence override slider (0.0–1.0) with a live preview of routing decision ("would: recommend / await_approval / execute / reject"), force-outcome dropdown |
| **LLM**           | Mock/real toggle, next-canned-response textarea, latency slider, inject-cost-spike button, current spend gauge                                                                         |
| **RBAC**          | Quick "Login as viewer/operator/admin/super_admin" buttons (impersonate), MFA seed copy button, current user chip                                                                      |
| **Branding**      | Client-name input (renders in dashboard header so the screenshot says "Demo for Acme Corp"), theme preset dropdown, hide-banner toggle for screen recordings, logo URL                 |
| **Feature Gates** | Toggle list of all 14 modules from §15.2 of the manual so the engineer can show a Starter → Pro → Enterprise progression live                                                          |
| **Audit**         | "Inject tamper" button (auto-reverts after 60s), "Verify chain" shortcut, "Truncate audit (demo only)"                                                                                 |
| **Time**          | Slider to set the "now" offset (−7d ... +1d) so seeded events look fresh                                                                                                               |
| **Reset**         | Granular reset radio (all / audit / kg / llm / approvals / agents / connectors) + confirm modal                                                                                        |


Quality-of-life:

- A keyboard shortcut (`Cmd/Ctrl + .`) toggles the entire console to a minimized floating pill in the corner so it stays accessible during screen sharing without dominating the screen.
- A "Copy demo state JSON" button so a sales engineer can paste their exact pre-set into a colleague's session.
- A "Save preset" feature stores named state snapshots (e.g., "Acme Corp pre-meeting", "Healthcare buyer", "Air-gapped story") into the demo DB; one-click apply.
- Live WebSocket updates so two engineers running the demo together see each other's changes.

#### 4.8.5 Security and prod isolation

- The router is registered in `main.py` **only if** `settings.demo_mode is True`. There is no path to reach it from a prod image.
- The `demo_engineer` realm role exists only in the `aiops-demo` Keycloak realm. The production realm file is unchanged, so even if a prod build accidentally exposed the route, no user would carry the role.
- All control actions audit-log to the demo DB. A pytest asserts: (a) `from api_gateway.routers.demo_control import router` raises ImportError when `demo_mode=False`; (b) the prod Helm `values.yaml` does not set `DEMO_MODE`; (c) `demo_engineer` role does not appear in `infra/keycloak/realm-aiops.json`.

### 4.9 Seeded demo data

`scripts/demo/seed_demo.py` (re-runnable, idempotent) populates:

- All 8 agents in `staging` env, one in each mode (Advisory/Supervised/Autonomous) so promotion UI is visible.
- 10 representative connectors created and pre-tested (green health).
- ~50 audit events spanning 14 days so the chart isn’t empty + an intentional `agent.task.executed` with confidence 0.92.
- A pending approval task (CI/CD agent in Supervised mode awaiting human action).
- Knowledge graph with 12 services, 18 edges, two recent deployments and one incident.
- ~40 LLM interactions across providers and models showing cost trend.
- One in-flight DSR (GDPR access) for the compliance dashboard.
- Compliance evidence with mixed “collected/pending” statuses.
- One scheduled report.

### 4.10 Keycloak demo realm

`infra/demo/keycloak/realm-aiops-demo.json` based on prod realm with these changes:

- Realm name `aiops-demo`, display name “Purplehornbill Demo”.
- Users `superadmin@demo`, `admin@demo`, `operator@demo`, `viewer@demo` with **non-temporary** passwords and `requiredActions: []` so logins are friction-free.
- `admin` and `superadmin` get a pre-loaded TOTP secret (`JBSWY3DPEHPK3PXP`) plus a chip in `DemoCredentialsCard` that says “MFA code for any 30s window” and links to `https://totp.app.link/<secret>` so the demo audience can install it and watch the MFA flow without first enrolling.
- Brute-force protection relaxed (failureFactor=50) to survive repeated demos.
- Redirect URIs include `https://demo.purplehornbill.com/`* and `http://localhost:3100/*`.

---

## 5. Local sales kit (laptop flavor)

`scripts/demo/demo-up.sh` (idempotent, ~3 min cold start):

1. Copies `infra/demo/.env.demo.example` → `infra/demo/.env.demo` if missing.
2. Runs `docker compose --project-name aiops-demo -f infra/demo/docker-compose.demo.yml --env-file infra/demo/.env.demo up -d`.
3. Waits for `/health` then runs Alembic against the demo DB.
4. Imports the demo Keycloak realm (already loaded by the compose `--import-realm`).
5. Runs `uv run python scripts/demo/seed_demo.py`.
6. Prints a colored banner:

```
   Dashboard: http://localhost:3100
   API:       http://localhost:8100
   Keycloak:  http://localhost:8180
   Logins:    superadmin/SuperAdminDemo!  admin/AdminDemo!  operator/OperatorDemo!  viewer/ViewerDemo!
   MFA seed:  JBSWY3DPEHPK3PXP (add to Authenticator app)
   Scenarios: open /demo in the dashboard
   

```

`scripts/demo/demo-down.sh` runs `down -v` to fully wipe demo volumes without touching production.

A new `make demo-up`, `make demo-down`, `make demo-reset` are added to `[Makefile](Makefile)` (composing the existing patterns — they DO NOT replace `make up` or `make down`).

---

## 6. Hosted demo flavor


| Concern     | Choice                                                                                                                                                                                                                                                   |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Domain      | `demo.purplehornbill.com` (Cloudflare, separate from `app.purplehornbill.com` if/when prod ships)                                                                                                                                                        |
| Cluster     | Dedicated k3s/EKS namespace `aiops-demo` — never co-tenanted with production                                                                                                                                                                             |
| Helm        | `infra/helm/aiops-platform/values-demo.yaml` with `image.tag=demo-<sha>`, `featureGates.*=true`, `apiGateway.env.DEMO_MODE=true`, `MOCK_CONNECTORS=true`, `MOCK_LLM=true`, ingress host, cert-manager TLS                                                |
| Secrets     | All sandbox-only (`demo-root-token`-style values rotated weekly via GitHub Actions); no real Slack/LLM keys                                                                                                                                              |
| Cron        | Two CronJobs: `tenant-gc` every 30 min purges tenants idle > 4h, `nightly-reseed` 02:00 UTC re-runs `seed_demo.py` and re-imports the realm                                                                                                              |
| Rate limits | Traefik middleware caps requests/min per IP so anonymous probing can’t starve genuine prospects                                                                                                                                                          |
| CI deploy   | New GH Actions workflow `.github/workflows/demo-deploy.yml` triggered on tag `demo-*` or manual dispatch; builds image, pushes, runs `helm upgrade --install` with `values-demo.yaml`; gated by environment protection rules so it cannot deploy to prod |


The hosted demo never reuses production credentials, secrets, DB, or buckets. Even the container image tag is namespaced (`ghcr.io/<org>/aiops-api-gateway:demo-<sha>`) so there is zero chance of pushing a prod image into demo or vice versa.

---

## 7. Role, RBAC, and read–write story (what the client sees)


| Role                                | Demo can do                                                                                                                                                                                         | Demo cannot do                                                 |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| viewer                              | Browse dashboard, audit, reports, knowledge graph                                                                                                                                                   | Approve, execute, change settings, see Vault                   |
| operator                            | Run a CI/CD task in Supervised mode → see it hit Approvals → approve from Slack-style modal or dashboard → watch demo connector advance fixture state → audit row + activity event + KG edge appear | Promote agents, manage users, change residency/feature gates   |
| admin                               | All operator + start/stop/promote agents (Advisory → Supervised → Autonomous), create connectors via wizard, manage users in `/settings/users`, schedule reports                                    | Toggle residency=air-gapped, feature gates, retention policies |
| super_admin                         | Everything + `/demo` scenario launcher + reset tenant + flip mock-LLM to real                                                                                                                       | (no restriction)                                               |
| **demo_engineer** (demo realm only) | All super_admin + the full `/demo/console` Control Panel (alter connector health, agent confidence, LLM responses, feature gates, branding, time, presets, scenario step-through)                   | Cannot exist in prod realm — pytest asserts                    |


The demo deliberately exercises **read AND write** through demo connectors: e.g. operator clicks Approve → API calls `KubernetesDemoConnector.execute("rollout_restart", ...)` → fixture state advances → next read shows the new pod template hash. Audit chain verification on `/audit` will show the executed action.

---

## 8. Sales narrative scripts (drive an end-to-end story)

Implemented in `scripts/demo/scenarios/`:

- **cicd_failure** — Pushes a fake commit fixture, simulates GitHub workflow failure, CI/CD agent diagnoses lint error, generates recommendation in Advisory; promote it to Supervised, approve, watch redeploy.
- **prod_incident** — Prometheus alert fires → Monitoring agent correlates with KG → opens PagerDuty fixture incident → Slack-style approval to scale K8s deployment → KG impact view shows blast radius shrinking.
- **cost_spike** — Cost agent surfaces a 38% spike on AWS sandbox account → recommends rightsizing → admin approves.
- **security_vuln** — Trivy demo connector reports a CVE → Security agent opens Jira fixture ticket → confidence below 0.85 in production forces approval.
- **compliance_audit** — Trigger evidence collection, run audit chain verify, open a DSR, export PDF.

Each scenario is one HTTP call (`POST /api/v1/demo/scenarios/{name}/start`) so it can be launched live, scripted via REST, or via the `/demo` UI page.

---

## 9. Tech-stack reshaping summary

Nothing is replaced; everything is supplemented behind flags.


| Layer                      | Production today                     | Demo addition                                                                                                                                                                                                                                                                                   |
| -------------------------- | ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Web (`apps/web`)           | Next.js 15                           | `DemoBanner`, `DemoCredentialsCard`, `/demo` scenario page, `**/demo/console` Control Panel** (Scenarios / Connectors / Agents / LLM / RBAC / Branding / Feature Gates / Audit / Time / Reset tabs with WS live state), all rendered conditionally on `info.demo`                               |
| Marketing (`apps/website`) | Next.js + Cloudflare Pages           | New “Try live demo” CTA                                                                                                                                                                                                                                                                         |
| API gateway                | FastAPI                              | Three new settings, `routers/demo.py` + `**routers/demo_control.py`** (state CRUD, overrides, presets, impersonation, time-travel, granular reset, WS stream), optional tenant_id filter, optional connector step execution; Redis-backed `demo:control:state` consulted by middleware/services |
| Orchestrator               | LangGraph (stubbed _execute)         | Real connector invocation in `_execute` behind `EXECUTE_CONNECTOR_STEPS` flag                                                                                                                                                                                                                   |
| Connectors                 | 31 real                              | 31 `_demo` siblings reading fixtures; same contract                                                                                                                                                                                                                                             |
| LLM                        | LiteLLM → real providers             | LiteLLM → in-process fake when `MOCK_LLM=true`                                                                                                                                                                                                                                                  |
| Keycloak                   | realm `aiops`                        | additional realm file `aiops-demo`, only imported by demo compose                                                                                                                                                                                                                               |
| Vault                      | KV v2 + Transit at `secret/*`        | demo writes only under `secret/demo/*`; transit key `demo-tenant-key`                                                                                                                                                                                                                           |
| Postgres                   | `aiops` DB                           | `aiops_demo` DB on demo port 5532 + new `tenant_id` nullable column                                                                                                                                                                                                                             |
| Redis / Neo4j / Qdrant     | shared by service                    | separate containers under `aiops-demo` project on offset ports                                                                                                                                                                                                                                  |
| OPA                        | unchanged                            | unchanged (policies already allow Advisory recommendations everywhere)                                                                                                                                                                                                                          |
| CI                         | `.github/workflows/ci.yml`           | new `demo-deploy.yml` gated behind GH environment `demo`                                                                                                                                                                                                                                        |
| Helm                       | values.yaml, on-prem, aws, airgapped | new `values-demo.yaml`                                                                                                                                                                                                                                                                          |
| Docs                       | platform manual                      | `docs/demo/DEMO_PLAYBOOK.md`, `DEMO_SCRIPT.md`, `DEMO_RESET.md`                                                                                                                                                                                                                                 |


---

## 10. Risks and mitigations


| Risk                                                    | Mitigation                                                                                                                                                                                                                                                                                      |
| ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Demo data leaks into prod build                         | Separate compose project, env file, Vault paths, DB name, image tag, helm values; CI environment protection on demo workflow; `infra/demo/.helmignore`                                                                                                                                          |
| Demo connectors accidentally promoted to prod           | Demo classes live in `aiops_connectors.demo` subpackage; registry only resolves them when `mock_connectors=true`; unit test asserts production registry has zero `*_demo` types                                                                                                                 |
| Real LLM key burnt during a demo                        | Default `MOCK_LLM=true`; real-LLM toggle requires super_admin + records audit event with cost cap pre-set; demo realm key budget ≤ $5/day enforced by callback                                                                                                                                  |
| Prospects see each other’s data on hosted demo          | tenant_per_session middleware + global SQLAlchemy filter; tenant chip in header; nightly reseed                                                                                                                                                                                                 |
| MFA breaks demo flow                                    | Realm has pre-enrolled TOTP secret displayed on login screen for admin/superadmin; viewer/operator unchanged                                                                                                                                                                                    |
| Brute-force lockouts mid-demo                           | Realm `failureFactor=50` and `maxFailureWaitSeconds=60` for demo realm only                                                                                                                                                                                                                     |
| Audit chain corruption from reset                       | `reset_demo.py` truncates audit table with `ALTER TABLE audit_log DISABLE TRIGGER ALL`, re-seeds, then re-enables; production audit table never touched                                                                                                                                         |
| Control Panel becomes a back-door if shipped to prod    | Router module only imported when `settings.demo_mode=True`; pytest asserts the import path is missing from the prod image; `demo_engineer` role exists only in the demo realm file; UI route guard on `info.demo=true`; impersonation token-exchange is enabled only on the demo Keycloak realm |
| Engineer accidentally leaves overrides on between demos | `demo_control_state` resets to defaults on each scenario start; "Reset Console State" button on the panel; control state TTL of 4h in Redis matches the tenant-GC cadence                                                                                                                       |


---

## 11. Rollout sequencing

1. Land flags + Keycloak realm + compose + Makefile targets (foundation).
2. Land mock connectors + fixture loader + registry resolver.
3. Land mock LLM + `/demo` API + tenant_id middleware.
4. Land seed script and 5 scenarios.
5. Land UI banner, credentials card, scenario launcher, reset chip.
6. **Land Demo Engineer Control Panel** — `routers/demo_control.py` + Redis state + `/demo/console` UI with all tabs and WS live updates.
7. Land Helm `values-demo.yaml`, demo deploy workflow, Cloudflare DNS + cert.
8. Land `docs/demo/`* playbook, sales script, **and Control Panel operator guide** (`DEMO_CONSOLE.md`).
9. Hardening pass: rate limit, brute-force tune, cost cap, nightly cron, control-panel preset seed pack.

---

## 12. Acceptance checklist (what “done” looks like)

- [x] `make demo-up` on a fresh laptop yields a working demo at `http://localhost:3100` in < 5 minutes with no prod artifacts touched.
- [ ] `make up` (production-style stack) still works untouched alongside `make demo-up` (no port or volume collisions).
- [ ] All four demo users can log in; admin/superadmin can complete MFA with the seeded TOTP.
- [ ] Every dashboard page (`/dashboard`, `/agents`, `/connectors`, `/approvals`, `/activity`, `/knowledge-graph`, `/llm`, `/audit`, `/compliance`, `/reports`, `/settings/`*) renders with non-empty seeded data.
- [ ] All 5 scenarios complete end-to-end and update audit log, activity feed, knowledge graph, and approvals.
- [ ] `GET /api/v1/audit/verify` returns valid chain after any scenario.
- [ ] `POST /api/v1/demo/reset` (super_admin) resets the demo within 30 seconds; rerunning a scenario works after reset.
- [ ] Hosted demo at `demo.purplehornbill.com` serves the same UX with TLS, tenant-per-session, and the demo banner.
- [ ] CI workflow proves the production image build still passes and contains no `*_demo` connector classes, no `demo_mode=true` env defaults, no `routers/demo_control.py` import, and no `demo_engineer` role in the production realm file.
- [ ] `docs/demo/DEMO_SCRIPT.md` contains a 15-minute live narrative a sales engineer can read aloud.
- [ ] `/demo/console` Control Panel: every tab loads and a `demo_engineer` can (a) force a connector unhealthy and see Approvals reflect the new confidence, (b) override an agent's confidence below 0.85 to trigger an approval flow live, (c) pin an LLM response, (d) impersonate any of the four roles in one click, (e) flip a feature gate and see the matching settings page change, (f) inject an audit-chain tamper and see `/audit/verify` fail then auto-recover, (g) save and re-apply a named preset.