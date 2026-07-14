"""Demo tenant-per-session middleware and SQLAlchemy filter."""

from __future__ import annotations

import logging
from contextvars import ContextVar
from datetime import UTC, datetime

from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from api_gateway.config import settings

logger = logging.getLogger(__name__)

_current_tenant_id: ContextVar[str | None] = ContextVar("demo_tenant_id", default=None)

TENANT_MODELS: list[type] = []

# Well-known demo users seeded by Keycloak realm-aiops-demo.json get the same
# tenant_id as seed_demo.py so the pre-populated data is visible immediately.
DEMO_SEED_TENANT = "demo-seed"
DEMO_SEED_USERNAMES = frozenset({"superadmin", "admin", "operator", "viewer"})


def get_current_tenant_id() -> str | None:
    return _current_tenant_id.get()


def set_current_tenant_id(tenant_id: str | None) -> None:
    _current_tenant_id.set(tenant_id)


def derive_tenant_id(user_sub: str, login_epoch: int | None = None) -> str:
    epoch = login_epoch or int(datetime.now(UTC).timestamp())
    return f"demo-{user_sub[:8]}-{epoch}"


class DemoTenantMiddleware(BaseHTTPMiddleware):
    """Assigns a per-session tenant_id when demo_mode is enabled."""

    async def dispatch(self, request: Request, call_next) -> Response:
        if not settings.demo_mode:
            return await call_next(request)

        user = getattr(request.state, "user", None)
        if user:
            # Known demo users share the seed tenant so pre-populated data is visible.
            username = user.get("preferred_username") or user.get("sub", "anonymous")
            if username in DEMO_SEED_USERNAMES:
                tenant = DEMO_SEED_TENANT
            else:
                tenant = request.headers.get("X-Demo-Tenant") or derive_tenant_id(
                    user.get("sub", "anonymous")
                )
            set_current_tenant_id(tenant)
            request.state.demo_tenant_id = tenant
        else:
            set_current_tenant_id(None)

        try:
            return await call_next(request)
        finally:
            set_current_tenant_id(None)


def register_tenant_filter() -> None:
    """Register SQLAlchemy do_orm_execute listener for tenant scoping in demo mode."""
    if not settings.demo_mode:
        return

    from api_gateway.models.activity import ActivityEvent
    from api_gateway.models.agent import Agent, AgentTask
    from api_gateway.models.audit import AuditLogEntry
    from api_gateway.models.connector import Connector
    from api_gateway.models.llm_observer import LLMInteraction

    global TENANT_MODELS
    TENANT_MODELS = [Agent, AgentTask, Connector, ActivityEvent, AuditLogEntry, LLMInteraction]

    @event.listens_for(Session, "do_orm_execute")
    def _add_tenant_filter(execute_state) -> None:
        tenant_id = get_current_tenant_id()
        if tenant_id is None or not execute_state.is_select:
            return
        for model in TENANT_MODELS:
            if hasattr(model, "tenant_id"):
                execute_state.statement = execute_state.statement.options(
                    with_loader_criteria(
                        model,
                        lambda cls, tid=tenant_id: cls.tenant_id == tid,  # type: ignore[attr-defined]
                        include_aliases=True,
                    )
                )

    logger.info("Demo tenant SQLAlchemy filter registered")
