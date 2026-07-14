# AIOps Platform — Deployment Runbook

Step-by-step procedures for Docker Compose (POC) and Helm (production) deployments.

## Prerequisites

| Mode | Requirements |
|------|----------------|
| **All modes** | DNS entry, TLS certificate (or internal CA), outbound access to LLM APIs (unless air-gapped) |
| **Docker Compose** | VM: 8 vCPU, 32 GB RAM, 100 GB SSD; Docker 24+; Compose v2 |
| **Kubernetes** | K8s 1.27+; 3+ nodes; StorageClass; Ingress controller |
| **Air-gapped** | Harbor with pre-loaded images; GPU node for local LLM (optional) |

---

## Option A: Docker Compose (POC / evaluation)

**Duration:** 1–2 days

### 1. Install

```bash
chmod +x infra/scripts/install-compose.sh
./infra/scripts/install-compose.sh --seed-agents --seed-graph
```

For TLS-enabled dev stack:

```bash
./infra/scripts/install-compose.sh --secure --seed-agents --seed-graph
```

### 2. Verify health

```bash
curl -s http://localhost:8000/health | jq .
curl -s http://localhost:8000/ready | jq .
```

### 3. Configure connectors

Use the dashboard **Settings → Connectors** or API `POST /api/v1/connectors` with Vault-stored credentials. Phase 1 connectors: GitHub, GitLab, Kubernetes, Prometheus, PagerDuty, Slack.

### 4. Run E2E demo

```bash
uv run python scripts/demo_e2e_cicd_flow.py
```

Expected flow: simulated commit → CI failure → CI/CD agent recommends fix → operator approves → redeploy recorded in knowledge graph.

### 5. Rollback / uninstall

```bash
cd infra
docker compose down          # keep volumes
docker compose down -v       # full reset
```

---

## Option B: Helm (production pilot)

**Duration:** 1–2 weeks

### 1. Prepare cluster

- Provision K8s 1.27+ (EKS, GKE, AKS, or on-prem)
- Install Ingress (NGINX or AWS ALB)
- Create namespace: `kubectl create namespace aiops`

### 2. Install (on-prem)

```bash
helm install aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-onprem.yaml \
  --set ingress.host=aiops.internal.example.com \
  --set postgres.auth.password="<strong-password>" \
  --set neo4j.auth.password="<strong-password>" \
  -n aiops
```

### 3. Install (AWS / EKS)

```bash
helm install aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-aws.yaml \
  --set ingress.host=aiops.example.com \
  --set postgres.external.host="<rds-endpoint>" \
  --set redis.external.host="<elasticache-endpoint>" \
  -n aiops
```

### 4. Post-install

1. **Vault:** Initialize and unseal; configure transit keys and connector secret paths.
2. **Keycloak:** Import realm; configure customer SSO (SAML/OIDC).
3. **Slack:** Install app; set `SLACK_SIGNING_SECRET` and `SLACK_BOT_TOKEN` in secrets.
4. **Knowledge graph:** `POST /api/v1/knowledge-graph/seed` or run `scripts/seed_knowledge_graph.py`.
5. **Agents:** Run in **Advisory** mode for week 1; promote to Supervised after trust is established.

### 5. Verify audit trail

```bash
kubectl port-forward svc/aiops-platform-api-gateway 8000:8000 -n aiops
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/audit/events?limit=10
```

### 6. Upgrade

```bash
helm upgrade aiops-platform ./infra/helm/aiops-platform \
  -f infra/helm/aiops-platform/values.yaml \
  -f infra/helm/aiops-platform/values-onprem.yaml \
  -n aiops
```

### 7. Rollback / uninstall

```bash
helm rollback aiops-platform 1 -n aiops
helm uninstall aiops-platform -n aiops   # PVCs retained by default
```

Disable individual agents via feature gates without full uninstall.

---

## Troubleshooting

| Symptom | Check |
|---------|--------|
| API unhealthy | `kubectl logs deploy/aiops-platform-api-gateway`; Postgres connectivity |
| Knowledge graph empty | Neo4j pod status; `NEO4J_URI`; run seed endpoint |
| Auth failures | Keycloak realm import; JWT issuer URL |
| OPA denials | `kubectl logs` OPA pod; role assignments in Keycloak |

## Related documents

- [Sizing guide](./sizing-guide.md)
- [Customer onboarding](./customer-onboarding.md)
