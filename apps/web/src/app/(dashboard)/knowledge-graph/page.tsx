import { GraphCanvas } from "@/components/knowledge-graph/graph-canvas";

export default function KnowledgeGraphPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Knowledge Graph</h2>
        <p className="mt-1 text-muted-foreground">
          Service dependency map and incident patterns (v1)
        </p>
      </section>
      <GraphCanvas />
    </div>
  );
}
