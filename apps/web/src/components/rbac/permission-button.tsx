"use client";

import type { UserRole } from "@aiops/shared-types";

import { ActionTooltip, Button, type ButtonProps } from "@aiops/ui";

import { hasRole, requiredRoleMessage } from "@/lib/rbac";
import { useSession } from "@/lib/session";

interface PermissionButtonProps extends ButtonProps {
  minRole: UserRole;
  label: string;
  hideWhenDenied?: boolean;
  disabledReason?: string;
}

export function PermissionButton({
  minRole,
  label,
  hideWhenDenied = false,
  disabledReason,
  disabled,
  children,
  ...props
}: PermissionButtonProps) {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const allowed = hasRole(role, minRole);

  if (!allowed && hideWhenDenied) return null;

  const reason = disabledReason ?? requiredRoleMessage(minRole);
  const isDisabled = disabled || !allowed;

  return (
    <ActionTooltip
      label={label}
      disabled={isDisabled}
      disabledReason={!allowed ? reason : undefined}
    >
      <Button {...props} disabled={isDisabled} aria-disabled={isDisabled}>
        {children}
      </Button>
    </ActionTooltip>
  );
}
