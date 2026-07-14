from pydantic import BaseModel

from aiops_shared.auth.permissions import Permission


class PermissionResponse(BaseModel):
    permission: str
    granted: bool


class UserPermissionsResponse(BaseModel):
    user_id: str
    roles: list[str]
    permissions: list[str]


class ABACCheckRequest(BaseModel):
    user_id: str
    roles: list[str]
    department: str | None = None
    clearance: str = "INTERNAL"
    allowed_environments: list[str] = []
    resource_type: str
    resource_id: str
    classification: str = "INTERNAL"
    environment: str = "staging"
    action: str = "read"


class ABACCheckResponse(BaseModel):
    allowed: bool
    reason: str


def permissions_list_for_roles(roles: list[str]) -> list[str]:
    from aiops_shared.auth.permissions import permissions_for_roles

    return sorted(p.value for p in permissions_for_roles(roles))
