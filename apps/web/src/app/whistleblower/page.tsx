"use client";

import { useState } from "react";
import { Button, Input, Textarea } from "@aiops/ui";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function WhistleblowerPage() {
  const [category, setCategory] = useState("misconduct");
  const [summary, setSummary] = useState("");
  const [ticketCode, setTicketCode] = useState<string | null>(null);
  const [lookupCode, setLookupCode] = useState("");
  const [lookupStatus, setLookupStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    setError(null);
    const res = await fetch(`${API_URL}/api/v1/public/whistleblower`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ category, summary }),
    });
    if (!res.ok) {
      setError("Submission failed");
      return;
    }
    const data = await res.json();
    setTicketCode(data.ticket_code);
  }

  async function lookup() {
    setError(null);
    const res = await fetch(`${API_URL}/api/v1/public/whistleblower/lookup/${lookupCode}`);
    if (!res.ok) {
      setError("Ticket not found");
      return;
    }
    const data = await res.json();
    setLookupStatus(data.status);
  }

  return (
    <div className="mx-auto max-w-lg space-y-8 p-8">
      <header>
        <h1 className="text-2xl font-bold">Confidential Reporting</h1>
        <p className="mt-2 text-muted-foreground">
          Anonymous reporting channel per EU Whistleblowing Directive (2019/1937). Save your ticket code to follow up.
        </p>
      </header>

      {!ticketCode ? (
        <div className="space-y-4">
          <label className="block text-sm font-medium">
            Category
            <select
              className="mt-1 w-full rounded-md border bg-background px-3 py-2"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
            >
              <option value="misconduct">Misconduct</option>
              <option value="fraud">Fraud</option>
              <option value="safety">Safety</option>
              <option value="discrimination">Discrimination</option>
              <option value="other">Other</option>
            </select>
          </label>
          <label className="block text-sm font-medium">
            Summary
            <Textarea
              className="mt-1"
              rows={6}
              value={summary}
              onChange={(e) => setSummary(e.target.value)}
              placeholder="Describe your concern..."
            />
          </label>
          <Button onClick={submit} disabled={!summary.trim()}>
            Submit report
          </Button>
        </div>
      ) : (
        <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-4">
          <p className="font-medium">Report submitted</p>
          <p className="mt-2 font-mono text-lg">{ticketCode}</p>
          <p className="mt-2 text-sm text-muted-foreground">
            Store this code securely. It is the only way to check status without identifying yourself.
          </p>
        </div>
      )}

      <section className="border-t pt-8">
        <h2 className="text-lg font-semibold">Check status</h2>
        <div className="mt-4 flex gap-2">
          <Input
            placeholder="Ticket code"
            value={lookupCode}
            onChange={(e) => setLookupCode(e.target.value)}
          />
          <Button variant="outline" onClick={lookup}>
            Lookup
          </Button>
        </div>
        {lookupStatus && <p className="mt-2 text-sm">Status: {lookupStatus}</p>}
      </section>

      {error && <p className="text-sm text-destructive">{error}</p>}
    </div>
  );
}
