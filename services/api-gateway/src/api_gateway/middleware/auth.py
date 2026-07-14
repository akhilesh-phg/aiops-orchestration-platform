"""JWT authentication middleware."""

from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from api_gateway.services.auth import AuthService

logger = logging.getLogger(__name__)

PUBLIC_PATHS = {
    "/health",
    "/ready",
    "/metrics",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/api/v1",
    "/api/v1/info",
    "/api/v1/auth/login",
    "/api/v1/auth/refresh",
    "/api/v1/auth/forgot-password",
    "/api/v1/auth/mfa/verify",
    "/api/v1/slack/events",
    "/api/v1/slack/commands",
    "/api/v1/public/whistleblower",
    "/api/v1/vendors/public/subprocessors",
    "/api/v1/public/subprocessors/subscribe",
}


class AuthMiddleware(BaseHTTPMiddleware):
    """Validates Bearer JWT tokens and attaches user claims to request.state."""

    def __init__(self, app, auth_service: AuthService | None = None) -> None:
        super().__init__(app)
        self._auth = auth_service or AuthService()

    async def dispatch(self, request: Request, call_next) -> Response:
        if request.method == "OPTIONS":
            return await call_next(request)

        path = request.url.path
        if (
            path in PUBLIC_PATHS
            or path.startswith("/api/v1/auth/login")
            or path.startswith("/api/v1/public/")
            or path.startswith("/api/v1/vendors/public/")
            or path.endswith("/activity/ws")
        ):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Missing bearer token"})

        token = auth_header[7:]
        try:
            claims = await self._auth.decode_token(token)
            request.state.user = self._auth.extract_user(claims)
            request.state.token_claims = claims
        except Exception:
            logger.warning("JWT validation failed for %s", path)
            return JSONResponse(status_code=401, content={"detail": "Invalid or expired token"})

        return await call_next(request)
