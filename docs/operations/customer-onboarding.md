# AIOps Platform — Customer Onboarding Checklist

Use this checklist when onboarding a new customer deployment (POC or production).

## Team roles and effort

| Role | POC effort | Production effort | Responsibilities |
|------|------------|-------------------|------------------|
| **Platform / Infra engineer** | 4–8 hours | 2–3 days | Provision VM or K8s; run installer or `helm install`; networking, TLS, GPU (if on-prem LLM) |
| **DevOps lead** | 2–4 hours | 1–2 days | Connector credentials; approval policies; confidence thresholds; validate Advisory mode |
| **Security / compliance** | 1–2 hours | 1–2 days | Review security architecture; SSO; network policies; data handling sign-off |
| **IT admin** | 1 hour | 2–4 hours | Slack app install; DNS; SSO provider configuration |

**Ongoing:** 2–4 hours/month — `helm upgrade`, review agent activity reports, tune policies, promote agent modes.

---

## Pre-install checklist

- [ ] Deployment mode chosen: **Docker Compose** (POC) or **Helm** (production)
- [ ] Sizing reviewed against [sizing guide](./sizing-guide.md)
- [ ] DNS record created for platform hostname
- [ ] TLS certificate or CA available
- [ ] Outbound firewall rules for connectors and LLM APIs (or air-gapped plan documented)
- [ ] Customer SSO metadata (SAML/OIDC) available for Keycloak

---

## Day 1 — Install

- [ ] Run `./infra/scripts/install-compose.sh` **or** `helm install` per [deployment runbook](./deployment-runbook.md)
- [ ] Verify `/health` and `/ready` endpoints
- [ ] Keycloak admin access confirmed; realm imported
- [ ] Vault initialized (production) or dev mode acknowledged (POC)
- [ ] Slack app installed in customer workspace (if using Slack bot)
- [ ] Default roles assigned: Super Admin, Admin, Operator, Viewer

---

## Day 2–3 — Connect tools

- [ ] GitHub and/or GitLab connector configured (repo read, Actions/workflow scope)
- [ ] Kubernetes connector configured (namespace-scoped RBAC)
- [ ] Prometheus connector configured (read alerts/metrics)
- [ ] PagerDuty connector configured (read incidents, optional acknowledge)
- [ ] Slack connector verified (events + interactive approvals)
- [ ] Knowledge graph seeded: `POST /api/v1/knowledge-graph/seed`
- [ ] Service dependency map visible on dashboard **Knowledge Graph** page

---

## Week 1 — Advisory mode

- [ ] CI/CD and Monitoring agents created in **Advisory** mode
- [ ] Run E2E demo: `uv run python scripts/demo_e2e_cicd_flow.py`
- [ ] Team reviews recommendations in dashboard and Slack (no auto-execution)
- [ ] Audit log viewer checked — all agent actions logged
- [ ] LLM cost widget reviewed for token/cost visibility
- [ ] Agent activity report reviewed: `GET /api/v1/reports/agent-activity`

---

## Week 2–3 — Supervised mode

- [ ] Agents promoted to **Supervised** for staging environment
- [ ] Approval queue workflow tested (dashboard + Slack)
- [ ] Confidence thresholds tuned per customer risk appetite
- [ ] Rejected/low-confidence actions reviewed in audit log

---

## Week 4+ — Autonomous mode (optional)

- [ ] Staging agents promoted to **Autonomous** after successful supervised period
- [ ] Production promotion approved by DevOps lead and Security
- [ ] Runbooks linked in knowledge graph for recurring incident patterns
- [ ] Monthly review scheduled for reports and policy updates

---

## Sign-off

| Item | Owner | Date |
|------|-------|------|
| Platform installed and healthy | Infra | |
| Connectors validated | DevOps | |
| Security review complete | Security | |
| Advisory mode walkthrough done | DevOps | |
| Audit trail verified | Security | |

## Related documents

- [Deployment runbook](./deployment-runbook.md)
- [Sizing guide](./sizing-guide.md)
