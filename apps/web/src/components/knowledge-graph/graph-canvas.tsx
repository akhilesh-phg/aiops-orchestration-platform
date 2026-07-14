"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { Badge, Button, Card, CardContent, CardHeader, CardTitle } from "@aiops/ui";
import type { KnowledgeGraph, KnowledgeGraphNode } from "@aiops/shared-types";

import { fetchKnowledgeGraph, seedKnowledgeGraph } from "@/lib/api";

const NODE_COLORS: Record<string, string> = {
  Service: "#3b82f6",
  Incident: "#ef4444",
  Runbook: "#10b981",
  Deployment: "#f59e0b",
  Agent: "#8b5cf6",
  AgentAction: "#64748b",
};

const NODE_R = 22;
const WIDTH = 800;
const HEIGHT = 480;

function layoutNodes(nodes: KnowledgeGraphNode[]) {
  const cx = WIDTH / 2;
  const cy = HEIGHT / 2;
  const radius = Math.min(WIDTH, HEIGHT) * 0.35;
  return nodes.map((n, i) => {
    const angle = (2 * Math.PI * i) / Math.max(nodes.length, 1);
    return {
      ...n,
      x: cx + radius * Math.cos(angle),
      y: cy + radius * Math.sin(angle),
    };
  });
}

export function GraphCanvas() {
  const [graph, setGraph] = useState<KnowledgeGraph | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [seeding, setSeeding] = useState(false);
  const [selected, setSelected] = useState<KnowledgeGraphNode | null>(null);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const dragRef = useRef<{ x: number; y: number; panX: number; panY: number } | null>(null);
  const svgRef = useRef<SVGSVGElement>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchKnowledgeGraph();
      setGraph(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load graph");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const positioned = useMemo(
    () => (graph ? layoutNodes(graph.nodes) : []),
    [graph],
  );

  const nodeMap = useMemo(() => new Map(positioned.map((n) => [n.id, n])), [positioned]);

  const handleSeed = async () => {
    setSeeding(true);
    try {
      const data = await seedKnowledgeGraph();
      setGraph(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Seed failed");
    } finally {
      setSeeding(false);
    }
  };

  const onPointerDown = (e: React.PointerEvent) => {
    dragRef.current = { x: e.clientX, y: e.clientY, panX: pan.x, panY: pan.y };
    (e.target as Element).setPointerCapture?.(e.pointerId);
  };

  const onPointerMove = (e: React.PointerEvent) => {
    if (!dragRef.current) return;
    setPan({
      x: dragRef.current.panX + (e.clientX - dragRef.current.x),
      y: dragRef.current.panY + (e.clientY - dragRef.current.y),
    });
  };

  const onPointerUp = () => {
    dragRef.current = null;
  };

  const onWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    setZoom((z) => Math.min(3, Math.max(0.4, z - e.deltaY * 0.001)));
  };

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading knowledge graph…</p>;
  }

  if (error) {
    return (
      <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-sm text-destructive">
        {error}
        <Button variant="outline" size="sm" className="mt-3" onClick={load}>
          Retry
        </Button>
      </div>
    );
  }

  if (!graph) return null;

  return (
    <div className="flex flex-col gap-4 lg:flex-row">
      <div className="min-w-0 flex-1 space-y-3">
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <Badge variant="secondary">{graph.stats.services ?? 0} services</Badge>
          <Badge variant="secondary">{graph.stats.incidents ?? 0} incidents</Badge>
          <Badge variant="secondary">{graph.edges.length} edges</Badge>
          <Button variant="outline" size="sm" onClick={handleSeed} disabled={seeding}>
            {seeding ? "Seeding…" : "Seed demo data"}
          </Button>
          <Button variant="outline" size="sm" onClick={() => { setPan({ x: 0, y: 0 }); setZoom(1); }}>
            Reset view
          </Button>
        </div>

        <div className="overflow-hidden rounded-xl border border-border bg-card">
          <svg
            ref={svgRef}
            viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
            className="h-[480px] w-full cursor-grab touch-none active:cursor-grabbing"
            onPointerDown={onPointerDown}
            onPointerMove={onPointerMove}
            onPointerUp={onPointerUp}
            onPointerLeave={onPointerUp}
            onWheel={onWheel}
          >
            <g transform={`translate(${pan.x}, ${pan.y}) scale(${zoom})`}>
              {graph.edges.map((edge) => {
                const src = nodeMap.get(edge.source);
                const tgt = nodeMap.get(edge.target);
                if (!src || !tgt) return null;
                return (
                  <line
                    key={edge.id}
                    x1={src.x}
                    y1={src.y}
                    x2={tgt.x}
                    y2={tgt.y}
                    stroke="currentColor"
                    strokeOpacity={0.25}
                    strokeWidth={1.5}
                  />
                );
              })}
              {positioned.map((node) => (
                <g
                  key={node.id}
                  transform={`translate(${node.x}, ${node.y})`}
                  className="cursor-pointer"
                  onClick={(e) => {
                    e.stopPropagation();
                    setSelected(node);
                  }}
                >
                  <circle
                    r={NODE_R}
                    fill={NODE_COLORS[node.type] ?? "#64748b"}
                    fillOpacity={selected?.id === node.id ? 1 : 0.75}
                    stroke={selected?.id === node.id ? "#fff" : "transparent"}
                    strokeWidth={2}
                  />
                  <text
                    textAnchor="middle"
                    dy={NODE_R + 14}
                    className="fill-foreground text-[10px]"
                    style={{ fontSize: 10 }}
                  >
                    {node.label.length > 14 ? `${node.label.slice(0, 12)}…` : node.label}
                  </text>
                </g>
              ))}
            </g>
          </svg>
        </div>
      </div>

      {selected ? (
        <Card className="w-full shrink-0 lg:w-72">
          <CardHeader>
            <CardTitle className="text-base">{selected.label}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            <Badge variant="outline">{selected.type}</Badge>
            <p className="font-mono text-xs text-muted-foreground">{selected.id}</p>
            {Object.keys(selected.properties).length > 0 ? (
              <pre className="max-h-48 overflow-auto rounded bg-muted/50 p-2 text-xs">
                {JSON.stringify(selected.properties, null, 2)}
              </pre>
            ) : (
              <p className="text-muted-foreground">No additional properties</p>
            )}
            <Button variant="outline" size="sm" onClick={() => setSelected(null)}>
              Close panel
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Card className="hidden w-72 shrink-0 lg:block">
          <CardContent className="pt-6 text-sm text-muted-foreground">
            Click a node to view details. Drag to pan, scroll to zoom.
          </CardContent>
        </Card>
      )}
    </div>
  );
}
