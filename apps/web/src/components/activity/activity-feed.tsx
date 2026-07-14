"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { Badge, Button, Input } from "@aiops/ui";
import type { ActivityEvent } from "@aiops/shared-types";

import { fetchActivity, fetchActivityEvent } from "@/lib/api";
import { connectActivityWebSocket } from "@/lib/websocket";

const SEVERITIES = ["info", "warning", "error", "critical"] as const;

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

export function ActivityFeed() {
  const [events, setEvents] = useState<ActivityEvent[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [live, setLive] = useState(true);
  const [connected, setConnected] = useState(false);
  const [search, setSearch] = useState("");
  const [severityFilter, setSeverityFilter] = useState<string>("all");
  const [selected, setSelected] = useState<ActivityEvent | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const pausedBuffer = useRef<ActivityEvent[]>([]);

  const loadInitial = useCallback(() => {
    fetchActivity(100)
      .then(setEvents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  useEffect(() => {
    loadInitial();
  }, [loadInitial]);

  useEffect(() => {
    if (!live) return;
    const disconnect = connectActivityWebSocket(
      (event) => {
        if (live) {
          setEvents((prev) => [event, ...prev].slice(0, 200));
        } else {
          pausedBuffer.current = [event, ...pausedBuffer.current].slice(0, 200);
        }
      },
      setConnected,
    );
    return disconnect;
  }, [live]);

  const toggleLive = () => {
    if (live) {
      setLive(false);
    } else {
      setLive(true);
      if (pausedBuffer.current.length > 0) {
        setEvents((prev) => [...pausedBuffer.current, ...prev].slice(0, 200));
        pausedBuffer.current = [];
      }
    }
  };

  const filtered = useMemo(() => {
    return events.filter((e) => {
      if (severityFilter !== "all" && e.severity !== severityFilter) return false;
      if (search) {
        const q = search.toLowerCase();
        return (
          e.title.toLowerCase().includes(q) ||
          e.eventType.toLowerCase().includes(q) ||
          e.actorId.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [events, search, severityFilter]);

  const openDetail = async (event: ActivityEvent) => {
    setSelected(event);
    setDetailLoading(true);
    try {
      const full = await fetchActivityEvent(event.id);
      setSelected(full);
    } catch {
      /* use partial event */
    } finally {
      setDetailLoading(false);
    }
  };

  return (
    <div className="flex gap-4">
      <div className="min-w-0 flex-1 space-y-4">
        <div className="flex flex-wrap items-center gap-3">
          <Button size="sm" variant={live ? "default" : "outline"} onClick={toggleLive}>
            {live ? "Pause" : "Resume"} live
          </Button>
          <Badge variant={connected ? "success" : "secondary"}>
            {connected ? "Connected" : "Disconnected"}
          </Badge>
          <Input
            placeholder="Filter events…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="max-w-xs"
          />
          <select
            className="rounded-md border border-border bg-background px-3 py-2 text-sm"
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
          >
            <option value="all">All severities</option>
            {SEVERITIES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>

        {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}

        <ul className="divide-y divide-border rounded-xl border border-border bg-card max-h-[70vh] overflow-y-auto">
          {filtered.length === 0 && (
            <li className="px-4 py-8 text-center text-sm text-muted-foreground">No activity</li>
          )}
          {filtered.map((e) => (
            <li
              key={e.id}
              className="flex cursor-pointer gap-4 px-4 py-3 hover:bg-muted/30"
              onClick={() => openDetail(e)}
            >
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
      </div>

      {selected ? (
        <aside className="hidden w-80 shrink-0 rounded-xl border border-border bg-card p-4 lg:block">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="font-semibold">Event detail</h3>
            <Button variant="ghost" size="sm" onClick={() => setSelected(null)}>
              Close
            </Button>
          </div>
          {detailLoading ? (
            <p className="text-sm text-muted-foreground">Loading…</p>
          ) : (
            <div className="space-y-3 text-sm">
              <p className="font-medium">{selected.title}</p>
              <Badge variant="outline" className="capitalize">
                {selected.severity}
              </Badge>
              {selected.description ? (
                <p className="text-muted-foreground">{selected.description}</p>
              ) : null}
              <dl className="space-y-1 text-xs">
                <div>
                  <dt className="text-muted-foreground">Type</dt>
                  <dd>{selected.eventType}</dd>
                </div>
                <div>
                  <dt className="text-muted-foreground">Actor</dt>
                  <dd>
                    {selected.actorType}:{selected.actorId}
                  </dd>
                </div>
                {selected.agentId ? (
                  <div>
                    <dt className="text-muted-foreground">Agent</dt>
                    <dd className="font-mono">{selected.agentId}</dd>
                  </div>
                ) : null}
              </dl>
              <pre className="max-h-48 overflow-auto rounded bg-muted/50 p-2 text-xs">
                {JSON.stringify(selected.metadata, null, 2)}
              </pre>
            </div>
          )}
        </aside>
      ) : null}
    </div>
  );
}
