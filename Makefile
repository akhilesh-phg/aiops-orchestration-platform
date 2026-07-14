.PHONY: dev up up-secure down certs install migrate test lint demo-up demo-down demo-reset dev-web-demo

install:
	pnpm install
	uv sync

certs:
	chmod +x infra/scripts/generate-dev-certs.sh
	./infra/scripts/generate-dev-certs.sh

up:
	docker compose -f infra/docker-compose.yml up -d

up-secure: certs
	docker compose -f infra/docker-compose.yml -f infra/docker-compose.secure.yml up -d

down:
	docker compose -f infra/docker-compose.yml down

migrate:
	cd services/api-gateway && uv run alembic upgrade head

dev-api:
	cd services/api-gateway && uv run uvicorn api_gateway.main:app --reload --host 0.0.0.0 --port 8000

dev-web:
	pnpm --filter @aiops/web dev

dev-web-demo:
	pnpm --filter @aiops/web dev:demo

test:
	uv run pytest services/api-gateway/tests -v

lint:
	uv run ruff check services packages
	pnpm typecheck

demo-up:
	chmod +x scripts/demo/demo-up.sh scripts/demo/demo-down.sh scripts/demo/demo-reset.sh infra/demo/vault/init-demo.sh infra/demo/demo-entrypoint.sh
	./scripts/demo/demo-up.sh

demo-down:
	./scripts/demo/demo-down.sh

demo-reset:
	./scripts/demo/demo-reset.sh
