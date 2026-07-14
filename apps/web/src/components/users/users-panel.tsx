"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { Download, UserPlus } from "lucide-react";

import {
  ActionTooltip,
  Badge,
  Button,
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  Input,
} from "@aiops/ui";
import type { UserRole } from "@aiops/shared-types";

import { ResponsiveTable } from "@/components/layout/responsive-table";
import { PermissionButton } from "@/components/rbac/permission-button";
import { fetchUsers, inviteUser, type PlatformUser } from "@/lib/api";
import { canInviteUsers, roleLabel } from "@/lib/rbac";
import { useSession } from "@/lib/session";

const ROLES: UserRole[] = ["super_admin", "admin", "operator", "viewer"];

export function UsersPanel() {
  const router = useRouter();
  const { user } = useSession();
  const role = user?.role ?? "viewer";

  const [users, setUsers] = useState<PlatformUser[]>([]);
  const [inviteOpen, setInviteOpen] = useState(false);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState<UserRole>("operator");

  const load = useCallback(() => {
    setUsers(fetchUsers());
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleInvite = () => {
    if (!inviteEmail || !canInviteUsers(role)) return;
    inviteUser(inviteEmail, inviteRole, []);
    setInviteEmail("");
    setInviteOpen(false);
    load();
  };

  const exportCsv = () => {
    const header = "name,email,role,status,last_login,mfa\n";
    const rows = users
      .map(
        (u) =>
          `${u.name},${u.email},${u.role},${u.status},${u.lastLogin ?? ""},${u.mfaEnabled}`,
      )
      .join("\n");
    const blob = new Blob([header + rows], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "users.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm text-muted-foreground">
          Manage platform users, roles, and team assignments
        </p>
        <div className="flex flex-wrap gap-2">
          <ActionTooltip label="Export user list as CSV">
            <Button variant="outline" size="sm" className="min-h-11" onClick={exportCsv}>
              <Download className="h-4 w-4" />
              Export
            </Button>
          </ActionTooltip>
          <PermissionButton
            minRole="super_admin"
            label="Invite a new user via Keycloak email"
            size="sm"
            className="min-h-11"
            onClick={() => setInviteOpen(true)}
            disabledReason="Super Admin role required to invite users"
          >
            <UserPlus className="h-4 w-4" />
            Invite User
          </PermissionButton>
        </div>
      </div>

      <ResponsiveTable
        columns={[
          {
            key: "name",
            header: "Name",
            primary: true,
            render: (u) => (
              <span className="font-medium">
                {u.name}
                {u.id === user?.sub && (
                  <span className="ml-1 text-xs text-muted-foreground">(you)</span>
                )}
              </span>
            ),
          },
          { key: "email", header: "Email", render: (u) => u.email },
          {
            key: "role",
            header: "Role",
            render: (u) => (
              <Badge variant="secondary" className="capitalize">
                {roleLabel(u.role)}
              </Badge>
            ),
          },
          {
            key: "mfa",
            header: "MFA",
            render: (u) => (u.mfaEnabled ? "Enabled" : "Off"),
          },
          {
            key: "lastLogin",
            header: "Last login",
            render: (u) =>
              u.lastLogin ? new Date(u.lastLogin).toLocaleString() : "—",
          },
          {
            key: "status",
            header: "Status",
            render: (u) => (
              <Badge variant={u.status === "active" ? "default" : "secondary"}>
                {u.status}
              </Badge>
            ),
          },
        ]}
        rows={users}
        rowKey={(u) => u.id}
        onRowClick={(u) => router.push(`/settings/users/${u.id}`)}
      />

      <Dialog open={inviteOpen} onOpenChange={setInviteOpen}>
        <DialogContent className="max-h-[90dvh] overflow-y-auto sm:max-w-md">
          <DialogHeader>
            <DialogTitle>Invite user</DialogTitle>
            <DialogDescription>
              Send a Keycloak invite email with role assignment
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium" htmlFor="invite-email">
                Email
              </label>
              <Input
                id="invite-email"
                type="email"
                className="mt-1 min-h-11"
                value={inviteEmail}
                onChange={(e) => setInviteEmail(e.target.value)}
              />
            </div>
            <div>
              <label className="text-sm font-medium" htmlFor="invite-role">
                Role
              </label>
              <select
                id="invite-role"
                className="mt-1 w-full min-h-11 rounded-md border border-border bg-background px-3 text-sm"
                value={inviteRole}
                onChange={(e) => setInviteRole(e.target.value as UserRole)}
              >
                {ROLES.map((r) => (
                  <option key={r} value={r}>
                    {roleLabel(r)}
                  </option>
                ))}
              </select>
            </div>
            <PermissionButton
              minRole="super_admin"
              label="Send invite email"
              className="w-full min-h-11"
              onClick={handleInvite}
              disabled={!inviteEmail}
            >
              Send Invite
            </PermissionButton>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
