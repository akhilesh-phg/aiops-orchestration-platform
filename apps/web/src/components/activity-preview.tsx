"use client";

import { useEffect, useState } from "react";

import type { ActivityEvent } from "@aiops/shared-types";

import { fetchActivity } from "@/lib/api";

export function ActivityPreview({ limit = 10 }: { limit?: number }) {
  const [events, setEvents] = useState<ActivityEvent[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchActivity(limit)
      .then(setEvents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, [limit]);

  if (error) return <p className="text-sm text-muted-foreground">{error}</p>;

  return <ActivityList events={events} />;
}

export function ActivityList({ events }: { events?: ActivityEvent[] }) {
  const [items, setItems] = useState<ActivityEvent[]>(events ?? []);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (events) {
      setItems(events);
      return;
    }
    fetchActivity(50)
      .then(setItems)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, [events]);

  if (error) return <p className="text-sm text-muted-foreground">{error}</p>;

  return (
    <ul className="divide-y divide-border rounded-xl border border-border bg-card">
      {items.length === 0 && (
        <li className="px-4 py-8 text-center text-sm text-muted-foreground">No activity yet</li>
      )}
      {items.map((e) => (
        <li key={e.id} className="flex gap-4 px-4 py-3">
          <SeverityDot severity={e.severity} />
          <div className="min-w-0 flex-1">
            <p className="font-medium">{e.title}</p>
            <p className="text-xs text-muted-foreground">
              {e.eventType} · {e.actorType}:{e.actorId} ·{" "}
              {new Date(e.timestamp).toLocaleString()}
            </p>
          </div>
        </li>
      ))}
    </ul>
  );
}

function SeverityDot({ severity }: { severity: string }) {
  const colors: Record<string, string> = {
    info: "bg-primary",
    warning: "bg-amber-400",
    error: "bg-red-400",
    critical: "bg-red-600",
  };
  return (
    <span
      className={`mt-1.5 h-2 w-2 shrink-0 rounded-full ${colors[severity] ?? colors.info}`}
    />
  );
}
