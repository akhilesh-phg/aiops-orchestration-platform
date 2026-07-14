import type { ActivityEvent } from "@aiops/shared-types";

import { getStoredSession } from "./api";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function wsUrl(): string {
  const base = API_URL.replace(/^http/, "ws");
  return `${base}/api/v1/activity/ws`;
}

export type ActivityWsMessage =
  | { type: "event"; event: ActivityEvent }
  | { type: "ping" };

export function connectActivityWebSocket(
  onEvent: (event: ActivityEvent) => void,
  onStatus?: (connected: boolean) => void,
): () => void {
  let ws: WebSocket | null = null;
  let closed = false;

  const connect = () => {
    if (closed) return;
    ws = new WebSocket(wsUrl());

    ws.onopen = () => onStatus?.(true);

    ws.onmessage = (msg) => {
      try {
        const data = JSON.parse(msg.data as string) as ActivityWsMessage & Record<string, unknown>;
        if (data.type === "event" && data.event) {
          onEvent(data.event as ActivityEvent);
        } else if (data.id && data.title) {
          onEvent({
            id: String(data.id),
            timestamp: String(data.timestamp ?? new Date().toISOString()),
            eventType: String(data.event_type ?? data.eventType ?? "unknown"),
            severity: (data.severity as ActivityEvent["severity"]) ?? "info",
            title: String(data.title),
            description: data.description ? String(data.description) : undefined,
            actorType: (data.actor_type ?? data.actorType ?? "system") as ActivityEvent["actorType"],
            actorId: String(data.actor_id ?? data.actorId ?? "system"),
            metadata: (data.metadata as Record<string, unknown>) ?? {},
          });
        }
      } catch {
        /* ignore malformed */
      }
    };

    ws.onclose = () => {
      onStatus?.(false);
      if (!closed) setTimeout(connect, 3000);
    };

    ws.onerror = () => ws?.close();
  };

  connect();

  return () => {
    closed = true;
    ws?.close();
  };
}

export function getWsAuthHeaders(): Record<string, string> {
  const session = getStoredSession();
  const headers: Record<string, string> = {};
  if (session?.token) {
    headers.Authorization = `Bearer ${session.token}`;
  }
  return headers;
}
