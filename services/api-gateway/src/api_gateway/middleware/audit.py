"""Audit middleware — emits audit events for API requests."""

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome
from api_gateway.database import async_session_factory
from api_gateway.services.audit import AuditService

logger = logging.getLogger(__name__)

SKIP_PATHS = {"/health", "/ready", "/metrics", "/docs", "/openapi.json", "/redoc"}


class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        if request.url.path in SKIP_PATHS or request.method == "OPTIONS":
            return await call_next(request)

        response = await call_next(request)

        try:
            actor_id = "anonymous"
            actor_type = ActorType.USER
            if hasattr(request.state, "user") and request.state.user:
                actor_id = request.state.user.get("sub", "anonymous")
                actor_type = ActorType.USER

            outcome = AuditOutcome.SUCCESS if response.status_code < 400 else AuditOutcome.FAILURE
            if response.status_code == 403:
                outcome = AuditOutcome.DENIED

            event = AuditEventCreate(
                actor_type=actor_type,
                actor_id=actor_id,
                action=f"api.{request.method.lower()}.{request.url.path}",
                resource_type="api_endpoint",
                resource_id=request.url.path,
                outcome=outcome,
                metadata={
                    "method": request.method,
                    "status_code": response.status_code,
                    "query": str(request.query_params) if request.query_params else None,
                },
                ip_address=request.client.host if request.client else None,
                session_id=request.headers.get("X-Session-ID"),
            )

            async with async_session_factory() as session:
                audit = AuditService(session)
                await audit.record(event)
                await session.commit()
        except Exception:
            logger.exception("Failed to record audit event for %s %s", request.method, request.url.path)

        return response
