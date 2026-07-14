"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft } from "lucide-react";

import { ActionTooltip, Button } from "@aiops/ui";

import { getTeam, type PlatformTeam } from "@/lib/api";

export function TeamDetailPanel({ teamId }: { teamId: string }) {
  const router = useRouter();
  const [team, setTeam] = useState<PlatformTeam | null>(null);

  useEffect(() => {
    setTeam(getTeam(teamId) ?? null);
  }, [teamId]);

  if (!team) {
    return <p className="text-sm text-muted-foreground">Team not found</p>;
  }

  return (
    <div className="space-y-6">
      <ActionTooltip label="Back to organization settings">
        <Button variant="ghost" size="sm" className="min-h-11" onClick={() => router.back()}>
          <ArrowLeft className="mr-2 h-4 w-4" />
          Organization
        </Button>
      </ActionTooltip>

      <div>
        <h2 className="text-xl font-bold">{team.name}</h2>
        <p className="text-sm text-muted-foreground">{team.memberCount} members</p>
      </div>

      <section className="rounded-lg border border-border p-4">
        <h3 className="font-semibold">Service ownership</h3>
        <p className="mt-1 text-sm text-muted-foreground">
          Maps to knowledge graph services
        </p>
        <ul className="mt-3 space-y-2">
          {team.services.length ? (
            team.services.map((s) => (
              <li key={s} className="rounded-md bg-muted px-3 py-2 text-sm">
                {s}
              </li>
            ))
          ) : (
            <li className="text-sm text-muted-foreground">No services assigned</li>
          )}
        </ul>
      </section>

      <section className="rounded-lg border border-border p-4">
        <h3 className="font-semibold">Agent notification preferences</h3>
        <p className="mt-2 text-sm text-muted-foreground">
          Slack: #{team.id}-alerts · Email digest: enabled
        </p>
      </section>
    </div>
  );
}
