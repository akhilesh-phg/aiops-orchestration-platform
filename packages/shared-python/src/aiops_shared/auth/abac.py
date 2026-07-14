"""ABAC attribute models for policy evaluation."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class DataClassification(StrEnum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"


CLASSIFICATION_LEVEL: dict[DataClassification, int] = {
    DataClassification.PUBLIC: 0,
    DataClassification.INTERNAL: 1,
    DataClassification.CONFIDENTIAL: 2,
    DataClassification.RESTRICTED: 3,
}


class UserAttributes(BaseModel):
    id: str
    roles: list[str] = Field(default_factory=list)
    department: str | None = None
    clearance: DataClassification = DataClassification.INTERNAL
    allowed_environments: list[str] = Field(default_factory=list)
    allowed_actions: list[str] = Field(default_factory=list)


class ResourceAttributes(BaseModel):
    type: str
    id: str
    classification: DataClassification = DataClassification.INTERNAL
    department: str | None = None
    environment: str = "staging"
    metadata: dict[str, Any] = Field(default_factory=dict)


def clearance_allows(user: UserAttributes, resource: ResourceAttributes) -> bool:
    user_level = CLASSIFICATION_LEVEL.get(user.clearance, 1)
    resource_level = CLASSIFICATION_LEVEL.get(resource.classification, 1)
    return user_level >= resource_level


def environment_allows(user: UserAttributes, resource: ResourceAttributes) -> bool:
    if not user.allowed_environments:
        return True
    return resource.environment in user.allowed_environments
