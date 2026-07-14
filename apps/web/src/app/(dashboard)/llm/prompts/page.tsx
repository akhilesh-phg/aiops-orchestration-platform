import Link from "next/link";

import { PromptInspector } from "@/components/llm/prompt-inspector";

export default function PromptInspectorPage() {
  return (
    <div className="space-y-6">
      <section>
        <Link href="/llm" className="text-sm text-primary hover:underline">
          ← LLM Observability
        </Link>
        <h2 className="mt-2 text-2xl font-bold tracking-tight">Prompt Inspector</h2>
        <p className="mt-1 text-muted-foreground">
          Review LLM prompts with audit logging (admin only)
        </p>
      </section>
      <PromptInspector />
    </div>
  );
}
