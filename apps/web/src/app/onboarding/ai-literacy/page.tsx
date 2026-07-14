"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { BookOpen, CheckCircle2 } from "lucide-react";

import { Button, Card } from "@aiops/ui";

import { recordLiteracyCompletion } from "@/lib/api";
import { useSession } from "@/lib/session";

const QUIZ = [
  {
    q: "When must human oversight be required for AI agent actions?",
    options: [
      "Never — autonomous mode is always safe",
      "For high-risk deployments and when confidence is low",
      "Only during business hours",
    ],
    correct: 1,
  },
  {
    q: "What does the EU AI Act Article 50 require?",
    options: [
      "Encrypt all databases",
      "Inform users they are interacting with an AI system",
      "Ban all LLM usage",
    ],
    correct: 1,
  },
  {
    q: "What is the purpose of the kill switch?",
    options: [
      "Delete audit logs",
      "Immediately stop agent execution in an emergency",
      "Upgrade agent models",
    ],
    correct: 1,
  },
];

export default function AILiteracyPage() {
  const { user } = useSession();
  const router = useRouter();
  const [answers, setAnswers] = useState<number[]>(Array(QUIZ.length).fill(-1));
  const [submitted, setSubmitted] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const score =
    answers.filter((a, i) => a === QUIZ[i].correct).length / QUIZ.length;

  const handleSubmit = async () => {
    if (!user?.sub) return;
    if (answers.some((a) => a < 0)) {
      setError("Answer all questions before submitting.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      if (score >= 0.7) {
        await recordLiteracyCompletion(user.sub, score);
        setSubmitted(true);
        setTimeout(() => router.push("/"), 1500);
      } else {
        setError(`Score ${Math.round(score * 100)}% — need 70% to pass. Review and retry.`);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to record completion");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6 p-6">
      <div className="flex items-center gap-3">
        <BookOpen className="h-8 w-8 text-primary" />
        <div>
          <h1 className="text-2xl font-bold">AI Literacy Onboarding</h1>
          <p className="text-sm text-muted-foreground">
            EU AI Act Article 4 — required for admin access
          </p>
        </div>
      </div>

      <Card className="space-y-4 p-4">
        <p className="text-sm">
          This platform deploys AI agents that can take actions on infrastructure. You must
          understand oversight controls, transparency obligations, and prohibited use cases
          before administering the system.
        </p>
      </Card>

      {QUIZ.map((item, idx) => (
        <Card key={item.q} className="space-y-3 p-4">
          <p className="font-medium">
            {idx + 1}. {item.q}
          </p>
          <div className="space-y-2">
            {item.options.map((opt, oi) => (
              <label key={opt} className="flex cursor-pointer items-center gap-2 text-sm">
                <input
                  type="radio"
                  name={`q-${idx}`}
                  checked={answers[idx] === oi}
                  onChange={() => {
                    const next = [...answers];
                    next[idx] = oi;
                    setAnswers(next);
                  }}
                />
                {opt}
              </label>
            ))}
          </div>
        </Card>
      ))}

      {error && (
        <p className="rounded-md border border-destructive/50 bg-destructive/10 p-3 text-sm">
          {error}
        </p>
      )}

      {submitted ? (
        <div className="flex items-center gap-2 text-emerald-400">
          <CheckCircle2 className="h-5 w-5" />
          Completed — redirecting to dashboard…
        </div>
      ) : (
        <Button className="w-full min-h-11" onClick={handleSubmit} disabled={busy}>
          Submit quiz ({Math.round(score * 100)}% so far)
        </Button>
      )}
    </div>
  );
}
