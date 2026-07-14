#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

ENV_FILE="infra/demo/.env.demo"
EXAMPLE="infra/demo/.env.demo.example"

if [[ ! -f "$ENV_FILE" ]]; then
  cp "$EXAMPLE" "$ENV_FILE"
  echo "Created $ENV_FILE from example"
fi

chmod +x infra/demo/vault/init-demo.sh 2>/dev/null || true
chmod +x infra/demo/demo-entrypoint.sh 2>/dev/null || true

echo "Starting demo containers..."
docker compose --project-name aiops-demo \
  -f infra/demo/docker-compose.demo.yml \
  --env-file "$ENV_FILE" \
  up -d --build

echo "Waiting for API health (migrations + seed run inside the container)..."
for i in $(seq 1 90); do
  if curl -sf http://localhost:8100/health >/dev/null 2>&1; then
    break
  fi
  if [ "$i" -eq 90 ]; then
    echo "ERROR: API gateway did not become healthy in time."
    echo "Check logs: docker logs aiops-demo-api-gateway --tail 50"
    exit 1
  fi
  sleep 2
done

cat <<'BANNER'

  ╔══════════════════════════════════════════════════════════════╗
  ║           Purplehornbill DEMO environment ready              ║
  ╠══════════════════════════════════════════════════════════════╣
  ║  Dashboard:  http://localhost:3100  (run: make dev-web-demo) ║
  ║  API:        http://localhost:8100                           ║
  ║  Keycloak:   http://localhost:8180                           ║
  ║  Logins:     superadmin/SuperAdminDemo!                      ║
  ║              admin/AdminDemo!  operator/OperatorDemo!        ║
  ║              viewer/ViewerDemo!                              ║
  ║  Scenarios:  open /demo in the dashboard                     ║
  ╚══════════════════════════════════════════════════════════════╝

BANNER
