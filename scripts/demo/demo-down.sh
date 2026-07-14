#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

ENV_FILE="infra/demo/.env.demo"
if [[ ! -f "$ENV_FILE" ]]; then
  ENV_FILE="infra/demo/.env.demo.example"
fi

docker compose --project-name aiops-demo \
  -f infra/demo/docker-compose.demo.yml \
  --env-file "$ENV_FILE" \
  down -v

echo "Demo stack stopped and volumes removed."
