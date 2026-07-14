"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Building2, Plus } from "lucide-react";

import { ActionTooltip, Badge, Button, Input } from "@aiops/ui";

import { ResponsiveTable } from "@/components/layout/responsive-table";
import { PermissionButton } from "@/components/rbac/permission-button";
import { fetchOrg, saveOrg, type OrgProfile, type PlatformTeam } from "@/lib/api";
import { canEditOrganization, canManageTeams } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function OrganizationPanel() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const canEdit = canEditOrganization(role);
  const canTeams = canManageTeams(role);

  const [org, setOrg] = useState<OrgProfile | null>(null);
  const [name, setName] = useState("");
  const [newTeamName, setNewTeamName] = useState("");

  const load = useCallback(() => {
    const data = fetchOrg();
    setOrg(data);
    setName(data.name);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const saveProfile = () => {
    if (!org || !canEdit) return;
    const updated = { ...org, name };
    saveOrg(updated);
    setOrg(updated);
  };

  const createTeam = () => {
    if (!org || !newTeamName.trim() || !canTeams) return;
    const team: PlatformTeam = {
      id: `team-${Date.now()}`,
      name: newTeamName.trim(),
      memberCount: 0,
      services: [],
    };
    const updated = { ...org, teams: [...org.teams, team] };
    saveOrg(updated);
    setOrg(updated);
    setNewTeamName("");
  };

  if (!org) return null;

  return (
    <div className="space-y-6">
      <section className="rounded-lg border border-border p-4 md:p-6">
        <div className="flex items-center gap-3">
          <Building2 className="h-8 w-8 text-primary" />
          <div>
            <h3 className="text-lg font-semibold">Organization profile</h3>
            <Badge variant="secondary">{org.planTier}</Badge>
          </div>
        </div>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium" htmlFor="org-name">
              Organization name
            </label>
            <Input
              id="org-name"
              className="mt-1 min-h-11"
              value={name}
              disabled={!canEdit}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
          <div>
            <label className="text-sm font-medium">Timezone</label>
            <p className="mt-2 text-sm text-muted-foreground">{org.timezone}</p>
          </div>
        </div>
        <PermissionButton
          minRole="super_admin"
          label="Save organization profile"
          className="mt-4 min-h-11"
          size="sm"
          onClick={saveProfile}
          disabledReason="Super Admin role required to edit organization info"
        >
          Save profile
        </PermissionButton>
      </section>

      <section className="rounded-lg border border-border p-4">
        <h3 className="font-semibold">Organizational units</h3>
        <p className="mt-1 text-sm text-muted-foreground">Enterprise hierarchy (maps to reporting)</p>
        <ul className="mt-3 space-y-2">
          {org.orgUnits.map((ou) => (
            <li
              key={ou.id}
              className="flex items-center gap-2 rounded-md bg-muted px-3 py-2 text-sm"
              style={{ paddingLeft: ou.parentId ? "2rem" : undefined }}
            >
              {ou.name}
              {ou.parentId && (
                <span className="text-xs text-muted-foreground">(child unit)</span>
              )}
            </li>
          ))}
        </ul>
      </section>

      <section className="rounded-lg border border-border p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="font-semibold">Teams</h3>
          <div className="flex flex-wrap gap-2">
            <Input
              placeholder="New team name"
              className="min-h-11 w-40"
              value={newTeamName}
              onChange={(e) => setNewTeamName(e.target.value)}
              disabled={!canTeams}
            />
            <PermissionButton
              minRole="admin"
              label="Create a new team"
              size="sm"
              className="min-h-11"
              onClick={createTeam}
              disabled={!newTeamName.trim()}
            >
              <Plus className="h-4 w-4" />
              Create Team
            </PermissionButton>
          </div>
        </div>
        <ResponsiveTable
          columns={[
            {
              key: "name",
              header: "Team",
              primary: true,
              render: (t) => (
                <Link href={`/settings/organization/teams/${t.id}`} className="font-medium text-primary hover:underline">
                  {t.name}
                </Link>
              ),
            },
            { key: "members", header: "Members", render: (t) => t.memberCount },
            {
              key: "services",
              header: "Owned services",
              render: (t) => t.services.join(", ") || "—",
            },
          ]}
          rows={org.teams}
          rowKey={(t) => t.id}
          emptyMessage="No teams yet"
        />
      </section>
    </div>
  );
}
