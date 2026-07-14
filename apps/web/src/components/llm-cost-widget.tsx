"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import type { LLMInteractionSummary } from "@aiops/shared-types";

import { fetchLlmSummary } from "@/lib/api";

export function LlmCostWidget({ showDetailsLink = false }: { showDetailsLink?: boolean }) {
  const [summary, setSummary] = useState<LLMInteractionSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchLlmSummary()
      .then(setSummary)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <h3 className="mb-4 text-sm font-medium text-muted-foreground">LLM Cost</h3>
      {error && <p className="text-sm text-muted-foreground">{error}</p>}
      {!error && !summary && <p className="text-sm text-muted-foreground">Loading…</p>}
      {summary && (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="Total cost" value={`$${summary.totalCostUsd.toFixed(2)}`} />
          <Stat label="API calls" value={summary.totalCalls.toLocaleString()} />
          <Stat label="Tokens" value={summary.totalTokens.toLocaleString()} />
          <Stat label="Avg latency" value={`${summary.avgLatencyMs.toFixed(0)}ms`} />
        </div>
      )}
      {showDetailsLink && summary && (
        <Link href="/llm" className="mt-4 inline-block text-sm text-primary hover:underline">
          View details →
        </Link>
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="text-lg font-semibold">{value}</p>
    </div>
  );
}
