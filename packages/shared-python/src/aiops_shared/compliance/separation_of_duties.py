"""Separation of duties — prevent same actor from requester and approver roles."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class SoDViolation:
    rule: str
    message: str
    actor_id: str
    conflicting_role: str


class SeparationOfDutiesChecker:
    """Enforces SoD for approvals, deployments, and privileged actions."""

    INCOMPATIBLE_ROLE_PAIRS: tuple[tuple[str, str], ...] = (
        ("requester", "approver"),
        ("developer", "deployer"),
        ("auditor", "operator"),
        ("creator", "reviewer"),
    )

    def check_approval(
        self,
        *,
        requester_id: str,
        approver_id: str,
        requester_roles: list[str] | None = None,
        approver_roles: list[str] | None = None,
    ) -> SoDViolation | None:
        if requester_id == approver_id:
            return SoDViolation(
                rule="approval_self_approval",
                message="Approver cannot be the same user as the requester",
                actor_id=approver_id,
                conflicting_role="approver",
            )

        requester_roles = requester_roles or []
        approver_roles = approver_roles or []

        for role_a, role_b in self.INCOMPATIBLE_ROLE_PAIRS:
            if role_a in requester_roles and role_b in approver_roles:
                return SoDViolation(
                    rule=f"sod_{role_a}_{role_b}",
                    message=f"User with role '{role_b}' cannot approve actions from '{role_a}'",
                    actor_id=approver_id,
                    conflicting_role=role_b,
                )
        return None

    def check_deployment(
        self,
        *,
        triggered_by: str,
        approved_by: str | None,
        environment: str,
    ) -> SoDViolation | None:
        if environment == "production" and triggered_by == approved_by and approved_by:
            return SoDViolation(
                rule="prod_deploy_self_approval",
                message="Production deployments require a different approver than the trigger",
                actor_id=triggered_by,
                conflicting_role="deployer",
            )
        return None

    def evaluate_action(self, action: str, context: dict[str, Any]) -> SoDViolation | None:
        if action in ("approval.grant", "approval.approve"):
            return self.check_approval(
                requester_id=context.get("requester_id", ""),
                approver_id=context.get("approver_id", ""),
                requester_roles=context.get("requester_roles"),
                approver_roles=context.get("approver_roles"),
            )
        if action in ("deployment.triggered", "deployment.approved"):
            return self.check_deployment(
                triggered_by=context.get("triggered_by", ""),
                approved_by=context.get("approved_by"),
                environment=context.get("environment", "staging"),
            )
        return None
