import { LlmDashboard } from "@/components/llm/llm-dashboard";

export default function LlmPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">LLM Observability</h2>
        <p className="mt-1 text-muted-foreground">
          Token usage, cost tracking, and model performance
        </p>
      </section>
      <LlmDashboard />
    </div>
  );
}
