FROM python:3.12-slim AS base

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY pyproject.toml /app/
COPY packages/shared-python /app/packages/shared-python
COPY services/connectors /app/services/connectors
COPY services/orchestrator /app/services/orchestrator
COPY services/fine-tuning /app/services/fine-tuning
COPY services/risk-classifier /app/services/risk-classifier
COPY services/api-gateway /app/services/api-gateway
COPY scripts/demo /app/scripts/demo

WORKDIR /app/services/api-gateway
RUN uv sync --frozen 2>/dev/null || uv sync

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Default: just start uvicorn. Demo compose overrides with entrypoint that migrates+seeds first.
CMD ["uv", "run", "uvicorn", "api_gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]
