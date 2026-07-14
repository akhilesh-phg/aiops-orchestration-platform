# AIOps Platform — Demo Setup Guide

## Prerequisites

You need these installed on your machine before starting:

1. **Docker Desktop** — download from [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/). After installing, open it and make sure it says "Docker Desktop is running" in the bottom-left corner. Allocate at least **6 GB RAM** to Docker (Settings → Resources → Memory).

2. **Node.js 20+** — download from [nodejs.org](https://nodejs.org/) (choose the LTS version). Verify with:
   ```
   node --version
   ```

3. **pnpm** — after Node is installed, run:
   ```
   npm install -g pnpm
   ```

---

## Step 1: Install Frontend Dependencies

Open a terminal, navigate to the project folder, and run:

```
cd AIOps\ Orchestration\ Platform
pnpm install
```

This installs the JavaScript dependencies. Python dependencies are handled inside Docker — no local Python or uv required.

---

## Step 2: Start the Demo Backend

```
make demo-up
```

This does several things automatically:
- Builds and starts 8 Docker containers (PostgreSQL, Redis, Neo4j, Vault, OPA, Keycloak, vault-init, API gateway)
- Waits for everything to become healthy
- Runs database migrations inside the API gateway container
- Seeds demo data (8 agents, 10 connectors, audit trail, LLM cost data, a pending approval)

**Wait for the banner** — it takes 2–4 minutes. You'll see:

```
╔══════════════════════════════════════════════════════════════╗
║           Purplehornbill DEMO environment ready              ║
╠══════════════════════════════════════════════════════════════╣
║  Dashboard:  http://localhost:3100  (run: make dev-web-demo)  ║
║  API:         http://localhost:8100                          ║
║  Keycloak:    http://localhost:8180                          ║
║  ...                                                        ║
╚══════════════════════════════════════════════════════════════╝
```

**Troubleshooting:** If it hangs at "Waiting for API health...", check Docker Desktop is running and has enough memory. Run `docker ps` to see if containers are up.

---

## Step 3: Start the Frontend

Open a **second terminal tab** (keep the first one open) and run:

```
make dev-web-demo
```

Wait until you see:

```
✓ Ready in X.Xs
▲ Next.js 15.x
- Local: http://localhost:3100
```

---

## Step 4: Log In

Open your browser to **http://localhost:3100**

You'll see a login page. Use one of these accounts:

| Username | Password | Role |
|----------|----------|------|
| `superadmin` | `SuperAdminDemo!` | Super Admin + Demo Engineer |
| `admin` | `AdminDemo!` | Admin + Demo Engineer |
| `operator` | `OperatorDemo!` | Operator |
| `viewer` | `ViewerDemo!` | Viewer (read-only) |

**Recommended for first demo:** Log in as `superadmin` — this gives access to all features.

---

## Step 5: Explore the Dashboard

Once logged in, you'll see the main dashboard. Here's what to look at:

### Core Pages

| Page | What It Shows |
|------|--------------|
| **Dashboard** (`/`) | Overview — agent status, recent activity, system health |
| **Agents** (`/agents`) | 8 AI agents with mode indicators (Advisory/Supervised/Autonomous) |
| **Connectors** (`/connectors`) | 10 connected tools (GitHub, Kubernetes, Prometheus, etc.) |
| **Activity** (`/activity`) | Real-time event feed |
| **Approvals** (`/approvals`) | Pending human-in-the-loop approval (CI/CD lint fix task) |
| **Audit** (`/audit`) | Immutable hash-chained audit trail (50 entries) |
| **LLM Observatory** (`/llm`) | AI model cost tracking across OpenAI, Anthropic, Google |
| **Knowledge Graph** (`/knowledge-graph`) | Interactive SVG graph of infrastructure relationships |
| **Reports** (`/reports`) | Generated reports and schedules |

### Compliance Pages

| Page | What It Shows |
|------|--------------|
| **Compliance** (`/compliance`) | Control framework overview |
| **EU AI Act** (`/compliance/eu_ai_act`) | Risk classifications, kill switches, FRIA records |
| **Audits** (`/audits`) | Compliance audit evidence collection |

### Settings (superadmin/admin only)

| Page | What It Shows |
|------|--------------|
| **Settings** (`/settings`) | General platform configuration |
| **Users** (`/settings/users`) | User management |
| **Security** (`/settings/security`) | Security policies |
| **Theme** (`/settings/theme`) | Dark/light theme customization |

---

## Step 6: Test the Demo Scenarios

Navigate to **Demo** in the sidebar (or go to `/demo`). This page is only visible to users with the `demo_engineer` role (superadmin and admin).

### Demo Console

Go to `/demo/console` for the full Demo Engineer Control Panel. From here you can:

1. **Launch scenarios** — click one of the 5 pre-built scenarios:
   - **CI/CD Failure** — simulates a GitHub workflow failure with lint error
   - **Production Incident** — Prometheus HighCPU alert triggers PagerDuty
   - **Cost Spike** — 38% AWS spend anomaly detected
   - **Security Vulnerability** — Critical CVE detected by Trivy
   - **Compliance Audit** — Evidence collection workflow

2. **Watch the activity feed** — after launching a scenario, go to Activity (`/activity`) to see the events appear in real-time.

3. **Approve a task** — go to Approvals (`/approvals`) to find the pending "Fix CI lint failure" task. Review the confidence score (0.72) and risk level, then approve or reject it.

### Testing the Approval Flow

This is the key demo flow:

1. Go to **Approvals** → you'll see a pending task from the CI/CD Agent
2. Click into the task to see the recommendation details
3. Note the confidence score and risk level
4. Click **Approve** (or **Reject**)
5. Check the **Audit** page — a new entry appears with your action recorded in the hash chain

---

## Step 7: Test Role-Based Access

Log out and log back in with different users to see how the UI changes:

- **superadmin** — sees everything, including Demo Console and all Settings
- **admin** — sees most things, can manage agents and connectors
- **operator** — can view data and execute agents, but can't change settings
- **viewer** — read-only access, no action buttons visible

---

## Stopping the Demo

When you're done:

1. Press `Ctrl+C` in the frontend terminal
2. In the other terminal, run:
   ```
   make demo-down
   ```
   This stops all containers and removes the data volumes.

### Resetting the Demo

To wipe all data and start fresh (without rebuilding containers):

```
make demo-reset
```

---

## Quick Reference

| Command | What It Does |
|---------|-------------|
| `make demo-up` | Start backend (Docker + DB + seed data) |
| `make dev-web-demo` | Start frontend on port 3100 |
| `make demo-down` | Stop everything and remove data |
| `make demo-reset` | Wipe data and restart from scratch |

| URL | Service |
|-----|---------|
| http://localhost:3100 | Dashboard (frontend) |
| http://localhost:8100 | API Gateway |
| http://localhost:8100/docs | API docs (Swagger) |
| http://localhost:8180 | Keycloak admin (admin/admin) |

---

## Common Issues

**"Waiting for API health..." hangs forever**
- Check Docker Desktop is running: `docker ps`
- Check container logs: `docker logs aiops-demo-api-gateway`
- Ensure ports 5532, 6479, 7574, 8100, 8180, 8182, 8280 are free

**Login fails with 401**
- Keycloak may still be starting (takes up to 60s). Wait and retry.
- Check Keycloak is healthy: open http://localhost:8180

**Dashboard shows no data**
- The seed script runs automatically inside the API gateway container. Check: `curl http://localhost:8100/api/v1/agents` (should return 8 agents)
- Check container logs: `docker logs aiops-demo-api-gateway` — look for "Seeding demo data..." output
- To re-seed, restart: `make demo-down && make demo-up`

**Frontend shows CORS errors**
- Make sure you started with `make dev-web-demo` (port 3100), not `make dev-web` (port 3000)
