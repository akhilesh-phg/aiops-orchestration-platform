"""AIOps Platform API Gateway — FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api_gateway.config import settings
from api_gateway.database import Base, async_session_factory, engine
from api_gateway.middleware.audit import AuditMiddleware
from api_gateway.middleware.auth import AuthMiddleware
from api_gateway.middleware.errors import register_exception_handlers
from api_gateway.middleware.logging_sanitize import SanitizedLoggingMiddleware
from api_gateway.middleware.rbac import RBACMiddleware
from api_gateway.middleware.security_headers import SecurityHeadersMiddleware
from api_gateway.middleware.demo_tenant import DemoTenantMiddleware, register_tenant_filter
from api_gateway.middleware.session import SessionMiddleware
from api_gateway.routers import (
    activity,
    agents,
    approvals,
    audit,
    auth,
    classification,
    compliance,
    eu_ai_act,
    connectors,
    enterprise,
    health,
    knowledge_graph,
    llm,
    permissions,
    reports,
    slack,
    vault,
)
from api_gateway.services.knowledge_graph import get_knowledge_graph_service
from api_gateway.services.llm_observer import register_litellm_callbacks

if settings.demo_mode:
    from api_gateway.services.llm_fake import register_fake_litellm_callbacks

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database schema initialized")

    if settings.demo_mode and settings.mock_llm:
        register_fake_litellm_callbacks(async_session_factory)
    else:
        register_litellm_callbacks(async_session_factory)

    register_tenant_filter()

    async with async_session_factory() as seed_session:
        from api_gateway.services.compliance_platform.seeds import seed_compliance_platform

        counts = await seed_compliance_platform(seed_session)
        await seed_session.commit()
        logger.info("Compliance platform seeds loaded", **counts)

    kg = get_knowledge_graph_service()
    if kg.enabled:
        try:
            await kg.connect()
            logger.info("Knowledge graph connected", uri=settings.neo4j_uri)
        except Exception as exc:
            logger.warning("Knowledge graph unavailable", error=str(exc))

    logger.info("API Gateway started", env=settings.api_env)
    yield

    await kg.close()
    await engine.dispose()
    logger.info("API Gateway shutdown")


def create_app() -> FastAPI:
    app = FastAPI(
        title="AIOps Orchestration Platform API",
        description="API Gateway for the AIOps Orchestration Platform",
        version="0.1.0",
        docs_url="/docs" if settings.api_debug else None,
        redoc_url="/redoc" if settings.api_debug else None,
        lifespan=lifespan,
    )

    register_exception_handlers(app)

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(SanitizedLoggingMiddleware)
    app.add_middleware(AuditMiddleware)
    app.add_middleware(DemoTenantMiddleware)
    app.add_middleware(SessionMiddleware)
    app.add_middleware(RBACMiddleware)
    app.add_middleware(AuthMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Session-ID", "X-Request-ID", "Sec-GPC"],
        max_age=600,
    )

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(audit.router)
    app.include_router(vault.router)
    app.include_router(activity.router)
    app.include_router(agents.router)
    app.include_router(approvals.router)
    app.include_router(connectors.router)
    app.include_router(llm.router)
    app.include_router(knowledge_graph.router)
    app.include_router(reports.router)
    app.include_router(classification.router)
    app.include_router(permissions.router)
    app.include_router(slack.router)
    app.include_router(compliance.router)
    from api_gateway.routers import compliance_platform

    app.include_router(compliance_platform.router)
    from api_gateway.routers import compliance_frameworks

    app.include_router(compliance_frameworks.router)
    from api_gateway.routers import compliance_emerging

    app.include_router(compliance_emerging.router)
    app.include_router(eu_ai_act.router)
    app.include_router(enterprise.router)

    from api_gateway.routers import demo as demo_router

    app.include_router(demo_router.router)

    if settings.demo_mode:
        from api_gateway.routers import demo_control

        app.include_router(demo_control.router)

    @app.get("/api/v1")
    async def api_root() -> dict:
        return {
            "service": "aiops-api-gateway",
            "version": "0.1.0",
            "api_version": settings.api_version,
        }

    return app


app = create_app()


def run() -> None:
    import uvicorn

    uvicorn.run(
        "api_gateway.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_debug,
    )


if __name__ == "__main__":
    run()
