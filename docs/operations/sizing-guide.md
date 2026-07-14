# AIOps Platform — Sizing Guide

> **Status:** Phase 2 — load test suite added (`scripts/loadtest/`). Run k6/Locust against your deployment and update validated numbers below.

## Deployment tiers

| Deployment size | Profile | Nodes / VM | Total CPU | Total RAM | Storage | GPU |
|-----------------|---------|------------|-----------|-----------|---------|-----|
| Evaluation / POC | Docker Compose | 1 VM | 8 vCPU | 32 GB | 100 GB SSD | Not required |
| Small production | K8s (3 nodes) | 3 | 12 vCPU | 48 GB | 200 GB SSD | Not required |
| Medium production | K8s (5–7 nodes) | 5–7 | 40–56 vCPU | 160–224 GB | 500 GB SSD | Optional (local LLM) |
| Large / enterprise | K8s (10+ nodes) | 10+ | 80+ vCPU | 320+ GB | 1+ TB SSD | 1–2× A100 (vLLM HA) |

## Per-service resources (Kubernetes)

| Component | Replicas (small) | CPU request | Memory request | Notes |
|-----------|------------------|-------------|----------------|-------|
| API Gateway | 2 | 500m | 512Mi | HPA to 10 pods at 70% CPU |
| Web Dashboard | 2 | 100m | 256Mi | Next.js SSR |
| PostgreSQL | 1 | 1 | 2Gi | Audit logs, agents, approvals |
| Redis | 1 | 250m | 512Mi | Sessions, Celery broker |
| Neo4j | 1 | 500m | 2Gi | Knowledge graph v1 |
| Qdrant | 1 | 500m | 1Gi | RAG (Phase 2+) |
| Vault | 1–3 | 250m | 512Mi | HA mode in production |
| Keycloak | 1–2 | 500m | 1Gi | SSO |

## Database sizing (per customer)

| Database | ~50 services | ~200 services | ~500+ services | Growth |
|----------|--------------|---------------|------------------|--------|
| PostgreSQL | 5 GB | 20 GB | 50 GB | ~10 GB/year per 100 agent actions/day |
| Neo4j | 1 GB | 5 GB | 15 GB | ~2 GB/year per 100 services |
| Qdrant | 500 MB | 2 GB | 5 GB | ~2 GB per 100K embedded documents |
| Redis | 512 MB | 2 GB | 4 GB | Bounded (eviction) |

## Network

- **Inter-service:** ~100 Mbps sustained (medium deployment)
- **External:** ~10–50 Mbps (LLM APIs, connectors)
- **WebSocket:** ~1 Mbps per 100 concurrent dashboard users

## Performance targets (Phase 2 validation)

| Metric | Target | Validated (run load tests) |
|--------|--------|----------------------------|
| API throughput | 2,000 req/s per API gateway pod | Run `k6 run scripts/loadtest/k6-smoke.js` |
| Knowledge graph query | 100ms p95 for 2-hop traversals (10K nodes) | `GET /api/v1/knowledge-graph/impact/{service}` |
| Dashboard initial load | 2s p95 | — |
| Approval round-trip | &lt; 30s (Slack click → agent execution) | — |
| Classification API | 50ms p95 | `POST /api/v1/classification/classify` |

### Load testing

```bash
# k6 smoke test (25 VUs peak)
k6 run scripts/loadtest/k6-smoke.js

# Locust (interactive UI on :8089)
locust -f scripts/loadtest/locustfile.py --host http://localhost:8000
```

## Phase 2 additions

| Component | Notes |
|-----------|-------|
| 14 additional connectors | See [connector access matrix](./connector-access-matrix.md) |
| 6 additional agents | Infrastructure, Security, Cost, Documentation, Testing, Release |
| Data classifier | CPU-only; Presidio optional for enhanced PII detection |
| OPA | 256Mi per replica recommended |

## Related documents

- [Deployment runbook](./deployment-runbook.md)
- [Customer onboarding](./customer-onboarding.md)
- [Connector access matrix](./connector-access-matrix.md)
