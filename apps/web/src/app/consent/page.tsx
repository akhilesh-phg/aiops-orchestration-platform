"use client";

import { useCallback, useEffect, useState } from "react";
import { Button } from "@aiops/ui";
import { useSession } from "@/lib/session";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type Consent = { purpose: string; granted_at: string; withdrawn_at: string | null; valid: boolean };

export default function ConsentPage() {
  const { user } = useSession();
  const subjectId = user?.email ?? "";
  const [consents, setConsents] = useState<Consent[]>([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!subjectId) return;
    setLoading(true);
    const res = await fetch(
      `${API_URL}/api/v1/consent/me?subject_id=${encodeURIComponent(subjectId)}`,
      { headers: { Authorization: `Bearer ${localStorage.getItem("token") ?? ""}` } }
    );
    if (res.ok) {
      const data = await res.json();
      setConsents(data.consents ?? []);
    }
    setLoading(false);
  }, [subjectId]);

  useEffect(() => {
    load();
  }, [load]);

  async function withdraw(purpose: string) {
    await fetch(
      `${API_URL}/api/v1/consent/${encodeURIComponent(purpose)}?subject_id=${encodeURIComponent(subjectId)}`,
      {
        method: "DELETE",
        headers: { Authorization: `Bearer ${localStorage.getItem("token") ?? ""}` },
      }
    );
    await load();
  }

  return (
    <div className="mx-auto max-w-lg space-y-6 p-8">
      <h1 className="text-2xl font-bold">Consent preferences</h1>
      <p className="text-muted-foreground">
        Withdraw consent at any time (GDPR Art. 7(3)). Processing stops within 5 minutes.
      </p>
      {loading ? (
        <p className="text-sm text-muted-foreground">Loading…</p>
      ) : consents.length === 0 ? (
        <p className="text-sm text-muted-foreground">No consent records found.</p>
      ) : (
        <ul className="space-y-3">
          {consents.map((c) => (
            <li key={c.purpose} className="flex items-center justify-between rounded-lg border p-4">
              <div>
                <p className="font-medium">{c.purpose}</p>
                <p className="text-xs text-muted-foreground">
                  {c.valid ? `Granted ${c.granted_at}` : "Withdrawn"}
                </p>
              </div>
              {c.valid && (
                <Button variant="outline" size="sm" onClick={() => withdraw(c.purpose)}>
                  Withdraw
                </Button>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
