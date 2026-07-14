"""Granular permission definitions for RBAC + resource-scoped access."""

from __future__ import annotations

from enum import StrEnum


class Permission(StrEnum):
    # Agents
    AGENT_VIEW = "agent:view"
    AGENT_CREATE = "agent:create"
    AGENT_UPDATE = "agent:update"
    AGENT_EXECUTE = "agent:execute"
    AGENT_APPROVE = "agent:approve"
    AGENT_PROMOTE = "agent:promote"

    # Connectors
    CONNECTOR_VIEW = "connector:view"
    CONNECTOR_CREATE = "connector:create"
    CONNECTOR_UPDATE = "connector:update"
    CONNECTOR_DELETE = "connector:delete"
    CONNECTOR_EXECUTE = "connector:execute"

    # Reports & compliance
    REPORT_VIEW = "report:view"
    REPORT_EXPORT = "report:export"
    AUDIT_VIEW = "audit:view"

    # Data classification
    CLASSIFICATION_VIEW = "classification:view"
    CLASSIFICATION_MANAGE = "classification:manage"
    PII_MASK = "pii:mask"

    # Knowledge graph
    KG_VIEW = "knowledge_graph:view"
    KG_WRITE = "knowledge_graph:write"

    # Settings
    SETTINGS_VIEW = "settings:view"
    SETTINGS_MANAGE = "settings:manage"


ROLE_PERMISSIONS: dict[str, set[Permission]] = {
    "viewer": {
        Permission.AGENT_VIEW,
        Permission.CONNECTOR_VIEW,
        Permission.REPORT_VIEW,
        Permission.AUDIT_VIEW,
        Permission.CLASSIFICATION_VIEW,
        Permission.KG_VIEW,
        Permission.SETTINGS_VIEW,
    },
    "operator": {
        Permission.AGENT_VIEW,
        Permission.AGENT_EXECUTE,
        Permission.AGENT_APPROVE,
        Permission.CONNECTOR_VIEW,
        Permission.CONNECTOR_EXECUTE,
        Permission.REPORT_VIEW,
        Permission.AUDIT_VIEW,
        Permission.CLASSIFICATION_VIEW,
        Permission.KG_VIEW,
    },
    "admin": {
        Permission.AGENT_VIEW,
        Permission.AGENT_CREATE,
        Permission.AGENT_UPDATE,
        Permission.AGENT_EXECUTE,
        Permission.AGENT_APPROVE,
        Permission.AGENT_PROMOTE,
        Permission.CONNECTOR_VIEW,
        Permission.CONNECTOR_CREATE,
        Permission.CONNECTOR_UPDATE,
        Permission.CONNECTOR_EXECUTE,
        Permission.REPORT_VIEW,
        Permission.REPORT_EXPORT,
        Permission.AUDIT_VIEW,
        Permission.CLASSIFICATION_VIEW,
        Permission.CLASSIFICATION_MANAGE,
        Permission.KG_VIEW,
        Permission.KG_WRITE,
        Permission.SETTINGS_VIEW,
        Permission.SETTINGS_MANAGE,
        Permission.PII_MASK,
    },
    "super_admin": set(Permission),
}


def permissions_for_roles(roles: list[str]) -> set[Permission]:
    result: set[Permission] = set()
    for role in roles:
        result |= ROLE_PERMISSIONS.get(role, set())
    return result


def has_permission(roles: list[str], permission: Permission) -> bool:
    return permission in permissions_for_roles(roles)
