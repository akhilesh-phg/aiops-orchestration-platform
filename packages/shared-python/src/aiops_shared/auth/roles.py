"""RBAC role definitions and permission helpers."""

from enum import StrEnum


class UserRole(StrEnum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"


ROLE_HIERARCHY: dict[UserRole, int] = {
    UserRole.VIEWER: 0,
    UserRole.OPERATOR: 1,
    UserRole.ADMIN: 2,
    UserRole.SUPER_ADMIN: 3,
}


def role_at_least(user_roles: list[str], required: UserRole) -> bool:
    """Return True if the user has the required role or higher."""
    user_levels = [ROLE_HIERARCHY[UserRole(r)] for r in user_roles if r in ROLE_HIERARCHY]
    if not user_levels:
        return False
    return max(user_levels) >= ROLE_HIERARCHY[required]


# Route permission map: minimum role required
ENDPOINT_PERMISSIONS: dict[str, UserRole] = {
    "GET:/api/v1/activity": UserRole.VIEWER,
    "GET:/api/v1/activity/{event_id}": UserRole.VIEWER,
    "GET:/api/v1/agents": UserRole.VIEWER,
    "GET:/api/v1/agents/{agent_id}": UserRole.VIEWER,
    "POST:/api/v1/agents": UserRole.ADMIN,
    "POST:/api/v1/agents/{agent_id}/tasks": UserRole.OPERATOR,
    "POST:/api/v1/agents/{agent_id}/tasks/{task_id}/approve": UserRole.OPERATOR,
    "POST:/api/v1/agents/{agent_id}/start": UserRole.OPERATOR,
    "POST:/api/v1/agents/{agent_id}/stop": UserRole.OPERATOR,
    "PATCH:/api/v1/agents/{agent_id}": UserRole.ADMIN,
    "GET:/api/v1/connectors": UserRole.VIEWER,
    "GET:/api/v1/connectors/{connector_id}": UserRole.VIEWER,
    "POST:/api/v1/connectors": UserRole.ADMIN,
    "PATCH:/api/v1/connectors/{connector_id}": UserRole.ADMIN,
    "DELETE:/api/v1/connectors/{connector_id}": UserRole.ADMIN,
    "POST:/api/v1/connectors/{connector_id}/test": UserRole.OPERATOR,
    "POST:/api/v1/connectors/{connector_id}/execute": UserRole.OPERATOR,
    "GET:/api/v1/audit/events": UserRole.VIEWER,
    "GET:/api/v1/llm/interactions": UserRole.VIEWER,
    "GET:/api/v1/llm/summary": UserRole.VIEWER,
    "POST:/api/v1/llm/prompts/access": UserRole.ADMIN,
    "GET:/api/v1/knowledge-graph": UserRole.VIEWER,
    "POST:/api/v1/knowledge-graph/dependencies": UserRole.OPERATOR,
    "POST:/api/v1/knowledge-graph/seed": UserRole.ADMIN,
    "GET:/api/v1/knowledge-graph/impact/{service_name}": UserRole.VIEWER,
    "GET:/api/v1/reports/agent-activity": UserRole.VIEWER,
    "GET:/api/v1/reports/confidence": UserRole.VIEWER,
    "GET:/api/v1/reports/compliance": UserRole.ADMIN,
    "POST:/api/v1/classification/classify": UserRole.OPERATOR,
    "POST:/api/v1/classification/mask-pii": UserRole.OPERATOR,
    "GET:/api/v1/permissions/me": UserRole.VIEWER,
    "GET:/api/v1/permissions/check/{permission}": UserRole.VIEWER,
    "POST:/api/v1/permissions/abac/check": UserRole.OPERATOR,
    "GET:/api/v1/agents/{agent_id}/promotion": UserRole.ADMIN,
    "POST:/api/v1/agents/{agent_id}/promote": UserRole.ADMIN,
}
