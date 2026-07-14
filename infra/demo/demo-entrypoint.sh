#!/usr/bin/env sh
set -e

cd /app/services/api-gateway

echo "Running Alembic migrations..."
uv run alembic upgrade head 2>&1

echo "Seeding demo data..."
uv run python /app/scripts/demo/seed_demo.py 2>&1

echo "Starting API gateway..."
exec uv run uvicorn api_gateway.main:app --host 0.0.0.0 --port 8000
