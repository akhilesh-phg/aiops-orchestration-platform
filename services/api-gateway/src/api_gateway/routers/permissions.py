"""Granular permissions and ABAC check API."""

from fastapi import APIRouter, Request

from aiops_shared.auth.abac import DataClassification, ResourceAttributes, UserAttributes, clearance_allows, environment_allows
from aiops_shared.auth.permissions import Permission, has_permission
from api_gateway.schemas.permissions import (
    ABACCheckRequest,
    ABACCheckResponse,
    UserPermissionsResponse,
    permissions_list_for_roles,
)

router = APIRouter(prefix="/api/v1/permissions", tags=["permissions"])


@router.get("/me", response_model=UserPermissionsResponse)
async def get_my_permissions(request: Request) -> UserPermissionsResponse:
    user = getattr(request.state, "user", {})
    roles = user.get("roles", [])
    return UserPermissionsResponse(
        user_id=user.get("sub", "anonymous"),
        roles=roles,
        permissions=permissions_list_for_roles(roles),
    )


@router.get("/check/{permission}")
async def check_permission(permission: str, request: Request) -> dict:
    user = getattr(request.state, "user", {})
    roles = user.get("roles", [])
    try:
        perm = Permission(permission)
    except ValueError:
        return {"permission": permission, "granted": False, "reason": "unknown_permission"}
    granted = has_permission(roles, perm)
    return {"permission": permission, "granted": granted}


@router.post("/abac/check", response_model=ABACCheckResponse)
async def abac_check(body: ABACCheckRequest) -> ABACCheckResponse:
    user = UserAttributes(
        id=body.user_id,
        roles=body.roles,
        department=body.department,
        clearance=DataClassification(body.clearance),
        allowed_environments=body.allowed_environments,
    )
    resource = ResourceAttributes(
        type=body.resource_type,
        id=body.resource_id,
        classification=DataClassification(body.classification),
        environment=body.environment,
    )

    if not clearance_allows(user, resource):
        return ABACCheckResponse(allowed=False, reason="insufficient_clearance")
    if not environment_allows(user, resource):
        return ABACCheckResponse(allowed=False, reason="environment_not_allowed")
    return ABACCheckResponse(allowed=True, reason="abac_allowed")
