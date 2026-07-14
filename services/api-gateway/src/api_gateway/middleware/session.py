"""Session timeout middleware — tracks idle time via Redis."""

from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from api_gateway.middleware.auth import PUBLIC_PATHS
from api_gateway.services.session import SessionService

logger = logging.getLogger(__name__)


class SessionMiddleware(BaseHTTPMiddleware):
    """Validates X-Session-ID header and enforces idle timeout."""

    def __init__(self, app, session_service: SessionService | None = None) -> None:
        super().__init__(app)
        self._sessions = session_service or SessionService()

    async def dispatch(self, request: Request, call_next) -> Response:
        session_id = request.headers.get("X-Session-ID")
        if not session_id or request.url.path in PUBLIC_PATHS:
            return await call_next(request)

        user = getattr(request.state, "user", None)
        if not user:
            return await call_next(request)

        session = await self._sessions.get_session(session_id)
        if not session:
            return JSONResponse(
                status_code=401,
                content={"detail": "Session expired due to inactivity"},
            )

        if session.get("mfa_pending") and not request.url.path.startswith("/api/v1/auth/mfa"):
            return JSONResponse(
                status_code=403,
                content={"detail": "MFA verification required"},
            )

        valid = await self._sessions.touch_session(session_id)
        if not valid:
            return JSONResponse(
                status_code=401,
                content={"detail": "Session expired due to inactivity"},
            )

        return await call_next(request)
