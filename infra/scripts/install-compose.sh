#!/usr/bin/env bash
# AIOps Platform — Docker Compose installer for POC / evaluation deployments.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INFRA_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
REPO_ROOT="$(cd "${INFRA_DIR}/.." && pwd)"

COMPOSE_FILES=(-f "${INFRA_DIR}/docker-compose.yml")
SECURE=false
SEED_AGENTS=false
SEED_GRAPH=false

usage() {
  cat <<EOF
AIOps Platform Docker Compose Installer

Usage: $(basename "$0") [options]

Options:
  --secure          Use docker-compose.secure.yml overlay (TLS)
  --seed-agents     Seed default CI/CD and Monitoring agents
  --seed-graph      Seed knowledge graph demo data
  --help            Show this help

Prerequisites:
  - Docker 24+ and Docker Compose v2
  - 8 vCPU, 32 GB RAM recommended (see docs/operations/sizing-guide.md)

EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --secure) SECURE=true; shift ;;
    --seed-agents) SEED_AGENTS=true; shift ;;
    --seed-graph) SEED_GRAPH=true; shift ;;
    --help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if ! command -v docker >/dev/null 2>&1; then
  echo "Error: docker is not installed" >&2
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "Error: docker compose v2 is required" >&2
  exit 1
fi

if [[ "${SECURE}" == "true" ]]; then
  COMPOSE_FILES+=(-f "${INFRA_DIR}/docker-compose.secure.yml")
  if [[ ! -f "${INFRA_DIR}/certs/dev-ca.crt" ]]; then
    echo "Generating dev TLS certificates..."
    bash "${INFRA_DIR}/scripts/generate-dev-certs.sh"
  fi
fi

cd "${INFRA_DIR}"
echo "Starting AIOps platform stack..."
docker compose "${COMPOSE_FILES[@]}" up -d --build

echo "Waiting for API gateway health..."
for i in $(seq 1 60); do
  if curl -sf http://localhost:8000/health >/dev/null 2>&1; then
    echo "API gateway is healthy"
    break
  fi
  if [[ "$i" -eq 60 ]]; then
    echo "Warning: API gateway did not become healthy in time" >&2
  fi
  sleep 2
done

if [[ "${SEED_AGENTS}" == "true" ]]; then
  echo "Seeding agents..."
  (cd "${REPO_ROOT}" && DATABASE_URL="postgresql+asyncpg://aiops:aiops_dev_password@localhost:5432/aiops" \
    uv run python scripts/seed_phase1_agents.py) || echo "Agent seed skipped (uv/db may be unavailable)"
fi

if [[ "${SEED_GRAPH}" == "true" ]]; then
  echo "Seeding knowledge graph..."
  (cd "${REPO_ROOT}" && NEO4J_URI="bolt://localhost:7687" \
    uv run python scripts/seed_knowledge_graph.py) || echo "Graph seed skipped"
fi

cat <<EOF

AIOps Platform is running.

  API:       http://localhost:8000
  Dashboard: http://localhost:3000  (run: cd apps/web && pnpm dev)
  Keycloak:  http://localhost:8080  (admin / admin)
  Neo4j:     http://localhost:7474  (neo4j / aiops_dev_password)

Next steps:
  1. Run E2E demo:  uv run python scripts/demo_e2e_cicd_flow.py
  2. Read runbook:  docs/operations/deployment-runbook.md

To stop:  cd infra && docker compose down
To reset: cd infra && docker compose down -v

EOF
