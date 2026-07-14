# Demo Operation Manual

Step-by-step guide for running the Purplehornbill AIOps demo from first boot through teardown. Use this document as the primary reference for sales engineers, solutions architects, and anyone operating the demo environment.

**Related documents**

| Document | Use when |
|----------|----------|
| [DEMO_SCRIPT.md](./DEMO_SCRIPT.md) | You need a 15-minute word-for-word narrative |
| [DEMO_PLAYBOOK.md](./DEMO_PLAYBOOK.md) | Quick reference and cheat sheets |
| [DEMO_RESET.md](./DEMO_RESET.md) | Reset-only procedures |
| [ACCEPTANCE_CHECKLIST.md](./ACCEPTANCE_CHECKLIST.md) | Verifying the environment is “done” |

---

## Table of contents

1. [What you are operating](#1-what-you-are-operating)
2. [Prerequisites](#2-prerequisites)
3. [Starting the demo (local laptop kit)](#3-starting-the-demo-local-laptop-kit)
4. [Starting the demo (hosted)](#4-starting-the-demo-hosted)
5. [Verifying the environment](#5-verifying-the-environment)
6. [Before the session (pre-flight)](#6-before-the-session-pre-flight)
7. [Logging in and roles](#7-logging-in-and-roles)
8. [Running a demo session](#8-running-a-demo-session)
9. [Varying parameters to show platform behaviour](#9-varying-parameters-to-show-platform-behaviour)
10. [Scripted scenarios](#10-scripted-scenarios)
11. [Ending the session gracefully](#11-ending-the-session-gracefully)
12. [Clearing data for the next run](#12-clearing-data-for-the-next-run)
13. [Stopping and shutting down](#13-stopping-and-shutting-down)
14. [Troubleshooting](#14-troubleshooting)
15. [Quick reference tables](#15-quick-reference-tables)

---

## 1. What you are operating

The demo is a **full product stack** with simulated backends:

- Real UI, auth, RBAC, agents, approvals, audit chain, knowledge graph, LLM observability, compliance
- **Mock connectors** and **mock LLM** (no real GitHub, K8s, or provider API calls by default)
- Optional **real LLM** toggle for advanced demos (super_admin / demo_engineer)

Two deployment flavors share the same code:

| Flavor | Typical URL | Isolation |
|--------|-------------|-----------|
| **Local sales kit** | http://localhost:3100 | Docker project `aiops-demo`, offset ports, DB `aiops_demo` |
| **Hosted demo** | https://demo.purplehornbill.com | Kubernetes namespace `aiops-demo`, tenant-per-session |

Production (`make up`, port 3000/8000, realm `aiops`) can run **alongside** the demo stack without sharing volumes or ports.

---

## 2. Prerequisites

### Local laptop kit

| Requirement | Notes |
|-------------|-------|
| Docker Desktop (or Docker Engine + Compose v2) | ~4 GB RAM free for demo containers |
| Node.js 20+ and pnpm 9+ | Dashboard dev server |
| Python 3.12+ and [uv](https://docs.astral.sh/uv/) | Migrations and seed (invoked by `make demo-up`) |
| Repository cloned | `git clone` … then `make install` once |

First-time setup:

```bash
cd /path/to/AIOps-Orchestration-Platform
make install
```

### Hosted demo

- No local Docker required for presenters
- Browser access to https://demo.purplehornbill.com
- Operations team maintains cluster via `.github/workflows/demo-deploy.yml` (GitHub environment **`demo`**)

### Presenter setup (recommended)

- **Primary screen:** Dashboard (prospect view)
- **Secondary screen:** Demo Engineer Control Panel at `/demo/console`
- Authenticator app with MFA secret `JBSWY3DPEHPK3PXP` (admin/superadmin only)

---

## 3. Starting the demo (local laptop kit)

### Step 1 — Start the demo backend stack

From the repository root:

```bash
make demo-up
```

**What this does (in order):**

1. Copies `infra/demo/.env.demo.example` → `infra/demo/.env.demo` if missing
2. Starts Docker Compose project **`aiops-demo`** (`infra/demo/docker-compose.demo.yml`)
3. Waits for API health at http://localhost:8100/health
4. Runs Alembic migrations against the demo database (port **5532**)
5. Runs `scripts/demo/seed_demo.py` (agents, connectors, audit, approvals, KG, LLM, compliance sample data)
6. Prints a banner with URLs and credentials

**Expected duration:** ~2–5 minutes cold start; ~1 minute if images are cached.

### Step 2 — Start the web dashboard (separate terminal)

The demo compose file does **not** include the Next.js app. Start it pointed at the demo API on port **3100** (matches demo CORS config):

```bash
cd /path/to/AIOps-Orchestration-Platform
NEXT_PUBLIC_API_URL=http://localhost:8100 pnpm --filter @aiops/web dev -- --port 3100
```

Open **http://localhost:3100** in your browser.

> **Port note:** Production dev uses port 3000. Demo uses **3100** so both stacks can run on one laptop without clashing.

### Step 3 — Confirm services (optional)

| Service | URL |
|---------|-----|
| Dashboard | http://localhost:3100 |
| API | http://localhost:8100 |
| API docs (if debug) | http://localhost:8100/docs |
| Keycloak admin | http://localhost:8180 |
| Vault (dev) | http://localhost:8280 |
| Postgres | localhost:**5532** |
| Redis | localhost:**6479** |
| Neo4j browser | http://localhost:**7574** |

### Makefile shortcuts

| Command | Action |
|---------|--------|
| `make demo-up` | Start stack + migrate + seed |
| `make demo-reset` | Wipe volumes and run `demo-up` again (full refresh) |
| `make demo-down` | Stop stack and **remove volumes** |

---

## 4. Starting the demo (hosted)

The hosted environment is deployed by your platform team, not by presenters on a laptop.

1. Open **https://demo.purplehornbill.com**
2. Confirm the amber **demo banner** at the top
3. Each new login receives a **tenant_id** (shown in the header chip) — data is isolated from other prospects on the same cluster

Deploy / upgrade (operators only):

- Workflow: `.github/workflows/demo-deploy.yml`
- Trigger: tag `demo-*` or manual **workflow_dispatch**
- Requires GitHub environment protection: **`demo`**
- Helm values: `infra/helm/aiops-platform/values-demo.yaml`

Automated maintenance on hosted:

| CronJob | Schedule | Purpose |
|---------|----------|---------|
| `tenant-gc` | Every 30 minutes | Remove tenants idle > 4 hours |
| `nightly-reseed` | 02:00 UTC | Re-run seed script |

---

## 5. Verifying the environment

Run these checks before a prospect joins.

### 5.1 API health

```bash
curl -s http://localhost:8100/health
# Hosted: curl -s https://demo.purplehornbill.com/health
```

Expect HTTP 200 and a healthy status payload.

### 5.2 Demo mode flag

```bash
curl -s http://localhost:8100/api/v1/info | jq .
```

Expect:

```json
{
  "demo": true,
  "mock_connectors": true,
  "mock_llm": true,
  ...
}
```

If `"demo": false`, you are **not** on the demo API (wrong URL or env).

### 5.3 Dashboard

1. Open the dashboard URL
2. Confirm the sticky banner: *“You are using the Purplehornbill DEMO environment…”*
3. Log in as **superadmin** / **SuperAdminDemo!**
4. Open **Dashboard**, **Agents**, **Approvals** — data should be non-empty after seed

### 5.4 Control panel access

1. Navigate to **http://localhost:3100/demo/console** (or hosted equivalent)
2. If you see the full console (tabs on the left), you have `demo_engineer` or `super_admin`
3. If 403: wrong role — use superadmin in the demo realm

### 5.5 Audit chain baseline

1. Go to **Audit** → verify chain (or API):

```bash
curl -s "$API_URL/api/v1/audit/verify?limit=100" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Session-ID: $SESSION_ID"
```

Expect `"valid": true` before any tamper demo.

---

## 6. Before the session (pre-flight)

Allow **5–10 minutes** before the call.

| Step | Action |
|------|--------|
| 1 | Run [verification](#5-verifying-the-environment) |
| 2 | Log in as **superadmin**; open `/demo/console` on second monitor |
| 3 | **Reset** if prior session left odd state ([Section 12](#12-clearing-data-for-the-next-run)) |
| 4 | Apply a saved **preset** (e.g. “Acme Corp”) or set **Branding → client name** |
| 5 | For recordings: **Branding → hide banner** |
| 6 | Dry-run one scenario from `/demo`; confirm Approvals and Activity update |
| 7 | Minimize console with **Cmd/Ctrl + `.`** until needed |
| 8 | Close unrelated browser tabs; disable OS notifications |

**Optional API sanity check (super_admin):**

```bash
export API_URL=http://localhost:8100
# Obtain TOKEN and SESSION_ID from browser devtools → Application → sessionStorage
curl -X POST "$API_URL/api/v1/demo/scenarios/cicd_failure/start" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Session-ID: $SESSION_ID"
```

---

## 7. Logging in and roles

### Demo realm credentials (`aiops-demo`)

| Role | Username | Password | MFA |
|------|----------|----------|-----|
| Super Admin | `superadmin` | `SuperAdminDemo!` | Yes (pre-seeded) |
| Admin | `admin` | `AdminDemo!` | Yes (pre-seeded) |
| Operator | `operator` | `OperatorDemo!` | No |
| Viewer | `viewer` | `ViewerDemo!` | No |

**MFA (admin / superadmin):** Secret `JBSWY3DPEHPK3PXP` — [add to Authenticator](https://totp.app.link/JBSWY3DPEHPK3PXP). Use the current 6-digit code at login; no QR enrollment during the call.

The login page shows a **Demo credentials** card (when `demo: true`) with one-click **Fill** buttons.

### What each role can demonstrate

| Role | Show the prospect |
|------|-------------------|
| **viewer** | Read-only dashboards, audit, knowledge graph — no approve, no settings |
| **operator** | Run supervised tasks, **Approval Queue**, execute after approve |
| **admin** | Agent promote (Advisory → Supervised → Autonomous), connectors, users, reports |
| **super_admin** | Scenarios (`/demo`), full reset, feature gates, residency (where enabled) |
| **demo_engineer** | Everything super_admin has **plus** `/demo/console` live overrides |

### Switching roles during a demo

**Recommended:** Sign out → sign in as the target user (cleanest RBAC story).

**From console (RBAC tab):** Records impersonation intent; then sign out and use the credentials shown for viewer/operator/admin/super_admin.

---

## 8. Running a demo session

### 8.1 Recommended screen layout

```
┌─────────────────────────────┐  ┌──────────────────┐
│  PRIMARY — Dashboard        │  │ SECONDARY —      │
│  (prospect line of sight)   │  │ /demo/console    │
│  /agents, /approvals, etc.  │  │ (your controls)  │
└─────────────────────────────┘  └──────────────────┘
```

### 8.2 Typical flow (30–45 min meeting)

1. **Hook** — Banner + isolation story (1 min)
2. **RBAC** — viewer vs operator (3 min)
3. **Scenario** — e.g. CI/CD failure (10 min)
4. **Approvals + audit** — Human-in-the-loop (5 min)
5. **Knowledge graph or LLM** — Depth by persona (5 min)
6. **Enterprise** — Feature gates / compliance (5 min)
7. **Close** — POC next steps (2 min)

Word-for-word script: [DEMO_SCRIPT.md](./DEMO_SCRIPT.md).

### 8.3 Two ways to drive automation

| Method | URL / tool | Best for |
|--------|------------|----------|
| **Scenario launcher** | `/demo` | One-click start + deep-link to the right page |
| **Control panel** | `/demo/console` → Scenarios | Pause / step / replay while narrating |

### 8.4 Pages to show (checklist)

| Page | Path | Minimum role |
|------|------|--------------|
| Dashboard | `/dashboard` | viewer |
| Agents | `/agents` | viewer |
| Approval Queue | `/approvals` | operator |
| Activity Feed | `/activity` | viewer |
| Connectors | `/connectors` | operator |
| Knowledge Graph | `/knowledge-graph` | viewer |
| LLM Observability | `/llm` | viewer |
| Audit Logs | `/audit` | viewer |
| Compliance | `/compliance` | admin |
| Reports | `/reports` | viewer |
| Platform Settings | `/settings/*` | admin |
| Demo scenarios | `/demo` | operator |
| Demo console | `/demo/console` | demo_engineer |

---

## 9. Varying parameters to show platform behaviour

All live overrides are in **Demo Engineer Control Panel** (`/demo/console`). Changes apply within seconds and sync over WebSocket if multiple engineers share a session.

**Keyboard:** **Cmd/Ctrl + `.`** — minimize console to a floating pill during screen share.

### 9.1 Scenarios tab — narrative pacing

| Control | Behaviour you can show |
|---------|------------------------|
| **Start** (cicd_failure, prod_incident, …) | Injects scripted events into fixtures + activity |
| **Pause** | Freezes between beats so you can talk |
| **Next step** | Advances one storyline beat at a time |
| **Replay** | Restarts the active scenario from step 0 |

**When to use:** Prospect wants to understand *sequence* (alert → correlate → approve → heal), not a single screenshot.

### 9.2 Connectors tab — reliability and integrations

| Parameter | Range / values | Platform effect |
|-----------|----------------|-----------------|
| **Force status** | healthy / degraded / unhealthy | Health checks and connector test results reflect override |
| **Latency** | 0–5000 ms | `asyncio.sleep` before connector calls — show slow dependencies |
| **Error rate** | 0–100% | Intermittent failures on execute |
| **Mode** | mock / real | mock uses fixtures; real attempts outbound (demo: still sandbox) |

**Demo ideas:**

- Set GitHub connector **unhealthy** → run agent task → show failure path in Activity
- Add **2000 ms latency** → “What observability looks like when APIs lag”
- Toggle **mock → real** for a single connector when discussing phased rollout

### 9.3 Agents tab — governance and autonomy

| Parameter | Effect |
|-----------|--------|
| **Mode override** | advisory / supervised / autonomous — overrides DB mode for runtime |
| **Confidence override** | 0.0–1.0 — replaces planner confidence (live) |
| **Force outcome** | success / failure / approval — short-circuits task result |
| **Routing preview** | UI shows: recommend / await_approval / execute / reject |

**Confidence thresholds (typical):**

| Confidence | Routing label |
|------------|---------------|
| &lt; 0.50 | reject |
| 0.50 – 0.84 | await_approval |
| 0.85 – 0.91 | recommend |
| ≥ 0.92 | execute (in autonomous contexts) |

**Demo ideas:**

- Set CI/CD agent confidence to **0.72** → new task appears in **Approvals**
- Switch mode **advisory → supervised** live → promote story without reload
- **Force outcome: approval** → predictable queue for screenshot

### 9.4 LLM tab — cost and observability

| Control | Effect |
|---------|--------|
| **Mock / Real** | Mock uses canned responses; real uses configured provider (budget-capped in demo) |
| **Pin next response** | Next agent LLM call returns your exact text |
| **Latency slider** | Artificial delay on fake provider |
| **Inject cost spike** | Adds ~$12.40 / 5400 tokens sample — populates LLM cost charts |

**Demo ideas:**

- Pin: *“Recommend rightsizing m5.xlarge → m5.large; estimated savings $420/mo.”*
- Inject spike → open **LLM Observability** → FinOps storyline

### 9.5 RBAC tab

| Control | Effect |
|---------|--------|
| **Login as …** | Records impersonation; sign in with listed demo user |
| **Copy MFA seed** | Clipboard `JBSWY3DPEHPK3PXP` for admin MFA demo |

### 9.6 Branding tab — white-label story

| Parameter | Effect |
|-----------|--------|
| **Client name** | Shown in dashboard header context (“Demo for Acme Corp”) |
| **Theme preset** | enterprise-blue / healthcare-teal / finance-navy |
| **Hide banner** | Hides demo banner for clean recordings |
| **Logo URL** | Optional logo override when supported |

### 9.7 Feature Gates tab — tier progression

Toggle modules (14 total) to show Starter → Pro → Enterprise without redeploying:

- `cicd_agent`, `monitoring_agent`, `slack_app` (starter-style)
- `knowledge_graph`, `report_engine`, `cost_agent` (pro)
- `sso_saml`, `fine_tuning`, `air_gapped_mode`, `module_marketplace` (enterprise)

**After toggling:** Open **Settings → Features** on the primary screen so the prospect sees the same gates.

### 9.8 Audit tab — integrity

| Control | Effect |
|---------|--------|
| **Inject tamper** | Breaks hash chain deliberately |
| **Verify chain** | Calls `/api/v1/audit/verify` — should fail after tamper |
| **Open audit logs** | Link to `/audit` |

Tamper auto-reverts after ~60 seconds, or use [reset](#12-clearing-data-for-the-next-run).

### 9.9 Time tab — data freshness

| Parameter | Range | Effect |
|-----------|-------|--------|
| **Offset** | −7 days … +1 day | Shifts “now” for seeded timestamps so charts always look current |

**Demo idea:** Set **−1 day** before opening Activity or Audit so the “last 24 hours” view is full.

### 9.10 Presets — repeatability

| Action | How |
|--------|-----|
| **Save preset** | Enter name (e.g. `healthcare-buyer`) → Save |
| **Apply preset** | Click saved name — restores connectors, agents, gates, branding, etc. |
| **Copy state JSON** | Share exact settings with another engineer |

**Workflow:** Build preset once per vertical → apply at start of every call in that vertical.

---

## 10. Scripted scenarios

Launch from **`/demo`** (cards) or **console → Scenarios**.

| Scenario ID | Button label | Story | Suggested next page |
|-------------|--------------|-------|---------------------|
| `cicd_failure` | Trigger CI failure | Lint failure → diagnose → supervised approve → redeploy | `/agents` → `/approvals` |
| `prod_incident` | Page incident | Alert → KG → PagerDuty → scale approval | `/knowledge-graph` → `/approvals` |
| `cost_spike` | Run cost analysis | 38% AWS spike → rightsizing | `/agents` or `/llm` |
| `security_vuln` | Security vulnerability | CVE → Jira → low confidence approval | `/approvals` |
| `compliance_audit` | Compliance audit | Evidence, DSR, audit verify | `/compliance` → `/audit` |

### Step-by-step beats (console Scenarios tab)

**cicd_failure**

1. Start scenario  
2. Step 1 — failing commit / workflow  
3. Step 2 — agent diagnosis  
4. Step 3 — recommendation (Advisory)  
5. Step 4 — promote + approval  
6. Step 5 — fixture shows green deploy  

**prod_incident**

1. Prometheus alert  
2. KG correlation  
3. PagerDuty incident  
4. Approval to scale  
5. Blast radius shrinks  

### API alternative

```bash
curl -X POST "$API_URL/api/v1/demo/scenarios/<name>/start" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Session-ID: $SESSION_ID"
```

---

## 11. Ending the session gracefully

### 11.1 During the last 2 minutes

1. **Stop driving overrides** — Avoid leaving tamper, low confidence, or unhealthy connectors active  
2. **Summarize** — What they saw: RBAC, approvals, audit, optional compliance/LLM  
3. **Reset console** — `/demo/console` → Reset → **Reset console state only** (fast)  
4. **Offer assets** — Playbook PDF, POC checklist, link to hosted demo  

### 11.2 Sign-off checklist (presenter)

| Item | Done? |
|------|-------|
| Prospect questions answered | ☐ |
| Console overrides neutralized | ☐ |
| No tamper flag active (verify audit if unsure) | ☐ |
| Signed out of shared machine (if applicable) | ☐ |
| Full data reset scheduled if next call is soon ([Section 12](#12-clearing-data-for-the-next-run)) | ☐ |

### 11.3 Hosted multi-tenant etiquette

- Prospects on **shared hosted** demo: encourage bookmarking; their **tenant_id** isolates data  
- If they saw “someone else’s” approvals: they need a **fresh login** (new tenant), not a full cluster reset  
- Do **not** run **Reset all** on hosted during business hours unless you are the platform operator  

### 11.4 What to tell the prospect

> “This environment is disposable — every action was on simulated systems. For a POC we connect two real read-only connectors in your staging cluster with the same approval and audit model.”

---

## 12. Clearing data for the next run

Choose the **lightest** reset that fixes the problem.

### Decision tree

```
Need clean slate for next prospect?
├─ YES → Full reset (12.2)
└─ NO → Only console weird?
    ├─ YES → Console state only (12.3)
    └─ NO → Only wrong overrides on agents/connectors?
        └─ YES → Granular reset (12.4)
```

### 12.1 Comparison table

| Method | Scope | Time | Use when |
|--------|-------|------|----------|
| Console → **Reset console state only** | Redis control state | &lt; 5 s | Overrides stuck; data OK |
| Console → **Reset** → `agents` / `connectors` / … | Single subsystem overrides | &lt; 10 s | One tab’s experiments |
| Console → **Reset** → **all** | DB + vault demo paths + seed + console | &lt; 30 s | Wrong approvals/audit/KG after scenario |
| `make demo-reset` (local) | Volumes wiped + full `demo-up` | 2–5 min | Corrupted DB or bad volume state |
| `make demo-down` + `make demo-up` | Same as above | 2–5 min | Nuclear local option |
| Sign out + sign in (hosted) | New tenant only | Instant | Wrong tenant on shared URL |
| Nightly CronJob (hosted) | Full reseed | Automatic | Operator maintenance |

### 12.2 Full reset (local) — recommended between prospects

**Option A — Makefile (wipes volumes):**

```bash
make demo-reset
```

**Option B — UI (keeps volumes, reseeds data):**

1. Log in as **superadmin**  
2. `/demo/console` → **Reset** → select **all** → confirm  
   — or — header **Reset demo** chip (super_admin)  

**Option C — API:**

```bash
curl -X POST "$API_URL/api/v1/demo/reset" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Session-ID: $SESSION_ID"
```

**After full reset:**

1. Re-run [verification](#5-verifying-the-environment)  
2. Confirm audit verify returns **valid**  
3. Re-apply branding preset if needed  

### 12.3 Console state only

`/demo/console` → **Reset** → **Reset console state only**

Clears: scenario pause state, connector force-status, agent confidence overrides, LLM pins, feature gate toggles, branding overrides, time offset.

Does **not** truncate: audit log, agents DB rows, approvals queue contents.

### 12.4 Granular reset (console)

| Scope | Clears |
|-------|--------|
| `audit` | Tamper flag (not full audit table) |
| `kg` | KG-related overrides |
| `llm` | Mock LLM pins and cost injects |
| `approvals` | Approval-related overrides |
| `agents` | Per-agent overrides |
| `connectors` | Force-status / latency / mode overrides |

For an empty audit table or fresh approvals, use **all**.

### 12.5 After specific demo tricks

| You showed | Reset before next call |
|------------|-------------------------|
| Inject audit tamper | **all** or wait 60s + verify chain |
| Confidence 0.72 on multiple agents | **agents** or console state only |
| Unhealthy connectors | **connectors** or console state only |
| Feature gate “everything on” | **all** or re-apply your standard preset |
| Full scenario dry-run | **all** if next prospect needs identical baseline |

---

## 13. Stopping and shutting down

### 13.1 End of day (local) — keep data for tomorrow

1. Stop the web dev server (Ctrl+C in the terminal running Next.js)  
2. Leave Docker running **or** stop without deleting volumes:

```bash
docker compose --project-name aiops-demo \
  -f infra/demo/docker-compose.demo.yml \
  --env-file infra/demo/.env.demo \
  stop
```

Data persists in `aiops-demo-*` volumes.

### 13.2 End of day (local) — free disk space

```bash
make demo-down
```

Removes containers **and volumes**. Next start requires full `make demo-up` + seed.

### 13.3 Do not stop production by mistake

| Stack | Stop command | Project / ports |
|-------|--------------|-----------------|
| **Demo** | `make demo-down` | `aiops-demo`, 3100/8100/5532 |
| **Production dev** | `make down` | default compose, 3000/8000/5432 |

---

## 14. Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Dashboard blank / API errors | Web pointing at wrong API | `NEXT_PUBLIC_API_URL=http://localhost:8100` |
| CORS error on login | Web on wrong port | Use port **3100** for demo web |
| `demo: false` in `/api/v1/info` | Not demo API | Check URL 8100 not 8000 |
| Console 404 | Production build or demo off | Use demo stack / hosted demo URL |
| Console 403 | Missing demo_engineer | Login as superadmin@demo |
| Login fails all users | Keycloak not ready | Wait 60s; check http://localhost:8180 |
| MFA invalid | Wrong secret / clock skew | Use `JBSWY3DPEHPK3PXP`; sync OS time |
| Port already in use | Prod + demo clash | `make down` or change port; demo uses 5532 not 5432 |
| Stale approvals after reset | Partial reset only | Reset **all** |
| `make demo-up` hangs on health | Container failing | `docker logs aiops-demo-api-gateway` |
| Hosted: another prospect’s data | Shared tenant | Sign out; sign in again |
| Verify chain fails unexpectedly | Tamper not reverted | Reset **all** or wait 60s |

### Logs (local)

```bash
docker logs -f aiops-demo-api-gateway
docker logs -f aiops-demo-keycloak
docker logs -f aiops-demo-postgres
```

### Re-seed without wiping volumes

```bash
DATABASE_URL=postgresql+asyncpg://aiops_demo:aiops_demo_password@localhost:5532/aiops_demo \
  uv run python scripts/demo/seed_demo.py
```

---

## 15. Quick reference tables

### Commands

| Task | Command |
|------|---------|
| Start demo stack | `make demo-up` |
| Start dashboard | `NEXT_PUBLIC_API_URL=http://localhost:8100 pnpm --filter @aiops/web dev -- --port 3100` |
| Full reset | `make demo-reset` |
| Stop + wipe | `make demo-down` |

### URLs (local)

| Service | URL |
|---------|-----|
| Dashboard | http://localhost:3100 |
| Demo console | http://localhost:3100/demo/console |
| Scenarios | http://localhost:3100/demo |
| API | http://localhost:8100 |

### Control panel tabs → parameters

| Tab | Key parameters |
|-----|----------------|
| Scenarios | start, pause, step, replay |
| Connectors | status, latency, error %, mock/real |
| Agents | mode, confidence, force outcome |
| LLM | mock/real, pin text, latency, cost spike |
| RBAC | role impersonation, MFA seed |
| Branding | client name, theme, hide banner |
| Feature Gates | 14 module toggles |
| Audit | tamper, verify |
| Time | offset −7d…+1d |
| Reset | all / per-subsystem / console only |

### Confidence → approval demo (fast path)

1. `/demo/console` → **Agents**  
2. CI/CD agent → confidence **0.72**  
3. Primary screen → run or trigger task → **Approvals**  
4. Approve as operator → **Activity** + **Audit**  

---

*Document version: aligns with demo control panel, hosted `values-demo.yaml`, and local `make demo-up` workflow.*
