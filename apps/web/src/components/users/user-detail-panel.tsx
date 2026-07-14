"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft, LogOut, Shield, UserX } from "lucide-react";

import {
  ActionTooltip,
  Badge,
  Button,
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@aiops/ui";
import type { UserRole } from "@aiops/shared-types";

import { PermissionButton } from "@/components/rbac/permission-button";
import { getUser, updateUser, type PlatformUser } from "@/lib/api";
import {
  canChangeUserRoles,
  canDeactivateUsers,
  canForceLogout,
  roleLabel,
} from "@/lib/rbac";
import { useSession } from "@/lib/session";

const ROLES: UserRole[] = ["super_admin", "admin", "operator", "viewer"];

export function UserDetailPanel({ userId }: { userId: string }) {
  const router = useRouter();
  const { user: sessionUser } = useSession();
  const role = sessionUser?.role ?? "viewer";

  const [target, setTarget] = useState<PlatformUser | null>(null);
  const [confirmDeactivate, setConfirmDeactivate] = useState(false);
  const [pendingRole, setPendingRole] = useState<UserRole | null>(null);

  useEffect(() => {
    const u = getUser(userId);
    setTarget(u ?? null);
    if (u) setPendingRole(u.role);
  }, [userId]);

  if (!target) {
    return <p className="text-sm text-muted-foreground">User not found</p>;
  }

  const isSelf = target.id === sessionUser?.sub;
  const superAdminCount = 1;
  const isLastSuperAdmin =
    target.role === "super_admin" && superAdminCount <= 1 && isSelf;

  const saveRole = () => {
    if (!pendingRole || !canChangeUserRoles(role)) return;
    if (isLastSuperAdmin && pendingRole !== "super_admin") return;
    updateUser(userId, { role: pendingRole });
    setTarget({ ...target, role: pendingRole });
    setPendingRole(null);
  };

  const deactivate = () => {
    if (!canDeactivateUsers(role)) return;
    updateUser(userId, { status: "inactive" });
    setTarget({ ...target, status: "inactive" });
    setConfirmDeactivate(false);
  };

  const forceLogout = () => {
    if (!canForceLogout(role)) return;
    window.dispatchEvent(
      new CustomEvent("aiops:toast", {
        detail: { message: `All sessions invalidated for ${target.email}` },
      }),
    );
  };

  return (
    <div className="space-y-6">
      <ActionTooltip label="Back to users list">
        <Button variant="ghost" size="sm" className="min-h-11" onClick={() => router.back()}>
          <ArrowLeft className="mr-2 h-4 w-4" />
          Users
        </Button>
      </ActionTooltip>

      <div className="flex flex-wrap items-start gap-4">
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/20 text-xl font-bold text-primary">
          {target.name.charAt(0)}
        </div>
        <div>
          <h2 className="text-xl font-bold">{target.name}</h2>
          <p className="text-muted-foreground">{target.email}</p>
          <Badge className="mt-2 capitalize">{target.status}</Badge>
        </div>
      </div>

      <section className="rounded-lg border border-border p-4 space-y-4">
        <h3 className="font-semibold">Role assignment</h3>
        <select
          className="w-full max-w-xs min-h-11 rounded-md border border-border bg-background px-3 text-sm"
          value={pendingRole ?? target.role}
          disabled={!canChangeUserRoles(role) || isLastSuperAdmin}
          onChange={(e) => setPendingRole(e.target.value as UserRole)}
        >
          {ROLES.map((r) => (
            <option key={r} value={r}>
              {roleLabel(r)}
            </option>
          ))}
        </select>
        {isLastSuperAdmin && (
          <p className="text-xs text-amber-400">
            Cannot demote the last Super Admin — prevents lockout
          </p>
        )}
        <PermissionButton
          minRole="super_admin"
          label="Confirm role change (audit-logged)"
          size="sm"
          onClick={saveRole}
          disabled={!pendingRole || pendingRole === target.role}
          disabledReason="Super Admin role required to change user roles"
        >
          Save role
        </PermissionButton>
      </section>

      <section className="rounded-lg border border-border p-4 space-y-3">
        <h3 className="font-semibold">Security</h3>
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">MFA status</span>
          <span>{target.mfaEnabled ? "Enabled" : "Not configured"}</span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Teams</span>
          <span>{target.teams.length ? target.teams.join(", ") : "None"}</span>
        </div>
      </section>

      <section className="rounded-lg border border-border p-4">
        <h3 className="font-semibold">Effective permissions</h3>
        <p className="mt-2 text-sm text-muted-foreground">
          Computed from <strong className="capitalize">{roleLabel(target.role)}</strong> role
          {target.teams.length > 0 && ` and teams: ${target.teams.join(", ")}`}
        </p>
        <ul className="mt-3 list-inside list-disc text-sm text-muted-foreground">
          {target.role === "super_admin" && <li>Full platform access including user management</li>}
          {target.role === "admin" && <li>Configure agents, connectors, compliance (read-only users)</li>}
          {target.role === "operator" && <li>Approve actions, start/stop agents</li>}
          {target.role === "viewer" && <li>Read-only dashboard and activity feed</li>}
        </ul>
      </section>

      <div className="flex flex-wrap gap-2 border-t border-border pt-4">
        <PermissionButton
          minRole="admin"
          label="Invalidate all active sessions for this user"
          variant="outline"
          size="sm"
          className="min-h-11"
          onClick={forceLogout}
          disabledReason="Admin role required"
        >
          <LogOut className="mr-2 h-4 w-4" />
          Force Logout
        </PermissionButton>
        <PermissionButton
          minRole="super_admin"
          label="Permanently deactivate this user — they will lose all access"
          variant="outline"
          size="sm"
          className="min-h-11 text-destructive"
          onClick={() => setConfirmDeactivate(true)}
          disabled={target.status === "inactive"}
          disabledReason="Super Admin role required to deactivate users"
        >
          <UserX className="mr-2 h-4 w-4" />
          Deactivate
        </PermissionButton>
        <ActionTooltip label="Reset password via Keycloak email">
          <Button variant="outline" size="sm" className="min-h-11" disabled={!canDeactivateUsers(role)}>
            <Shield className="mr-2 h-4 w-4" />
            Reset Password
          </Button>
        </ActionTooltip>
      </div>

      <Dialog open={confirmDeactivate} onOpenChange={setConfirmDeactivate}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Deactivate user?</DialogTitle>
            <DialogDescription>
              {target.name} will lose all platform access. This action is audit-logged.
            </DialogDescription>
          </DialogHeader>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setConfirmDeactivate(false)}>
              Cancel
            </Button>
            <Button variant="default" className="bg-destructive" onClick={deactivate}>
              Deactivate
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
