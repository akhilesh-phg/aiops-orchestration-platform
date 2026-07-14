"use client";

import { useEffect, useState } from "react";

type Campaign = {
  id: string;
  name: string;
  period: string;
  status: string;
  due_at: string;
};

export default function AccessCampaignsPage() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/v1/access-campaigns")
      .then((r) => r.json())
      .catch(() => setCampaigns([]));
  }, []);

  async function startCampaign() {
    const res = await fetch("/api/v1/access-campaigns", { method: "POST" });
    const data = await res.json();
    setCampaigns((c) => [...c, data]);
    const st = await fetch(`/api/v1/access-campaigns/${data.id}/status`);
    setStatus(JSON.stringify(await st.json(), null, 2));
  }

  return (
    <div className="space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-white">Access Certification Campaigns</h1>
      <p className="text-slate-400">
        Quarterly SOX access certification — reviewer assignment, sign-off, exceptions, evidence bundle.
      </p>
      <button
        type="button"
        onClick={startCampaign}
        className="rounded bg-indigo-600 px-4 py-2 text-sm text-white hover:bg-indigo-500"
      >
        Start quarterly campaign
      </button>
      <ul className="space-y-2">
        {campaigns.map((c) => (
          <li key={c.id} className="rounded border border-slate-700 p-3 text-slate-200">
            {c.name} — {c.period} (due {c.due_at})
          </li>
        ))}
      </ul>
      {status && (
        <pre className="overflow-auto rounded bg-slate-900 p-4 text-xs text-slate-300">{status}</pre>
      )}
    </div>
  );
}
