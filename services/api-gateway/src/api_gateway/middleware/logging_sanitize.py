"""PII-safe structured logging middleware."""

from __future__ import annotations

import logging
import time

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from aiops_shared.logging.sanitize import sanitize_value

logger = structlog.get_logger()


class SanitizedLoggingMiddleware(BaseHTTPMiddleware):
    """Logs requests with PII/secrets redacted before emission."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        user_id = None
        if hasattr(request.state, "user") and request.state.user:
            user_id = request.state.user.get("sub")

        log_data = sanitize_value(
            {
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
                "user_id": user_id,
                "client_ip": request.client.host if request.client else None,
            }
        )
        logger.info("http_request", **log_data)
        return response
