"""RBAC + OPA authorization middleware."""

from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from api_gateway.middleware.auth import PUBLIC_PATHS
from api_gateway.services.opa import OPAService

logger = logging.getLogger(__name__)


class RBACMiddleware(BaseHTTPMiddleware):
    """Enforces role-based access via OPA with RBAC fallback."""

    def __init__(self, app, opa_service: OPAService | None = None) -> None:
        super().__init__(app)
        self._opa = opa_service or OPAService()

    async def dispatch(self, request: Request, call_next) -> Response:
        if request.method == "OPTIONS":
            return await call_next(request)

        path = request.url.path
        if path in PUBLIC_PATHS or path.endswith("/activity/ws") or not path.startswith("/api/v1"):
            return await call_next(request)

        user = getattr(request.state, "user", None)
        if not user:
            return await call_next(request)

        allowed, reason = await self._opa.authorize(
            user_id=user.get("sub", "unknown"),
            roles=user.get("roles", []),
            method=request.method,
            path=path,
        )

        if not allowed:
            logger.info("Access denied: %s %s reason=%s", request.method, path, reason)
            return JSONResponse(
                status_code=403,
                content={"detail": "Insufficient permissions", "reason": reason},
            )

        return await call_next(request)
