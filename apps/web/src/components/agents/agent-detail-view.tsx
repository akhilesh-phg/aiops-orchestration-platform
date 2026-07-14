"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

import {
  Badge,
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@aiops/ui";
import type { Agent, AgentMode, AgentTask } from "@aiops/shared-types";

import { fetchAgent, fetchAgentTasks, promoteAgent, updateAgent } from "@/lib/api";
import { canConfigureAgents } from "@/lib/rbac";
import { useSession } from "@/lib/session";

import { ConfidenceBadge } from "../confidence-badge";

const MODES: AgentMode[] = ["advisory", "supervised", "autonomous"];
const DEFAULT_ACTIONS = ["read", "recommend", "execute"];
const DEFAULT_RESOURCES = ["deployments", "pipelines", "alerts"];
const DEFAULT_ENVIRONMENTS = ["staging", "production"];

function configList(config: Record<string, unknown>, key: string, fallback: string[]) {
  const val = config[key];
  if (Array.isArray(val)) return val.map(String);
  return fallback;
}

function configNumber(config: Record<string, unknown>, key: string, fallback: number) {
  const val = config[key];
  return typeof val === "number" ? val : fallback;
}

export function AgentDetailView({ agentId }: { agentId: string }) {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const canConfigure = canConfigureAgents(role);

  const [agent, setAgent] = useState<Agent | null>(null);
  const [tasks, setTasks] = useState<AgentTask[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [promoting, setPromoting] = useState(false);

  const [mode, setMode] = useState<AgentMode>("advisory");
  const [minConfidence, setMinConfidence] = useState(0.7);
  const [autoApproveThreshold, setAutoApproveThreshold] = useState(0.9);
  const [allowedActions, setAllowedActions] = useState<string[]>(DEFAULT_ACTIONS);
  const [allowedResources, setAllowedResources] = useState<string[]>(DEFAULT_RESOURCES);
  const [allowedEnvironments, setAllowedEnvironments] = useState<string[]>(DEFAULT_ENVIRONMENTS);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [a, t] = await Promise.all([fetchAgent(agentId), fetchAgentTasks(agentId)]);
      setAgent(a);
      setTasks(t);
      setMode(a.mode);
      setMinConfidence(configNumber(a.config, "min_confidence", 0.7));
      setAutoApproveThreshold(configNumber(a.config, "auto_approve_threshold", 0.9));
      setAllowedActions(configList(a.config, "allowed_actions", DEFAULT_ACTIONS));
      setAllowedResources(configList(a.config, "allowed_resources", DEFAULT_RESOURCES));
      setAllowedEnvironments(configList(a.config, "allowed_environments", DEFAULT_ENVIRONMENTS));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load agent");
    } finally {
      setLoading(false);
    }
  }, [agentId]);

  useEffect(() => {
    load();
  }, [load]);

  const pendingTasks = useMemo(
    () => tasks.filter((t) => t.requiresApproval && t.status === "awaiting_approval"),
    [tasks],
  );

  const handleSaveConfig = async () => {
    if (!canConfigure) return;
    setSaving(true);
    try {
      const updated = await updateAgent(agentId, {
        mode,
        config: {
          ...agent?.config,
          min_confidence: minConfidence,
          auto_approve_threshold: autoApproveThreshold,
          allowed_actions: allowedActions,
          allowed_resources: allowedResources,
          allowed_environments: allowedEnvironments,
        },
      });
      setAgent(updated);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to save configuration");
    } finally {
      setSaving(false);
    }
  };

  const handlePromote = async (force = false) => {
    if (!canConfigure) return;
    setPromoting(true);
    try {
      const updated = await promoteAgent(agentId, force);
      setAgent(updated);
      setMode(updated.mode);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Promotion failed");
    } finally {
      setPromoting(false);
    }
  };

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading agent…</p>;
  }

  if (error && !agent) {
    return (
      <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-sm text-destructive">
        {error}
        <Button variant="outline" size="sm" className="mt-3" onClick={load}>
          Retry
        </Button>
      </div>
    );
  }

  if (!agent) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">{agent.name}</h2>
          <p className="mt-1 text-muted-foreground">
            {agent.agentType} · {agent.environment} ·{" "}
            <span className="capitalize">{agent.mode}</span>
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant={agent.status === "running" ? "success" : "secondary"} className="capitalize">
            {agent.status}
          </Badge>
          {canConfigure ? (
            <Button size="sm" disabled={promoting} onClick={() => handlePromote(false)}>
              {promoting ? "Promoting…" : "Promote mode"}
            </Button>
          ) : (
            <Button size="sm" disabled title="Requires admin role">
              Promote mode
            </Button>
          )}
        </div>
      </div>

      {error ? <p className="text-sm text-amber-400">{error}</p> : null}

      <Tabs defaultValue="overview">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="actions">Actions</TabsTrigger>
          <TabsTrigger value="configuration">Configuration</TabsTrigger>
          <TabsTrigger value="permissions">Permissions</TabsTrigger>
        </TabsList>

        <TabsContent value="overview">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard label="Mode" value={agent.mode} />
            <StatCard label="Environment" value={agent.environment} />
            <StatCard label="Tasks" value={String(tasks.length)} />
            <StatCard label="Pending approval" value={String(pendingTasks.length)} />
          </div>
          <Card className="mt-4">
            <CardHeader>
              <CardTitle className="text-base">Recent tasks</CardTitle>
            </CardHeader>
            <CardContent>
              {tasks.length === 0 ? (
                <p className="text-sm text-muted-foreground">No tasks yet</p>
              ) : (
                <ul className="divide-y divide-border">
                  {tasks.slice(0, 8).map((task) => (
                    <li key={task.id} className="flex flex-wrap items-center justify-between gap-2 py-3">
                      <div>
                        <p className="font-mono text-xs">{task.id}</p>
                        <p className="text-sm capitalize text-muted-foreground">{task.status}</p>
                      </div>
                      {task.confidenceScore != null ? (
                        <ConfidenceBadge score={task.confidenceScore} />
                      ) : null}
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="actions">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Task history</CardTitle>
            </CardHeader>
            <CardContent>
              {tasks.length === 0 ? (
                <p className="text-sm text-muted-foreground">No actions recorded</p>
              ) : (
                <ul className="space-y-3">
                  {tasks.map((task) => (
                    <li key={task.id} className="rounded-lg border border-border/60 p-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-mono text-xs">{task.id}</span>
                        <Badge variant="outline" className="capitalize">
                          {task.status}
                        </Badge>
                      </div>
                      {task.recommendation?.message ? (
                        <p className="mt-2 text-sm">{String(task.recommendation.message)}</p>
                      ) : null}
                      {task.error ? <p className="mt-1 text-xs text-red-400">{task.error}</p> : null}
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="configuration">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Agent mode & confidence</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <label className="text-sm font-medium">Operating mode</label>
                <select
                  className="mt-2 w-full rounded-md border border-border bg-background px-3 py-2 text-sm disabled:opacity-50"
                  value={mode}
                  disabled={!canConfigure}
                  onChange={(e) => setMode(e.target.value as AgentMode)}
                >
                  {MODES.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </select>
              </div>

              <SliderField
                label="Minimum confidence"
                value={minConfidence}
                disabled={!canConfigure}
                onChange={setMinConfidence}
              />
              <SliderField
                label="Auto-approve threshold"
                value={autoApproveThreshold}
                disabled={!canConfigure}
                onChange={setAutoApproveThreshold}
              />

              <CheckboxGroup
                label="Allowed actions"
                options={DEFAULT_ACTIONS}
                selected={allowedActions}
                disabled={!canConfigure}
                onChange={setAllowedActions}
              />
              <CheckboxGroup
                label="Allowed resources"
                options={DEFAULT_RESOURCES}
                selected={allowedResources}
                disabled={!canConfigure}
                onChange={setAllowedResources}
              />
              <CheckboxGroup
                label="Allowed environments"
                options={DEFAULT_ENVIRONMENTS}
                selected={allowedEnvironments}
                disabled={!canConfigure}
                onChange={setAllowedEnvironments}
              />

              <div className="flex flex-wrap gap-2">
                <Button disabled={!canConfigure || saving} onClick={handleSaveConfig}>
                  {saving ? "Saving…" : "Save configuration"}
                </Button>
                {canConfigure ? (
                  <Button variant="outline" disabled={promoting} onClick={() => handlePromote(true)}>
                    Force promote
                  </Button>
                ) : null}
              </div>
              {!canConfigure ? (
                <p className="text-xs text-muted-foreground">Configuration requires admin role</p>
              ) : null}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="permissions">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Role-based access</CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-3 text-sm">
                <PermissionRow label="View agent" roles={["viewer", "operator", "admin", "super_admin"]} />
                <PermissionRow label="Run tasks" roles={["operator", "admin", "super_admin"]} />
                <PermissionRow label="Configure agent" roles={["admin", "super_admin"]} active={canConfigure} />
                <PermissionRow label="Promote mode" roles={["admin", "super_admin"]} active={canConfigure} />
              </ul>
              <p className="mt-4 text-xs text-muted-foreground">
                Your role: <span className="font-medium capitalize">{role.replace("_", " ")}</span>
              </p>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <Card>
      <CardContent className="pt-4">
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="mt-1 text-lg font-semibold capitalize">{value}</p>
      </CardContent>
    </Card>
  );
}

function SliderField({
  label,
  value,
  disabled,
  onChange,
}: {
  label: string;
  value: number;
  disabled?: boolean;
  onChange: (v: number) => void;
}) {
  return (
    <div>
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium">{label}</span>
        <span className="text-muted-foreground">{(value * 100).toFixed(0)}%</span>
      </div>
      <input
        type="range"
        min={0}
        max={100}
        disabled={disabled}
        value={Math.round(value * 100)}
        onChange={(e) => onChange(Number(e.target.value) / 100)}
        className="mt-2 w-full accent-primary disabled:opacity-50"
      />
    </div>
  );
}

function CheckboxGroup({
  label,
  options,
  selected,
  disabled,
  onChange,
}: {
  label: string;
  options: string[];
  selected: string[];
  disabled?: boolean;
  onChange: (v: string[]) => void;
}) {
  const toggle = (opt: string) => {
    if (selected.includes(opt)) {
      onChange(selected.filter((s) => s !== opt));
    } else {
      onChange([...selected, opt]);
    }
  };

  return (
    <div>
      <p className="text-sm font-medium">{label}</p>
      <div className="mt-2 flex flex-wrap gap-2">
        {options.map((opt) => (
          <label
            key={opt}
            className={`flex cursor-pointer items-center gap-2 rounded-md border px-3 py-1.5 text-sm ${
              selected.includes(opt) ? "border-primary bg-primary/10" : "border-border"
            } ${disabled ? "cursor-not-allowed opacity-50" : ""}`}
          >
            <input
              type="checkbox"
              className="accent-primary"
              checked={selected.includes(opt)}
              disabled={disabled}
              onChange={() => toggle(opt)}
            />
            {opt}
          </label>
        ))}
      </div>
    </div>
  );
}

function PermissionRow({
  label,
  roles,
  active,
}: {
  label: string;
  roles: string[];
  active?: boolean;
}) {
  return (
    <li className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border/60 px-3 py-2">
      <span>{label}</span>
      <div className="flex flex-wrap gap-1">
        {roles.map((r) => (
          <Badge key={r} variant={active && r.includes("admin") ? "success" : "secondary"} className="text-xs">
            {r.replace("_", " ")}
          </Badge>
        ))}
      </div>
    </li>
  );
}
