# AIOps Orchestration Platform

Security-first AI-powered DevOps orchestration platform. Phase 1 foundation delivers the monorepo scaffold, local infrastructure, API gateway, web dashboard, Keycloak auth, Vault integration, immutable audit logs, and CI pipeline.

**Full documentation:** See the [Platform Manual](docs/PLATFORM_MANUAL.md) for the complete product and operations guide (overview, functionality, tech stack, deployment, customization, EULA, FAQs, and more). The [docs index](docs/README.md) lists all runbooks and compliance mappings.

## Architecture

- **Frontend**: Next.js 15, Tailwind CSS v4, Shadcn/ui components
- **API**: FastAPI (Python 3.12), SQLAlchemy 2.0, Alembic migrations
- **Auth**: Keycloak 24 (OIDC, 4 roles, MFA for admin roles)
- **Secrets**: HashiCorp Vault (transit encryption, KV v2, AppRole)
- **Data**: PostgreSQL 16, Redis 7, Neo4j 5, Qdrant
- **CI**: GitHub Actions with Semgrep SAST and Trivy container scanning

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ and pnpm 9+
- Python 3.12+ and [uv](https://docs.astral.sh/uv/)

### 1. Install dependencies

```bash
make install
cp .env.example .env
```

### 2. Start infrastructure

```bash
make up
```

Services:

| Service    | URL                    |
|-----------|------------------------|
| API       | http://localhost:8000  |
| Keycloak  | http://localhost:8080  |
| Vault     | http://localhost:8200  |
| Postgres  | localhost:5432         |
| Redis     | localhost:6379         |
| Neo4j     | http://localhost:7474  |
| Qdrant    | http://localhost:6333  |

### 3. Run migrations

```bash
make migrate
```

### 4. Start development servers

```bash
# Terminal 1 — API
make dev-api

# Terminal 2 — Web dashboard
make dev-web
```

Open http://localhost:3000

### TLS development mode

```bash
make up-secure   # Generates certs and starts TLS-enabled stack
```

## Keycloak

Default realm: `aiops`

| User       | Password        | Role         | MFA Required |
|-----------|-----------------|--------------|--------------|
| superadmin | SuperAdmin123! | super_admin  | Yes          |
| admin      | Admin123!      | admin        | Yes          |
| operator   | Operator123!   | operator     | No           |
| viewer     | Viewer123!     | viewer       | No           |

Keycloak admin console: `admin` / `admin`

## Vault

Dev mode token: `dev-root-token`

After startup, `vault-init` configures:
- KV v2 at `secret/`
- Transit key `tenant-key`
- AppRole for `api-gateway`

## API Endpoints

| Endpoint              | Description              |
|----------------------|--------------------------|
| `GET /health`        | Liveness probe           |
| `GET /ready`         | Readiness (DB + Vault)   |
| `GET /api/v1`        | API info                 |
| `GET /api/v1/audit/events` | List audit events  |
| `GET /api/v1/audit/verify` | Verify hash chain  |
| `GET /api/v1/vault/health` | Vault status       |

## Project Structure

```
apps/web/                  Next.js dashboard
packages/ui/               Shared Shadcn/ui components
packages/shared-types/     TypeScript types
packages/shared-python/    Python shared utilities (Vault, audit models)
services/api-gateway/      FastAPI API gateway
infra/                     Docker Compose, Vault, Keycloak, TLS certs
.github/workflows/         CI pipeline
```

## Development Commands

```bash
make test      # Run Python tests
make lint      # Ruff + TypeScript typecheck
make down      # Stop Docker Compose stack
```

## Security Notes

- Audit log table is **append-only** (PostgreSQL triggers block UPDATE/DELETE)
- Each audit event includes a **SHA-256 hash chain** for tamper detection
- Security headers (CSP, HSTS, X-Frame-Options) applied on all API responses
- LLM interactions logged via LiteLLM callbacks (prompt stored as hash only)
