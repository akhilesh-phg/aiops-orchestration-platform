# AIOps Orchestration Platform — Platform Manual

**Document version:** 1.0  
**Platform version:** 0.1.0  
**Last updated:** May 2026  
**Classification:** Customer-facing operations and technical documentation

---

## How to use this manual

This manual is written for mixed audiences: people who are new to the platform (“layman” operators) and technical stakeholders who need depth. Use the guide below to find the right sections quickly.

| If you are… | Start with… | Then read… |
|-------------|-------------|------------|
| **CEO / Director / PM (non-technical)** | [§1 Executive overview](#1-executive-overview), [§3 Concepts](#3-platform-concepts-for-everyone), [§6 Dashboard guide](#6-dashboard-user-guide) | [§5 Functionality](#5-platform-functionality-in-detail), [§18 FAQs](#18-frequently-asked-questions-faqs) |
| **DevOps / SRE / Cloud Ops** | [§5 Functionality](#5-platform-functionality-in-detail), [§8 Agents](#8-ai-agents), [§9 Connectors](#9-connectors-and-integrations) | [§12 Deployment](#12-deployment-guide), [§14 Operations](#14-operations-and-maintenance) |
| **Security / Compliance** | [§10 Security & compliance](#10-security-compliance-and-governance) | [Compliance docs](./compliance/), [§17 EULA](#17-end-user-license-agreement-eula) |
| **Internal developers** | [§11 Tech stack](#11-technology-stack-in-detail), [§13 Architecture](#13-system-architecture), [§16 API](#16-api-overview) | Repository `README.md`, source under `services/`, `apps/`, `packages/` |
| **Delivery / Project managers** | [§4 Personas](#4-audience-personas-and-responsibilities), [Customer onboarding](./operations/customer-onboarding.md) | [§12 Deployment](#12-deployment-guide), [§14 Operations](#14-operations-and-maintenance) |

**Related operational documents** (deeper runbooks):

- [Deployment runbook](./operations/deployment-runbook.md)
- [Customer onboarding checklist](./operations/customer-onboarding.md)
- [Sizing guide](./operations/sizing-guide.md)
- [Upgrade guide](./operations/upgrade-guide.md)
- [Connector access matrix](./operations/connector-access-matrix.md)
- [Helm chart README](../infra/helm/aiops-platform/README.md)

---

## Table of contents

1. [Executive overview](#1-executive-overview)
2. [What problems the platform solves](#2-what-problems-the-platform-solves)
3. [Platform concepts for everyone](#3-platform-concepts-for-everyone)
4. [Audience personas and responsibilities](#4-audience-personas-and-responsibilities)
5. [Platform functionality in detail](#5-platform-functionality-in-detail)
6. [Dashboard user guide](#6-dashboard-user-guide)
7. [Authentication, roles, and permissions](#7-authentication-roles-and-permissions)
8. [AI agents](#8-ai-agents)
9. [Connectors and integrations](#9-connectors-and-integrations)
10. [Security, compliance, and governance](#10-security-compliance-and-governance)
11. [Technology stack in detail](#11-technology-stack-in-detail)
12. [Deployment guide](#12-deployment-guide)
13. [System architecture](#13-system-architecture)
14. [Operations and maintenance](#14-operations-and-maintenance)
15. [Customization and configuration](#15-customization-and-configuration)
16. [API overview](#16-api-overview)
17. [End User License Agreement (EULA)](#17-end-user-license-agreement-eula)
18. [Frequently asked questions (FAQs)](#18-frequently-asked-questions-faqs)
19. [Troubleshooting](#19-troubleshooting)
20. [Glossary](#20-glossary)
21. [Document history and support](#21-document-history-and-support)

---

## 1. Executive overview

### 1.1 What is the AIOps Orchestration Platform?

The **AIOps Orchestration Platform** is a security-first, AI-powered DevOps orchestration system. It connects to your existing tools (GitHub, Kubernetes, Prometheus, PagerDuty, Slack, cloud providers, and many others), understands how your services depend on each other, and uses **specialized AI agents** to recommend or execute operational actions—with human approval when you want it.

Think of it as a **control center** for intelligent automation: not a replacement for your engineers, but a force multiplier that handles repetitive diagnosis, suggests fixes, routes approvals, and leaves a **tamper-evident audit trail** of everything it did.

The platform is marketed commercially as **Purplehornbill** (public website and app URLs may use that brand). The codebase and technical name remain **AIOps Orchestration Platform**.

### 1.2 Core value proposition

| Capability | Business outcome |
|------------|------------------|
| **8 specialized AI agents** | Faster incident response, safer deployments, cost visibility, security scanning coordination |
| **Human-in-the-loop controls** | Automation without losing control—Advisory → Supervised → Autonomous progression |
| **31+ native connectors** | Works with tools you already use; no rip-and-replace |
| **Immutable audit log** | Defensible evidence for SOC 2, ISO 27001, GDPR, HIPAA programs |
| **Deploy anywhere** | Cloud SaaS, customer Kubernetes, on-premises, hybrid, or air-gapped |
| **Enterprise security** | Keycloak SSO, Vault secrets, OPA policies, MFA for privileged roles |

### 1.3 What the platform is not

- **Not a monitoring tool replacement** — It integrates with Prometheus, Datadog, Grafana, New Relic, etc.; it does not replace them.
- **Not an unmanaged “auto-fix everything” bot** — Default posture is **Advisory** (recommendations only). Autonomous execution requires explicit promotion and confidence thresholds.
- **Not a single black-box LLM chat** — Actions flow through typed agents, policy engines (OPA), connector SDKs, and approval queues.
- **Not only a web UI** — Slack approvals, REST API, and compliance automation APIs are first-class.

### 1.4 High-level architecture (one diagram)

```mermaid
flowchart TB
  subgraph users [Users]
    Web[Web Dashboard]
    Slack[Slack]
    API_Client[API Clients]
  end

  subgraph platform [AIOps Platform]
    GW[API Gateway - FastAPI]
    Orch[Agent Orchestrator - LangGraph]
    Conn[Connector Plugins]
    OPA[OPA Policy Engine]
    Audit[Immutable Audit Log]
  end

  subgraph identity [Identity and Secrets]
    KC[Keycloak OIDC]
    Vault[HashiCorp Vault]
  end

  subgraph data [Data Stores]
    PG[(PostgreSQL)]
    Redis[(Redis)]
    Neo4j[(Neo4j Knowledge Graph)]
    Qdrant[(Qdrant - RAG future)]
  end

  subgraph external [Customer Tools]
    GH[GitHub / CI]
    K8s[Kubernetes]
    Mon[Monitoring]
    PD[PagerDuty]
  end

  Web --> GW
  Slack --> GW
  API_Client --> GW
  GW --> KC
  GW --> Vault
  GW --> OPA
  GW --> Orch
  Orch --> Conn
  GW --> Audit
  Audit --> PG
  GW --> PG
  GW --> Redis
  GW --> Neo4j
  Conn --> GH
  Conn --> K8s
  Conn --> Mon
  Conn --> PD
```

### 1.5 Two applications: operations vs marketing

| Application | Package | Port (dev) | Purpose |
|-------------|---------|------------|---------|
| **Operations dashboard** | `@aiops/web` | 3000 | Day-to-day platform use: agents, connectors, approvals, audit |
| **Marketing website** | `@aiops/website` | 3001 | Public product pages, pricing, solutions (static export to Cloudflare Pages) |

Operators and customers use the **dashboard**. Prospects use the **website**. They share UI components (`@aiops/ui`) but are separate deployments.

---

## 2. What problems the platform solves

### 2.1 Operational pain points

| Pain point | How the platform helps |
|------------|------------------------|
| Alert fatigue and slow triage | Monitoring agent correlates alerts with the **knowledge graph** (service dependencies) |
| CI/CD failures blocking releases | CI/CD agent diagnoses pipeline failures and proposes remediations |
| Tribal knowledge in runbooks | Knowledge graph captures dependencies; agents link incidents to blast radius |
| Manual approval chaos in Slack/email | Central **approval queue** in dashboard and Slack with SoD checks |
| Audit requests before renewals | Compliance dashboard + automated evidence collection and export |
| LLM cost and prompt leakage concerns | LLM observability stores **prompt hashes only**; sanitization APIs available |

### 2.2 Organizational outcomes by role

| Role | Typical outcome |
|------|-----------------|
| **DevOps lead** | Shorter mean time to remediate (MTTR); staged automation trust curve |
| **Security leader** | Policy-gated execution, MFA, immutable logs, framework mappings |
| **Cloud ops manager** | Consistent connector-based integrations across AWS/GCP/Azure/K8s |
| **CEO / Director** | Measurable automation with governance—not shadow IT scripts |
| **PM / Delivery** | Predictable onboarding (Advisory week 1 → Supervised → optional Autonomous) |

---

## 3. Platform concepts for everyone

This section explains terms you will see in the UI and documentation **without assuming prior DevOps or AI knowledge**.

### 3.1 Agent

An **agent** is a software worker with a specialty (for example, “CI/CD” or “Monitoring”). Each agent:

- Connects to your tools via **connectors**
- Plans what to do using an AI model
- Operates in one of three **modes** (see below)
- Produces **tasks** that move through statuses like “awaiting approval” or “completed”

You do not chat with agents in a free-form way in production flows; they run **structured tasks** tied to events (failed pipeline, incident, etc.).

### 3.2 Agent mode

| Mode | Plain English | Who acts? |
|------|---------------|-----------|
| **Advisory** | “Here is what I would do.” | Humans execute; agent only recommends |
| **Supervised** | “I will do it after you approve.” | Agent executes after approval in dashboard or Slack |
| **Autonomous** | “I will do it if confidence is high enough.” | Agent executes automatically when policy and confidence allow |

**Best practice:** Start all agents in **Advisory** for at least one week. Promote to **Supervised** in non-production, then production only after security and DevOps sign-off.

### 3.3 Connector

A **connector** is a secure plugin that talks to one external system (GitHub, Kubernetes, Slack, etc.). Credentials are stored in **Vault**, not in the database in plaintext. Each connector supports **health checks** and **actions** (for example, “trigger workflow,” “list pods”).

### 3.4 Knowledge graph

The **knowledge graph** is a map of your services and how they depend on each other (stored in Neo4j). When an incident hits “checkout-api,” the platform can show **blast radius**—which other services might be affected.

### 3.5 Approval

An **approval** is a human decision on a pending agent action. Approvals can happen in the **Approvals** page or via **Slack** interactive messages. The platform enforces **separation of duties**: the person who requested an action should not be the same person who approves it (configurable via policy).

### 3.6 Audit log

The **audit log** is an append-only record of security-relevant events (logins, agent runs, connector executions, settings changes). Each entry is linked to the previous one with a **cryptographic hash chain** so tampering can be detected. Routine operators can **view** logs; they cannot **delete** or **edit** them.

### 3.7 Vault

**HashiCorp Vault** is the secrets manager. The platform stores connector tokens and encryption keys there. In development, Vault may run in simplified “dev mode”; in production, you initialize, unseal, and use AppRole authentication.

### 3.8 Keycloak

**Keycloak** is the identity provider. Users log in with username/password or enterprise **SSO (SAML/OIDC)**. It issues tokens the API uses to know **who** you are and **which role** you have.

### 3.9 OPA (Open Policy Agent)

**OPA** is a policy engine that answers “is this action allowed?” using Rego rules—for example, “viewers may only use GET APIs” or “autonomous deploys to production require confidence ≥ 0.85.”

### 3.10 Feature gate / module

A **feature gate** turns major capabilities on or off per subscription tier (Starter, Pro, Enterprise) or per customer override—for example, custom theming or the compliance dashboard.

---

## 4. Audience personas and responsibilities

### 4.1 Role matrix (platform access)

| Platform role | Typical job titles | Can do (summary) | Cannot do (summary) |
|---------------|-------------------|------------------|---------------------|
| **viewer** | Auditor, read-only stakeholder | View dashboards, agents, audit, reports | Create connectors, execute agents, change settings |
| **operator** | DevOps engineer, SRE | Run agents, approve tasks, manage connectors | Change security policies, promote agent modes, manage users |
| **admin** | Platform admin, DevOps lead | User management, agent configuration, reports, most settings | Change super-admin-only policies (residency, feature gates) |
| **super_admin** | Security architect, platform owner | All settings including security, residency, retention, feature modules | — |

Default development users (Keycloak realm `aiops`):

| Username | Password (dev only) | Role | MFA |
|----------|---------------------|------|-----|
| superadmin | SuperAdmin123! | super_admin | Required |
| admin | Admin123! | admin | Required |
| operator | Operator123! | operator | No |
| viewer | Viewer123! | viewer | No |

**Never use default passwords in production.**

### 4.2 Onboarding effort (from operations playbook)

| Role | POC effort | Production effort |
|------|------------|-------------------|
| Platform / Infra engineer | 4–8 hours | 2–3 days |
| DevOps lead | 2–4 hours | 1–2 days |
| Security / compliance | 1–2 hours | 1–2 days |
| IT admin (Slack, DNS, SSO) | 1 hour | 2–4 hours |

Ongoing: approximately **2–4 hours/month** for upgrades, report review, and policy tuning.

---

## 5. Platform functionality in detail

### 5.1 Functional areas map

| Area | Description | Primary UI / API |
|------|-------------|------------------|
| **Agent orchestration** | Create, start, stop agents; submit tasks; approve/reject; promote modes | `/agents`, `/approvals`, `/api/v1/agents` |
| **Connectors** | Register integrations, test health, execute actions | `/connectors`, `/api/v1/connectors` |
| **Knowledge graph** | Service map, dependencies, incidents, blast radius | `/knowledge-graph`, `/api/v1/knowledge-graph` |
| **Activity feed** | Real-time operational events | `/activity`, WebSocket `/api/v1/activity/ws` |
| **LLM observability** | Token/cost summary; prompt access auditing | `/llm`, `/api/v1/llm` |
| **Reporting** | Agent activity, confidence, compliance reports | `/reports`, `/api/v1/reports` |
| **Audit** | Immutable log + chain verification | `/audit`, `/api/v1/audit` |
| **Compliance** | Framework dashboards, DSR, retention, residency, evidence | `/compliance`, `/api/v1/compliance` |
| **Classification** | Data classification and PII masking | API `/api/v1/classification` |
| **Enterprise** | SSO, theming, modules, fine-tuning jobs | `/settings/*`, `/api/v1/enterprise` |
| **Slack bot** | Events and slash commands | `/api/v1/slack/*` |

### 5.2 Agent orchestration workflow

1. **Event or manual task** — CI failure webhook, operator-created task, or scheduled check.
2. **Planning** — Orchestrator (LangGraph) builds a plan using agent type and connector capabilities.
3. **Mode routing** — Advisory → recommendation only; Supervised → await approval; Autonomous → confidence check.
4. **Policy check** — OPA and RBAC validate actor, environment, and agent mode.
5. **Execution** — Connector SDK calls external APIs (TLS 1.2+ required).
6. **Audit** — Every step writes to immutable audit log; LLM calls log cost and prompt **hash**.
7. **Knowledge graph update** — Incidents and dependencies updated when relevant.

### 5.3 Approval workflow (Supervised mode)

```mermaid
sequenceDiagram
  participant Agent
  participant API as API Gateway
  participant Queue as Approval Queue
  participant Human as Operator
  participant Slack
  participant Tool as External Tool

  Agent->>API: Task needs action (confidence OK)
  API->>Queue: Status awaiting_approval
  Queue->>Human: Dashboard notification
  Queue->>Slack: Interactive message (optional)
  Human->>API: Approve or reject
  API->>API: SoD check (OPA)
  alt Approved
    API->>Tool: Connector execute
    API->>API: Audit + activity event
  else Rejected
    API->>API: Task rejected + audit
  end
```

### 5.4 Confidence scoring

Before autonomous execution (especially in production), the platform computes a **confidence score** using signals such as:

- Environment (production vs staging)
- Task complexity
- Connector health
- Data classification penalties

If confidence is below threshold (for example, **0.85** for production autonomous actions per OPA policy), the task falls back to **approval required**.

### 5.5 Compliance automation

| Feature | Purpose |
|---------|---------|
| **Compliance dashboard** | SOC 2, ISO 27001, GDPR, HIPAA control status at a glance |
| **Evidence catalog** | Collect and export artifacts for auditors |
| **DSR (GDPR)** | Access, erasure, portability request workflows |
| **Retention engine** | Configurable data retention with scheduled jobs |
| **Data residency** | EU, on-prem, or air-gapped profiles |
| **SoD check API** | Validate requester ≠ approver programmatically |
| **Prompt sanitization** | Redact sensitive content before LLM calls |

Detailed control mappings: see `docs/compliance/*.md`.

### 5.6 Fine-tuning (Enterprise)

Per-customer **LoRA fine-tuning** jobs train adapters on isolated data (no cross-tenant training). Jobs progress: `queued` → `preparing` → `training` → `evaluating` → `completed` / `failed`. Managed via `/api/v1/enterprise/fine-tuning/jobs`. Requires Enterprise tier and typically GPU infrastructure in air-gapped deployments.

### 5.7 Subscription tiers (product packaging)

| Tier | Indicative price | Agents | Connectors | Modes | Deployment |
|------|------------------|--------|------------|-------|------------|
| **Starter** | $499/month | Up to 3 | 10 | Advisory only | Cloud |
| **Pro** | $1,499/month | All 8 | 31+ | Advisory + Supervised | Cloud or hybrid |
| **Enterprise** | Custom | All 8 | 31+ + custom | + Autonomous | On-prem / air-gapped, SSO, SLAs |

Feature gates in code align with these tiers (`starter` < `pro` < `enterprise`). See [§15 Customization](#15-customization-and-configuration).

---

## 6. Dashboard user guide

This section is written for **operators who are not developers**. Paths are relative to the dashboard base URL (for example, `https://app.yourcompany.com`).

### 6.1 Logging in

1. Open the dashboard URL provided by your administrator.
2. Enter credentials (or click **SSO** if configured).
3. If your role requires **MFA** (admin, super_admin), complete the TOTP step on `/mfa`.
4. First-time deployments may show a **setup wizard** at `/setup` before landing on the main dashboard.

### 6.2 Home dashboard (`/dashboard`)

Shows high-level health: agent status, recent activity, key metrics. **Viewers** and above can access this page.

**What to look for daily:**

- Agents in `failed` or stuck `awaiting_approval` states
- Connector health failures (red indicators on `/connectors`)
- Spike in LLM cost on `/llm` (if enabled)

### 6.3 Agents (`/agents`)

| Action | Who can do it | Steps |
|--------|---------------|-------|
| View agents | viewer+ | Open `/agents`, click an agent |
| Start/stop agent | admin+ | Agent detail page → Start/Stop |
| Create task | operator+ | Agent detail → New task (describe incident or select template) |
| Approve task | operator+ | See [§6.5 Approvals](#65-approvals-approvals) |
| Promote mode | admin+ | Agent detail → Promotion panel (only when eligibility rules pass) |

### 6.4 Connectors (`/connectors`)

| Action | Who can do it | Steps |
|--------|---------------|-------|
| List connectors | operator+ | `/connectors` |
| Add connector | operator+ | `/connectors/new` wizard: pick type → enter credentials → test |
| Test health | operator+ | Connector row → **Test** or API `POST .../test` |
| Edit settings | operator+ | `/connectors/[id]/settings` |

**Important:** Credentials are sent to the API and stored in **Vault**. You will not see the secret again in plain text after save.

### 6.5 Approvals (`/approvals`)

When an agent in **Supervised** mode needs permission:

1. Open **Approvals**.
2. Read the proposed action, affected services, and confidence score.
3. Click **Approve** or **Reject**.
4. Optionally complete the same action in **Slack** if the bot is installed.

If approval fails with “separation of duties” error, another team member must approve.

### 6.6 Activity (`/activity`)

Live feed of platform events. Supports WebSocket for near-real-time updates. Useful for war rooms during incidents.

### 6.7 Knowledge graph (`/knowledge-graph`)

Visual map of services and dependencies. After onboarding, your admin should **seed** the graph (automated script or API). Use this during incidents to see **impact** of a failing service.

### 6.8 Reports (`/reports`)

| Report | Audience | Use |
|--------|----------|-----|
| Agent activity | viewer+ | Who ran what, when |
| Confidence distribution | viewer+ | How often agents needed approval |
| Compliance | admin+ | Export-friendly compliance summary |

Scheduled reports: `/reports/schedules` (admin+).

### 6.9 LLM observability (`/llm`)

Shows token usage and estimated cost. **Prompt text is not stored**—only hashes. Admins can request prompt access via audited workflow at `/llm/prompts`.

### 6.10 Audit (`/audit`)

Search and filter security events. Use **Verify chain** to confirm log integrity before audits.

### 6.11 Compliance (`/compliance`)

Admin-only overview of framework status. Drill into `/compliance/[framework]` for SOC 2, GDPR, etc.

### 6.12 Settings (`/settings`)

| Page | Min role | Purpose |
|------|----------|---------|
| General | admin | Organization name, locale |
| Security | super_admin (edit) | Password policies, session limits |
| Theme | admin | Logo, colors (Enterprise) |
| Features | super_admin | Enable/disable modules |
| Residency | super_admin | Data location profile |
| Retention | super_admin | How long data is kept |
| Notifications | admin | Email/Slack routing |
| API keys | admin | Service account keys |
| Users | admin | Invite, assign roles |
| Organization | admin | Teams structure |

---

## 7. Authentication, roles, and permissions

### 7.1 Authentication flow

1. User submits credentials to `/api/v1/auth/login` (or SSO redirect).
2. Keycloak validates and returns JWT access/refresh tokens.
3. API Gateway validates JWT on each request (JWKS from Keycloak).
4. Session stored in **Redis** (idle timeout 30 minutes default; max session 10 hours; max 3 concurrent sessions).

### 7.2 Role hierarchy

```
viewer < operator < admin < super_admin
```

Higher roles inherit lower-role capabilities in the UI; API checks use granular **permissions** (see `packages/shared-python/src/aiops_shared/auth/permissions.py`).

### 7.3 Sample permissions by role

| Permission | viewer | operator | admin | super_admin |
|------------|:------:|:--------:|:-----:|:-----------:|
| agent:view | ✓ | ✓ | ✓ | ✓ |
| agent:execute | | ✓ | ✓ | ✓ |
| agent:approve | | ✓ | ✓ | ✓ |
| agent:promote | | | ✓ | ✓ |
| connector:create | | | ✓ | ✓ |
| connector:execute | | ✓ | ✓ | ✓ |
| report:export | | | ✓ | ✓ |
| settings:manage | | | ✓ | ✓ |

### 7.4 MFA policy

Browser authentication flow `browser-with-mfa` applies **conditional OTP** for `super_admin` and `admin` roles. Operators and viewers may use password-only depending on realm configuration.

### 7.5 Enterprise SSO

Enterprise customers configure SAML/OIDC in Keycloak and via `/api/v1/enterprise/sso/*`. Feature gate: `sso_saml` (Enterprise tier).

### 7.6 ABAC (Attribute-Based Access Control)

Beyond roles, the platform can evaluate attributes (clearance level, department, connector scope) via `/api/v1/permissions/abac/check`. Used for regulated environments.

---

## 8. AI agents

### 8.1 Agent catalog

| Agent type | ID | Primary responsibilities | Typical connectors |
|------------|-----|------------------------|-------------------|
| **CI/CD** | `cicd` | Pipeline failures, workflow dispatch, deployment coordination | GitHub, Bitbucket, Jenkins, ArgoCD, CircleCI |
| **Monitoring** | `monitoring` | Alert correlation, incident triage | Prometheus, Datadog, Grafana, PagerDuty, OpsGenie, New Relic |
| **Infrastructure** | `infrastructure` | Provisioning, scaling, drift remediation | AWS, GCP, Azure, Terraform, Kubernetes, Pulumi |
| **Security** | `security` | Vulnerability scans, policy checks | Trivy, Snyk, SonarQube, Vault-external |
| **Cost** | `cost` | Spend analysis, rightsizing hints | AWS, GCP, Azure, Kubecost |
| **Documentation** | `documentation` | Runbooks, postmortems, wiki updates | Confluence, Notion, Jira, Linear |
| **Testing** | `testing` | Quality gates, test orchestration | SonarQube, Jira, Linear |
| **Release** | `release` | Release trains, GitOps sync, rollbacks | ArgoCD, Flux, Spinnaker, Jenkins |

### 8.2 Task lifecycle

| Status | Meaning |
|--------|---------|
| `pending` | Created, not yet started |
| `planning` | Agent building plan |
| `recommending` | Advisory output ready |
| `awaiting_approval` | Needs human decision |
| `executing` | Running connector actions |
| `completed` | Success |
| `failed` | Error (see audit log) |
| `rejected` | Human rejected |

### 8.3 Mode promotion

Promotion from Advisory → Supervised → Autonomous requires:

- Sufficient successful tasks in lower mode
- Admin initiation via `POST /api/v1/agents/{id}/promote`
- OPA rules for target environment (stricter in production)

**Recommended calendar:**

| Week | Mode | Environment |
|------|------|-------------|
| 1 | Advisory | All |
| 2–3 | Supervised | Staging |
| 4+ | Supervised → Autonomous (optional) | Production after sign-off |

### 8.4 Running the demo scenario

Your team can validate end-to-end behavior without production risk:

```bash
uv run python scripts/demo_e2e_cicd_flow.py
```

Expected narrative: simulated CI failure → CI/CD agent recommends fix → operator approves → knowledge graph updated.

---

## 9. Connectors and integrations

### 9.1 Connector registry (31 types)

**Phase 1:** `github`, `kubernetes`, `prometheus`, `pagerduty`, `slack`

**Phase 2:** `bitbucket`, `aws`, `gcp`, `azure`, `terraform`, `datadog`, `grafana`, `opsgenie`, `jira`, `linear`, `argocd`, `jenkins`, `trivy`, `vault-external`

**Phase 3:** `pulumi`, `flux`, `circleci`, `snyk`, `confluence`, `notion`, `kubecost`, `sonarqube`, `teams`, `spinnaker`, `newrelic`

> **Note:** Some onboarding documents mention GitLab; the current registry uses **Bitbucket** as the alternate Git host. Contact support for GitLab roadmap.

### 9.2 Connector contract (technical summary)

Every connector implements:

- `authenticate()` — Validate credentials
- `health_check()` — Liveness for dashboard status
- `list_capabilities()` — Actions the agent may invoke
- `execute(action, params)` — Perform work
- Optional `subscribe_events()` — Webhooks

**Security rule:** TLS 1.2+ is mandatory; plaintext endpoints are rejected at SDK initialization.

### 9.3 Slack: dual integration

| Mechanism | Purpose |
|-----------|---------|
| **Slack connector** | Agent actions (post messages, etc.) |
| **Slack bot API** | `/api/v1/slack/events`, `/api/v1/slack/commands` for Events API and slash commands |

Configure `SLACK_SIGNING_SECRET` and `SLACK_BOT_TOKEN` in environment secrets.

### 9.4 Credential guidance

See [Connector access matrix](./operations/connector-access-matrix.md) for minimum OAuth scopes, PAT permissions, and which agents use each connector.

**Principle of least privilege:** Create dedicated service accounts per connector; namespace-scope Kubernetes tokens; fine-grained GitHub PATs.

---

## 10. Security, compliance, and governance

### 10.1 Security layers (defense in depth)

| Layer | Control |
|-------|---------|
| **Transport** | TLS everywhere; optional `make up-secure` dev stack with Traefik |
| **Identity** | Keycloak OIDC, MFA for privileged roles |
| **Authorization** | JWT + OPA Rego + RBAC fallback |
| **Secrets** | Vault KV v2 + Transit encryption (`tenant-key`) |
| **Audit** | Append-only PostgreSQL + SHA-256 hash chain |
| **LLM** | Prompt hashing, sanitization API, LiteLLM callbacks |
| **Runtime** | Optional Falco rules (shell in container, Vault token misuse) |
| **Network** | Kubernetes default-deny NetworkPolicies |
| **Application** | Security headers (CSP, HSTS, X-Frame-Options) on all API responses |

### 10.2 Immutable audit log

- Table `audit_log` has triggers that **reject UPDATE and DELETE**
- Each event includes hash of previous event
- Verify integrity: `GET /api/v1/audit/verify`

### 10.3 OPA policies (repository)

| Policy file | Package | governs |
|-------------|---------|---------|
| `policies/opa/api_authz.rego` | `aiops.authz` | REST method + path by role |
| `policies/opa/agent_authz.rego` | `aiops.agent_authz` | Agent mode + production confidence |
| `policies/opa/abac.rego` | `aiops.abac` | Clearance and scope |
| `policies/opa/separation_of_duties.rego` | `aiops.sod` | Approver ≠ requester |

### 10.4 Compliance frameworks supported

| Framework | Documentation |
|-----------|---------------|
| SOC 2 | [soc2-controls.md](./compliance/soc2-controls.md) |
| ISO 27001 | [iso27001-controls.md](./compliance/iso27001-controls.md) |
| GDPR | [gdpr-controls.md](./compliance/gdpr-controls.md) |
| HIPAA | [hipaa-controls.md](./compliance/hipaa-controls.md) |
| Evidence catalog | [evidence-catalog.md](./compliance/evidence-catalog.md) |
| Penetration test readiness | [pentest-readiness.md](./compliance/pentest-readiness.md) |

### 10.5 Data classification and PII

Classification levels from **PUBLIC** through **RESTRICTED** affect agent behavior and ABAC. PII masking API: `POST /api/v1/classification/mask-pii`.

---

## 11. Technology stack in detail

### 11.1 Stack summary table

| Layer | Technology | Version (pinned in repo) | Role |
|-------|------------|--------------------------|------|
| **Monorepo** | pnpm workspaces + Turborepo | pnpm 9.15, Turbo 2.3 | JS/TS build orchestration |
| **Python workspace** | uv | — | Python deps, `uv sync`, `uv run` |
| **Frontend** | Next.js | 15 | App Router dashboard + static website |
| **UI** | React 19, Tailwind CSS v4, Shadcn-style `@aiops/ui` | — | Components and design system |
| **API** | FastAPI | — | REST + WebSocket gateway |
| **ORM** | SQLAlchemy 2.0 + Alembic | — | PostgreSQL models and migrations |
| **Agents** | LangGraph | — | State machine for agent tasks |
| **Auth** | Keycloak | 24.0 | OIDC, SAML, MFA flows |
| **Secrets** | HashiCorp Vault | 1.17 | KV, Transit, AppRole |
| **Policy** | OPA | custom image | Rego evaluation |
| **Primary DB** | PostgreSQL | 16 | Agents, audit, sessions metadata |
| **Cache / sessions** | Redis | 7 | Session store, future task queue |
| **Graph DB** | Neo4j | 5 community | Knowledge graph |
| **Vector DB** | Qdrant | 1.12.5 | Future RAG (Phase 2+) |
| **LLM routing** | LiteLLM (callbacks) | — | Multi-provider LLM abstraction |
| **CI** | GitHub Actions | — | Ruff, pytest, Semgrep, Trivy, build |
| **Containers** | Docker Compose (dev), Helm (prod) | K8s 1.27+ | Deployment |

### 11.2 Monorepo structure

```
aiops-platform/
├── apps/
│   ├── web/                 # Operations dashboard (@aiops/web)
│   └── website/             # Marketing site (@aiops/website)
├── packages/
│   ├── shared-types/        # TypeScript domain types
│   ├── ui/                  # Shared React components
│   ├── theme/               # Brand tokens (website)
│   └── shared-python/       # aiops-shared (auth, audit, vault, compliance)
├── services/
│   ├── api-gateway/         # Deployed FastAPI service
│   ├── connectors/          # 31 connector plugins (library)
│   ├── orchestrator/        # LangGraph runtime (library)
│   └── fine-tuning/         # Training pipeline (library)
├── infra/                   # Compose, Helm, Keycloak realm, Vault scripts
├── policies/                # OPA, Falco, NetworkPolicy YAML
├── docs/                    # Operations, compliance, this manual
└── scripts/                 # Seeds, demo, load tests
```

**Important architectural note:** `orchestrator`, `connectors`, and `fine-tuning` are **Python libraries embedded in the API Gateway**, not separate microservices in the default deployment topology.

### 11.3 Frontend packages

| Package | Consumers | Contents |
|---------|-----------|----------|
| `@aiops/shared-types` | web | `User`, `Agent`, `Connector`, `AuditEvent`, etc. |
| `@aiops/ui` | web, website | Button, Card, Dialog, Tabs, `cn()` utility |
| `@aiops/theme` | website | `tokens.css`, Purplehornbill brand palette |

### 11.4 Python shared library (`aiops-shared`)

| Module | Responsibility |
|--------|----------------|
| `auth/` | Roles, permissions, ABAC models |
| `audit/` | Audit event schemas |
| `vault/` | Vault client helpers |
| `connectors/` | Base connector class and types |
| `compliance/` | DSR, retention, residency, evidence, SoD, prompt sanitizer |
| `data/` | Classifier, PII utilities |
| `enterprise/` | Theming, feature gates, marketplace modules |
| `logging/` | Log sanitization |

### 11.5 Database migrations

Alembic migrations in `services/api-gateway/alembic/versions/`:

| Migration | Creates |
|-----------|---------|
| `001_initial_audit_and_llm_schema` | `audit_log` (append-only triggers), `llm_interactions` |
| `002_phase1_core_schema` | `connectors`, `agents`, `agent_tasks`, `activity_events`, `sessions` |

Run migrations: `make migrate`

### 11.6 CI/CD pipeline

**Workflow:** `.github/workflows/ci.yml` on `main` and `develop`:

| Job | Tool | Scope |
|-----|------|-------|
| python | Ruff + pytest | `services/`, `packages/` |
| semgrep | Semgrep SAST | Python, TypeScript, Docker, OWASP |
| node | pnpm typecheck + build | `@aiops/web` |
| trivy | Container scan | api-gateway image CRITICAL/HIGH |
| compose-validate | docker compose config | base + secure overlays |

**Website deploy:** `.github/workflows/website-deploy.yml` → Cloudflare Pages.

---

## 12. Deployment guide

### 12.1 Deployment modes comparison

| Mode | Best for | Duration | HA | Notes |
|------|----------|----------|-----|-------|
| **Docker Compose** | POC, lab, single-team eval | 1–2 days setup | Single VM | `make up` or `install-compose.sh` |
| **Helm / Kubernetes** | Production, regulated customers | 1–2 weeks | Multi-node | Profiles: on-prem, AWS, air-gapped |
| **Air-gapped** | Defense, finance, isolated networks | Weeks | On-prem + Harbor | No LLM egress; local vLLM optional |

### 12.2 Prerequisites

| Requirement | Compose POC | Kubernetes production |
|-------------|-------------|----------------------|
| Compute | 8 vCPU, 32 GB RAM, 100 GB SSD | See [sizing guide](./operations/sizing-guide.md) |
| Docker | 24+ with Compose v2 | — |
| Kubernetes | — | 1.27+, StorageClass, Ingress |
| DNS + TLS | Recommended | Required |
| LLM access | Outbound HTTPS to providers | Or local GPU inference (air-gap) |

### 12.3 Option A — Docker Compose (evaluation)

#### Step 1: Install dependencies

```bash
make install
cp .env.example .env
# Edit .env for your environment
```

#### Step 2: Start stack

```bash
make up
# Or with TLS:
make up-secure
# Or full installer with seeds:
chmod +x infra/scripts/install-compose.sh
./infra/scripts/install-compose.sh --seed-agents --seed-graph
```

#### Step 3: Migrate database

```bash
make migrate
```

#### Step 4: Start dev apps (if not using containerized API only)

```bash
# Terminal 1
make dev-api

# Terminal 2
make dev-web
```

#### Step 5: Verify

```bash
curl -s http://localhost:8000/health | jq .
curl -s http://localhost:8000/ready | jq .
```

Open dashboard: `http://localhost:3000`

#### Default service URLs (development)

| Service | URL |
|---------|-----|
| API | http://localhost:8000 |
| Dashboard | http://localhost:3000 |
| Keycloak | http://localhost:8080 |
| Vault | http://localhost:8200 |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |
| Neo4j Browser | http://localhost:7474 |
| Qdrant | http://localhost:6333 |

#### Uninstall

```bash
cd infra
docker compose down      # keep data volumes
docker compose down -v   # destroy volumes
```

### 12.4 Option B — Helm (production)

#### Create namespace

```bash
kubectl create namespace aiops
```

#### On-premises install

```bash
helm install aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-onprem.yaml \
  --set ingress.host=aiops.internal.example.com \
  --set postgres.auth.password="$(openssl rand -base64 24)" \
  --set neo4j.auth.password="$(openssl rand -base64 24)" \
  -n aiops --create-namespace
```

#### AWS / EKS install

```bash
helm install aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-aws.yaml \
  --set ingress.host=aiops.example.com \
  --set postgres.external.host="<rds-endpoint>" \
  --set redis.external.host="<elasticache-endpoint>" \
  -n aiops --create-namespace
```

#### Air-gapped install

Use `values-airgapped.yaml`:

- Private registry (Harbor) with pre-loaded images
- Local vLLM for inference
- Vault Shamir unseal
- LLM egress disabled

#### Post-install checklist

1. Initialize and unseal **Vault**; confirm Transit key and AppRole for API Gateway
2. Import **Keycloak** realm; configure customer SSO
3. Set **Slack** secrets if using bot
4. Seed knowledge graph: `POST /api/v1/knowledge-graph/seed`
5. Seed agents: `uv run python scripts/seed_phase1_agents.py`
6. Keep agents in **Advisory** for week 1

#### Upgrade and rollback

```bash
helm upgrade aiops-platform ./infra/helm/aiops-platform -f ... -n aiops
helm rollback aiops-platform 1 -n aiops
helm uninstall aiops-platform -n aiops   # PVCs often retained
```

See [upgrade guide](./operations/upgrade-guide.md) for semver channels and Alembic steps.

### 12.5 Environment variables reference

Copy from `.env.example` and extend per `services/api-gateway/src/api_gateway/config.py`.

| Variable | Description |
|----------|-------------|
| `API_HOST`, `API_PORT`, `API_ENV`, `API_DEBUG` | API server binding and mode |
| `CORS_ORIGINS` | Allowed browser origins |
| `DATABASE_URL`, `DATABASE_SSL_MODE` | PostgreSQL connection |
| `REDIS_URL` | Session store |
| `KEYCLOAK_URL`, `KEYCLOAK_REALM`, `KEYCLOAK_CLIENT_ID`, `KEYCLOAK_CLIENT_SECRET` | OIDC |
| `VAULT_ADDR`, `VAULT_TOKEN`, `VAULT_TRANSIT_KEY`, `VAULT_APPROLE_*` | Secrets |
| `SLACK_SIGNING_SECRET`, `SLACK_BOT_TOKEN` | Slack bot |
| `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_KEYCLOAK_*` | Frontend OIDC and API base |
| `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` | Knowledge graph |
| `OPA_URL` | Policy engine endpoint |
| `FORCE_HTTPS` | Enforce HTTPS redirects in production |

### 12.6 Production hardening checklist

- [ ] Replace all default passwords and dev Vault token
- [ ] Enable Vault HA and auto-unseal (cloud KMS)
- [ ] Configure real TLS certificates (not dev self-signed)
- [ ] Restrict Keycloak admin console access
- [ ] Enable `networkPolicy.defaultDeny` and Falco in Helm values
- [ ] Set `featureGates` per contract tier
- [ ] Disable `API_DEBUG`
- [ ] Configure backup for PostgreSQL and Neo4j PVCs
- [ ] Document RTO/RPO with customer (see upgrade guide)

---

## 13. System architecture

### 13.1 Request path (authenticated API call)

1. Browser sends JWT to API Gateway
2. `AuthMiddleware` validates JWT against Keycloak JWKS
3. `SessionMiddleware` loads Redis session
4. `RBACMiddleware` queries OPA (fallback: in-code permission map)
5. `AuditMiddleware` records request/response metadata
6. Router handler executes business logic
7. Optional: AgentRuntime invokes LangGraph → connectors
8. Response returned with security headers

### 13.2 Middleware order (API Gateway)

Order is significant (first added = outermost):

1. SecurityHeadersMiddleware
2. SanitizedLoggingMiddleware
3. AuditMiddleware
4. SessionMiddleware
5. RBACMiddleware
6. AuthMiddleware
7. CORSMiddleware

### 13.3 Data flows

| Data | Store | Retention |
|------|-------|-----------|
| Audit events | PostgreSQL | Per retention policy |
| Agent tasks | PostgreSQL | Per retention policy |
| Sessions | Redis | TTL-based |
| Service graph | Neo4j | Long-lived; customer-managed |
| Embeddings (future) | Qdrant | Per retention policy |
| Connector secrets | Vault | Customer-controlled rotation |
| LLM prompts | **Not stored** (hash only) | — |

### 13.4 Network topology (Kubernetes)

- **Ingress** → `web` + `api-gateway` Services
- **default-deny** NetworkPolicy with explicit allows
- Internal only: Postgres, Redis, Neo4j, Vault, Keycloak, OPA
- Egress to customer SaaS APIs and LLM endpoints (unless air-gapped)

---

## 14. Operations and maintenance

### 14.1 Health checks

| Endpoint | Type | Checks |
|----------|------|--------|
| `GET /health` | Liveness | Process up |
| `GET /ready` | Readiness | Database + Vault reachable |

Use these for Kubernetes probes and load balancer health checks.

### 14.2 Backup and restore

| Component | Backup approach |
|-----------|-----------------|
| PostgreSQL | Volume snapshots or `pg_dump`; audit log is compliance-critical |
| Neo4j | Volume snapshot or neo4j-admin backup |
| Vault | Raft snapshot + unseal key ceremony (production) |
| Redis | Ephemeral sessions—rebuild acceptable; document session logout on restore |

### 14.3 Monitoring the platform

Helm `values.yaml` includes optional `monitoring.enabled` (off by default). Customers typically scrape:

- API `/health`, `/ready`
- Postgres, Redis, Neo4j exporter sidecars (bring-your-own)
- Keycloak and Vault health endpoints

### 14.4 Load testing

```bash
k6 run scripts/loadtest/k6-smoke.js
locust -f scripts/loadtest/locustfile.py --host http://localhost:8000
```

Targets documented in [sizing guide](./operations/sizing-guide.md).

### 14.5 Routine maintenance calendar

| Frequency | Task |
|-----------|------|
| Weekly | Review approval queue patterns; connector health |
| Monthly | Agent activity report; LLM cost; policy tune |
| Quarterly | Access review; rotate connector credentials |
| Per release | `helm upgrade` + Alembic migrate + smoke tests |

---

## 15. Customization and configuration

### 15.1 Branding and theme (Enterprise)

**API:** `GET/PUT /api/v1/enterprise/theme`  
**UI:** `/settings/theme`

| Setting | Description |
|---------|-------------|
| Presets | `default`, `enterprise-blue`, `healthcare` |
| CSS variables | Primary, secondary, accent colors |
| Typography | Font family overrides |
| `custom_css` | Advanced enterprise overrides |

Implementation: `packages/shared-python/src/aiops_shared/enterprise/theming.py`

### 15.2 Feature modules

| Module ID | Tier | Default | Description |
|-----------|------|---------|-------------|
| `cicd_agent` | starter | on | CI/CD agent |
| `monitoring_agent` | starter | on | Monitoring agent |
| `slack_app` | starter | on | Slack integration |
| `infra_agent` | pro | off | Infrastructure agent |
| `cost_agent` | pro | off | Cost agent |
| `knowledge_graph` | pro | off | Knowledge graph |
| `report_engine` | pro | off | Reports |
| `compliance_dashboard` | pro | off | Compliance UI |
| `security_agent` | enterprise | off | Security agent |
| `custom_theming` | enterprise | off | Branding |
| `sso_saml` | enterprise | off | SSO |
| `module_marketplace` | enterprise | off | Optional modules |
| `air_gapped_mode` | enterprise | off | Offline profile |
| `fine_tuning` | enterprise | off | Model tuning |

Override via:

- Helm `featureGates.*` in `values.yaml`
- API `PUT /api/v1/enterprise/modules/{module_id}`
- Super admin UI `/settings/features`

### 15.3 Data residency profiles

Configure via `/settings/residency` or compliance API:

| Profile | Use case |
|---------|----------|
| **EU** | GDPR-focused data location |
| **On-prem** | Customer-controlled region |
| **Air-gapped** | No external LLM egress; `values-airgapped.yaml` |

Activate air-gap: `POST /api/v1/compliance/residency/air-gapped`

### 15.4 Retention policies

Super admins set retention at `/settings/retention`. Run enforcement: `POST /api/v1/compliance/retention/run`

### 15.5 Custom connectors (Enterprise)

Enterprise tier includes custom connector development. Contract separately for SDK review and security assessment.

### 15.6 Helm customization

| Values file | Purpose |
|-------------|---------|
| `values.yaml` | Baseline |
| `values-onprem.yaml` | Self-hosted storage, MinIO hooks |
| `values-aws.yaml` | ALB ingress, RDS/ElastiCache external DBs |
| `values-airgapped.yaml` | Private registry, local LLM |

Common `--set` overrides: `ingress.host`, `postgres.auth.password`, `apiGateway.replicaCount`, `featureGates.*`, `falco.enabled`

---

## 16. API overview

Base URL: `https://<your-host>/api/v1`  
Authentication: `Authorization: Bearer <access_token>` unless noted public.

### 16.1 Public endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness |
| GET | `/ready` | Readiness |
| GET | `/api/v1` | API metadata |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/mfa/verify` | MFA |
| POST | `/api/v1/slack/events` | Slack Events API |
| POST | `/api/v1/slack/commands` | Slack slash commands |

### 16.2 Core authenticated groups

| Group | Prefix | Highlights |
|-------|--------|------------|
| Auth | `/auth` | me, refresh, logout |
| Agents | `/agents` | CRUD, tasks, approve, promote |
| Connectors | `/connectors` | types, test, execute |
| Activity | `/activity` | feed + WebSocket |
| Audit | `/audit` | events, verify chain |
| LLM | `/llm` | interactions, summary, prompt access |
| Knowledge graph | `/knowledge-graph` | graph, impact, incidents |
| Reports | `/reports` | activity, confidence, compliance |
| Compliance | `/compliance` | evidence, DSR, retention, residency, SoD |
| Enterprise | `/enterprise` | SSO, theme, modules, fine-tuning |
| Permissions | `/permissions` | me, check, ABAC |
| Classification | `/classification` | classify, mask-pii |
| Vault | `/vault` | health |

Full router implementations: `services/api-gateway/src/api_gateway/routers/`

### 16.3 Example: verify audit chain

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://aiops.example.com/api/v1/audit/verify" | jq .
```

### 16.4 Example: create connector

```bash
curl -s -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"type":"github","name":"prod-github","config":{"org":"acme"}}' \
  "https://aiops.example.com/api/v1/connectors"
```

Store credentials per your runbook (Vault paths managed by platform).

---

## 17. End User License Agreement (EULA)

> **Legal notice:** The repository does not include a finalized EULA file. The text below is a **draft template** for commercial deployment of the AIOps Orchestration Platform / Purplehornbill. **Your legal counsel must review and approve** before customer distribution. Replace bracketed placeholders with executed contract terms.

---

### END USER LICENSE AGREEMENT (DRAFT)

**Effective date:** [DATE]  
**Licensor:** [COMPANY LEGAL NAME] (“Licensor”)  
**Licensee:** [CUSTOMER LEGAL NAME] (“Licensee”)  
**Product:** AIOps Orchestration Platform software, documentation, and updates (“Software”)

#### 1. Grant of license

Subject to payment of applicable fees and compliance with this Agreement, Licensor grants Licensee a **non-exclusive, non-transferable** license to install and use the Software solely for Licensee’s internal business operations during the **Subscription Term**.

#### 2. Restrictions

Licensee shall not:

- Copy, modify, or create derivative works of the Software except as expressly permitted in writing
- Reverse engineer, decompile, or disassemble the Software except where prohibited by law
- Sublicense, resell, host for third parties, or use the Software to operate a competing service
- Remove proprietary notices or circumvent license enforcement (feature gates, key management)
- Use the Software in violation of applicable law or export control regulations

#### 3. Ownership

The Software, all copies, and intellectual property rights remain the exclusive property of Licensor. No rights are granted except as expressly stated.

#### 4. Subscription and support

- **Tier:** [Starter / Pro / Enterprise]
- **Support level:** [Community / Priority / Dedicated CSM per order form]
- **SLA:** As defined in the Order Form (Enterprise only unless otherwise stated)

#### 5. Data and privacy

- Licensee retains ownership of **Customer Data** processed by the Software
- Licensor processes personal data per the **Data Processing Agreement (DPA)** when applicable
- Audit logs generated by the Software are part of the platform integrity controls

#### 6. Confidentiality

Each party protects the other’s confidential information with reasonable care. The Software and pricing are Licensor confidential information.

#### 7. Warranty disclaimer

THE SOFTWARE IS PROVIDED **“AS IS”** EXCEPT AS EXPRESSLY SET IN THE ORDER FORM. LICENSOR DISCLAIMS ALL IMPLIED WARRANTIES INCLUDING MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE.

#### 8. Limitation of liability

TO THE MAXIMUM EXTENT PERMITTED BY LAW, LICENSOR’S AGGREGATE LIABILITY SHALL NOT EXCEED FEES PAID BY LICENSEE IN THE **TWELVE (12) MONTHS** PRECEDING THE CLAIM. NEITHER PARTY IS LIABLE FOR INDIRECT, INCIDENTAL, OR CONSEQUENTIAL DAMAGES.

#### 9. Term and termination

- This Agreement begins on the Effective Date and continues for the Subscription Term
- Either party may terminate for material breach not cured within **30 days** of notice
- Upon termination, Licensee must cease use and destroy copies except archived audit records required by law

#### 10. Governing law

This Agreement is governed by the laws of **[JURISDICTION]**, excluding conflict-of-law rules. Courts in **[VENUE]** have exclusive jurisdiction unless otherwise required by mandatory law.

#### 11. Entire agreement

This EULA, the Order Form, DPA, and any **Business Associate Agreement (BAA)** for HIPAA customers constitute the entire agreement and supersede prior discussions.

**Contact for legal notices:** [LEGAL@COMPANY.COM]

---

## 18. Frequently asked questions (FAQs)

### General

**Q: Do I need to be an AI expert to use the platform?**  
A: No. Operators work through dashboards, approvals, and connectors. AI is embedded in agents; you govern **modes** and **policies**.

**Q: Will the platform automatically change production without asking?**  
A: Only if an agent is in **Autonomous** mode, policies allow it, and confidence thresholds are met. Default onboarding keeps production in **Advisory** or **Supervised**.

**Q: What is the difference between the website and the dashboard?**  
A: The **website** is public marketing. The **dashboard** is where you operate agents and connectors.

### Security and compliance

**Q: Can audit logs be deleted?**  
A: No. Database triggers block UPDATE/DELETE on audit tables. This is intentional for compliance.

**Q: Are LLM prompts stored?**  
A: Only cryptographic **hashes** of prompts are stored by default. Admins can request audited prompt access.

**Q: Which compliance frameworks are supported out of the box?**  
A: Mappings for SOC 2, ISO 27001, GDPR, and HIPAA are included. Your auditor still validates your deployment.

**Q: Is air-gapped deployment supported?**  
A: Yes, on Enterprise tier with `values-airgapped.yaml` and local LLM option.

### Connectors and agents

**Q: How many connectors can I use?**  
A: Starter: 10. Pro and Enterprise: 31+ native types. Enterprise may add custom connectors.

**Q: Does the platform support GitLab?**  
A: The current connector registry includes **GitHub** and **Bitbucket**. GitLab may be on the roadmap—confirm with your account team.

**Q: How do I add a new tool?**  
A: Use **Connectors → New**, select the type, provide least-privilege credentials, and run **Test**.

**Q: What happens if a connector fails health check?**  
A: Agents depending on it receive lower confidence scores and may require manual approval.

### Deployment and operations

**Q: Docker Compose vs Kubernetes?**  
A: Compose is for evaluation and small pilots. Production should use **Helm on Kubernetes 1.27+**.

**Q: How do I upgrade?**  
A: `helm upgrade` plus Alembic migrations (`make migrate`). Follow [upgrade guide](./operations/upgrade-guide.md).

**Q: What are the default dev passwords?**  
A: Documented in README for local use only. **Rotate immediately** in any shared or production environment.

### Licensing and billing

**Q: Can I mix agent modes across environments?**  
A: Yes. Typical pattern: Advisory everywhere week 1; Supervised in staging week 2–3; Autonomous only where approved.

**Q: Who can promote an agent to Autonomous?**  
A: **Admin** or **super_admin**, after eligibility checks and security sign-off.

---

## 19. Troubleshooting

| Symptom | Likely cause | What to do |
|---------|--------------|------------|
| `/ready` fails | Postgres or Vault down | Check `docker compose ps` or `kubectl get pods`; verify `DATABASE_URL`, `VAULT_ADDR` |
| Login works but API 403 | Role or OPA denial | Confirm Keycloak role mapping; check OPA logs; call `/api/v1/permissions/me` |
| Empty knowledge graph | Neo4j not seeded | Run `scripts/seed_knowledge_graph.py` or `POST /api/v1/knowledge-graph/seed` |
| Connector test fails | Bad credentials or TLS | Re-enter token in Vault path; verify outbound firewall |
| Slack approvals silent | Bot not installed | Verify `SLACK_*` secrets; reinstall Slack app scopes |
| MFA loop | Clock skew or wrong TOTP | Sync NTP on client; re-enroll MFA device in Keycloak |
| High LLM cost | Autonomous agents without caps | Review `/llm`; tighten confidence; stay in Supervised |
| Audit verify fails | DB tampering or restore corruption | Stop processing; preserve volume; engage security incident process |

### Log locations

| Environment | API logs |
|-------------|----------|
| Compose | `docker compose logs api-gateway` |
| Kubernetes | `kubectl logs deploy/aiops-platform-api-gateway -n aiops` |

---

## 20. Glossary

| Term | Definition |
|------|------------|
| **ABAC** | Attribute-Based Access Control |
| **Advisory mode** | Agent recommends only; humans execute |
| **Agent** | Specialized automation worker (CI/CD, Monitoring, etc.) |
| **AIOps** | AI for IT operations—using ML/AI on operational data |
| **AppRole** | Vault authentication method for machines |
| **Autonomous mode** | Agent may execute without approval when policy allows |
| **Blast radius** | Set of services affected by a failure |
| **Connector** | Integration plugin to external tools |
| **DSR** | Data Subject Request (GDPR) |
| **Helm** | Kubernetes package manager |
| **JWKS** | JSON Web Key Set for JWT verification |
| **LangGraph** | Framework for stateful agent workflows |
| **LoRA** | Low-rank adaptation for efficient model fine-tuning |
| **MTTR** | Mean time to remediate |
| **OIDC** | OpenID Connect authentication |
| **OPA** | Open Policy Agent |
| **PKCE** | Proof Key for Code Exchange (OAuth security) |
| **RAG** | Retrieval-Augmented Generation |
| **SoD** | Separation of Duties |
| **Supervised mode** | Human approval required before execution |
| **Transit (Vault)** | Encryption-as-a-service for secrets |
| **Vault** | HashiCorp secrets management |

---

## 21. Document history and support

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | May 2026 | Initial comprehensive platform manual |

**Internal references**

- Repository README: `/README.md`
- Operations runbooks: `/docs/operations/`
- Compliance mappings: `/docs/compliance/`
- Helm chart: `/infra/helm/aiops-platform/`

**Support channels (fill per contract)**

| Tier | Channel |
|------|---------|
| Starter | Community documentation + email |
| Pro | Priority support ticket queue |
| Enterprise | Dedicated CSM + SLA-backed response |

---

*End of Platform Manual*
