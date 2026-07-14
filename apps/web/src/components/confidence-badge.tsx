import type { ConfidenceLevel } from "@aiops/shared-types";

function levelFromScore(score: number): ConfidenceLevel {
  if (score >= 0.85) return "high";
  if (score >= 0.6) return "medium";
  if (score >= 0.3) return "low";
  return "rejected";
}

const STYLES: Record<ConfidenceLevel, string> = {
  high: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  medium: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  low: "bg-orange-500/15 text-orange-400 border-orange-500/30",
  rejected: "bg-red-500/15 text-red-400 border-red-500/30",
};

export function ConfidenceBadge({
  score,
  level,
}: {
  score?: number;
  level?: string;
}) {
  if (score == null && !level) return null;
  const resolved = (level as ConfidenceLevel) ?? (score != null ? levelFromScore(score) : "low");
  const label = resolved.charAt(0).toUpperCase() + resolved.slice(1);
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium ${STYLES[resolved] ?? STYLES.low}`}
      title={
        score != null
          ? `${(score * 100).toFixed(0)}% confidence — ${label}`
          : `${label} confidence`
      }
    >
      {score != null && <span>{(score * 100).toFixed(0)}%</span>}
      <span>{label}</span>
    </span>
  );
}
