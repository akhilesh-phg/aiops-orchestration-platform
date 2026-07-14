"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  Copy,
  Minimize2,
  PanelRightClose,
  RefreshCw,
  Save,
} from "lucide-react";

import {
  Badge,
  Button,
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
  Input,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@aiops/ui";

import {
  fetchAgents,
  fetchConnectors,
  fetchLlmSummary,
  resetDemo,
  verifyAuditChain,
} from "@/lib/api";
import {
  controlApplyPreset,
  controlFlipConnectorMode,
  controlForceConnectorStatus,
  controlImpersonate,
  controlInjectAuditTamper,
  controlInjectCostSpike,
  controlOverrideAgent,
  controlPauseScenario,
  controlPinLlmResponse,
  controlReplayScenario,
  controlResetScope,
  controlSavePreset,
  controlSetBranding,
  controlSetFeatureGates,
  controlSetTimeOffset,
  controlStartScenario,
  controlStepScenario,
  controlUseRealLlm,
  FEATURE_GATE_MODULES,
  fetchDemoControlState,
  getDemoControlWsUrl,
  previewRoutingDecision,
  SCENARIO_STEPS,
  type DemoControlState,
} from "@/lib/demo-control";
import { useDemo } from "@/lib/demo";
import { useSession } from "@/lib/session";

const TABS = [
  "scenarios",
  "connectors",
  "agents",
  "llm",
  "rbac",
  "branding",
  "gates",
  "audit",
  "time",
  "reset",
] as const;

const SCENARIOS = [
  "cicd_failure",
  "prod_incident",
  "cost_spike",
  "security_vuln",
  "compliance_audit",
] as const;

const IMPERSONATE_ROLES = [
  { role: "viewer", user: "viewer", password: "ViewerDemo!" },
  { role: "operator", user: "operator", password: "OperatorDemo!" },
  { role: "admin", user: "admin", password: "AdminDemo!" },
  { role: "super_admin", user: "superadmin", password: "SuperAdminDemo!" },
];

const MFA_SECRET = "JBSWY3DPEHPK3PXP";

export function DemoConsole() {
  const { info } = useDemo();
  const { user } = useSession();
  const [state, setState] = useState<DemoControlState | null>(null);
  const [tab, setTab] = useState<(typeof TABS)[number]>("scenarios");
  const [minimized, setMinimized] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [connectors, setConnectors] = useState<
    Array<{ id: string; name: string; connectorType: string; lastHealthStatus?: string }>
  >([]);
  const [agents, setAgents] = useState<Array<{ id: string; name: string; mode: string }>>([]);
  const [llmSummary, setLlmSummary] = useState<{
    totalCostUsd: number;
    totalCalls: number;
  } | null>(null);
  const [presets, setPresets] = useState<string[]>([]);
  const [presetName, setPresetName] = useState("");
  const [resetScope, setResetScope] = useState("all");
  const [confirmReset, setConfirmReset] = useState(false);
  const [auditResult, setAuditResult] = useState<string | null>(null);
  const [nextLlmText, setNextLlmText] = useState(
    "Recommend rolling restart of api-gateway deployment to clear memory pressure.",
  );
  const wsRef = useRef<WebSocket | null>(null);

  const isDemoEngineer =
    user?.roles.includes("demo_engineer") || user?.roles.includes("super_admin");

  const load = useCallback(async () => {
    try {
      const s = await fetchDemoControlState();
      setState(s);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load control state");
    }
  }, []);

  useEffect(() => {
    if (!info?.demo || !isDemoEngineer) return;
    load();
    fetchConnectors().then(setConnectors).catch(() => {});
    fetchAgents().then(setAgents).catch(() => {});
    fetchLlmSummary()
      .then((s) => setLlmSummary({ totalCostUsd: s.totalCostUsd, totalCalls: s.totalCalls }))
      .catch(() => {});
    import("@/lib/demo-control")
      .then((m) => m.controlListPresets())
      .then((p) => setPresets(Object.keys(p)))
      .catch(() => {});
  }, [info?.demo, isDemoEngineer, load]);

  useEffect(() => {
    if (!info?.demo || !isDemoEngineer) return;
    const ws = new WebSocket(getDemoControlWsUrl());
    wsRef.current = ws;
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data) as { type: string; state: DemoControlState };
        if (msg.type === "state" && msg.state) setState(msg.state);
      } catch {
        /* ignore */
      }
    };
    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [info?.demo, isDemoEngineer]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === ".") {
        e.preventDefault();
        setMinimized((m) => !m);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const run = async (fn: () => Promise<DemoControlState | Record<string, DemoControlState>>) => {
    setBusy(true);
    setError(null);
    try {
      const result = await fn();
      if ("scenario" in result) setState(result as DemoControlState);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Action failed");
    } finally {
      setBusy(false);
    }
  };

  if (!info?.demo) {
    return (
      <div className="p-8 text-center text-muted-foreground">
        Demo control panel is not available in this environment.
      </div>
    );
  }

  if (!isDemoEngineer) {
    return (
      <div className="mx-auto max-w-md p-8 text-center">
        <h2 className="text-lg font-semibold">Demo engineer access required</h2>
        <p className="mt-2 text-sm text-muted-foreground">
          Sign in as superadmin@demo (demo_engineer role) to use the control panel.
        </p>
        <Button asChild className="mt-4">
          <Link href="/demo">Back to scenarios</Link>
        </Button>
      </div>
    );
  }

  if (minimized) {
    return (
      <button
        type="button"
        onClick={() => setMinimized(false)}
        className="fixed bottom-4 right-4 z-50 flex items-center gap-2 rounded-full border border-amber-500/50 bg-amber-500/20 px-4 py-2 text-sm font-medium shadow-lg backdrop-blur hover:bg-amber-500/30"
        title="Expand demo console (Cmd/Ctrl + .)"
      >
        <PanelRightClose className="h-4 w-4" />
        Demo Console
      </button>
    );
  }

  const activeScenario = state?.scenario?.active;
  const steps = activeScenario ? SCENARIO_STEPS[activeScenario] ?? [] : [];
  const currentStep = state?.scenario?.current_step ?? 0;

  return (
    <div className="flex min-h-[calc(100dvh-8rem)] flex-col gap-4 lg:flex-row">
      <aside className="w-full shrink-0 lg:w-48">
        <div className="flex items-center justify-between gap-2">
          <h1 className="text-lg font-semibold">Demo Console</h1>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={() => setMinimized(true)}
            title="Minimize (Cmd/Ctrl + .)"
          >
            <Minimize2 className="h-4 w-4" />
          </Button>
        </div>
        <p className="text-xs text-muted-foreground">Live overrides · WebSocket synced</p>
        <nav className="mt-4 flex flex-wrap gap-1 lg:flex-col">
          {TABS.map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setTab(t)}
              className={`rounded-md px-3 py-2 text-left text-sm capitalize ${
                tab === t
                  ? "bg-primary/15 font-medium text-primary"
                  : "text-muted-foreground hover:bg-muted"
              }`}
            >
              {t === "gates" ? "Feature Gates" : t}
            </button>
          ))}
        </nav>
        <div className="mt-4 space-y-2">
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="w-full"
            disabled={busy}
            onClick={() =>
              state &&
              navigator.clipboard.writeText(JSON.stringify(state, null, 2))
            }
          >
            <Copy className="mr-1 h-3 w-3" />
            Copy state JSON
          </Button>
          <div className="flex gap-1">
            <Input
              placeholder="Preset name"
              value={presetName}
              onChange={(e) => setPresetName(e.target.value)}
              className="h-8 text-xs"
            />
            <Button
              type="button"
              size="sm"
              variant="outline"
              disabled={!presetName || busy}
              onClick={() =>
                run(async () => {
                  await controlSavePreset(presetName);
                  const p = await import("@/lib/demo-control").then((m) =>
                    m.controlListPresets(),
                  );
                  setPresets(Object.keys(p));
                  return state!;
                })
              }
            >
              <Save className="h-3 w-3" />
            </Button>
          </div>
          {presets.map((p) => (
            <Button
              key={p}
              type="button"
              variant="ghost"
              size="sm"
              className="w-full justify-start text-xs"
              disabled={busy}
              onClick={() => run(() => controlApplyPreset(p))}
            >
              Apply: {p}
            </Button>
          ))}
        </div>
      </aside>

      <main className="min-w-0 flex-1">
        {error && <p className="mb-2 text-sm text-red-400">{error}</p>}
        {!state ? (
          <p className="text-sm text-muted-foreground">Loading control state…</p>
        ) : (
          <Tabs value={tab} onValueChange={(v) => setTab(v as (typeof TABS)[number])}>
            <TabsList className="hidden" />
            <TabsContent value="scenarios" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Scenarios</CardTitle>
                  <CardDescription>Step through scripted demo narratives</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex flex-wrap gap-2">
                    {SCENARIOS.map((s) => (
                      <Button
                        key={s}
                        type="button"
                        variant={activeScenario === s ? "default" : "outline"}
                        size="sm"
                        disabled={busy}
                        onClick={() => run(() => controlStartScenario(s))}
                      >
                        {s.replace(/_/g, " ")}
                      </Button>
                    ))}
                  </div>
                  {activeScenario && (
                    <>
                      <div className="h-2 overflow-hidden rounded-full bg-muted">
                        <div
                          className="h-full bg-primary transition-all"
                          style={{
                            width: `${steps.length ? ((currentStep + 1) / steps.length) * 100 : 0}%`,
                          }}
                        />
                      </div>
                      <p className="text-sm font-medium">
                        Step {currentStep + 1}/{steps.length}:{" "}
                        {steps[currentStep] ?? "Complete"}
                      </p>
                      {state.scenario.paused && (
                        <Badge variant="secondary">Paused</Badge>
                      )}
                      <div className="flex flex-wrap gap-2">
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          disabled={busy}
                          onClick={() => run(controlPauseScenario)}
                        >
                          Pause
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          disabled={busy}
                          onClick={() => run(controlStepScenario)}
                        >
                          Next step
                        </Button>
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          disabled={busy}
                          onClick={() => run(controlReplayScenario)}
                        >
                          Replay
                        </Button>
                      </div>
                    </>
                  )}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="connectors" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Connectors</CardTitle>
                </CardHeader>
                <CardContent className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b text-left text-muted-foreground">
                        <th className="pb-2 pr-4">Name</th>
                        <th className="pb-2 pr-4">Status</th>
                        <th className="pb-2 pr-4">Latency</th>
                        <th className="pb-2 pr-4">Error %</th>
                        <th className="pb-2">Mode</th>
                      </tr>
                    </thead>
                    <tbody>
                      {connectors.map((c) => {
                        const ov = state.connectors[c.id] ?? {};
                        return (
                          <tr key={c.id} className="border-b border-border/50">
                            <td className="py-2 pr-4 font-medium">{c.name}</td>
                            <td className="py-2 pr-4">
                              <select
                                className="rounded border bg-background px-2 py-1 text-xs"
                                value={ov.force_status ?? c.lastHealthStatus ?? "healthy"}
                                onChange={(e) =>
                                  run(() =>
                                    controlForceConnectorStatus(
                                      c.id,
                                      e.target.value,
                                      ov.latency_ms ?? 0,
                                      ov.error_rate ?? 0,
                                    ),
                                  )
                                }
                              >
                                <option value="healthy">healthy</option>
                                <option value="degraded">degraded</option>
                                <option value="unhealthy">unhealthy</option>
                              </select>
                            </td>
                            <td className="py-2 pr-4">
                              <input
                                type="range"
                                min={0}
                                max={5000}
                                step={100}
                                value={ov.latency_ms ?? 0}
                                onChange={(e) =>
                                  run(() =>
                                    controlForceConnectorStatus(
                                      c.id,
                                      ov.force_status ?? "healthy",
                                      Number(e.target.value),
                                      ov.error_rate ?? 0,
                                    ),
                                  )
                                }
                                className="w-24"
                              />
                              <span className="ml-1 text-xs">{ov.latency_ms ?? 0}ms</span>
                            </td>
                            <td className="py-2 pr-4">
                              <input
                                type="range"
                                min={0}
                                max={100}
                                value={Math.round((ov.error_rate ?? 0) * 100)}
                                onChange={(e) =>
                                  run(() =>
                                    controlForceConnectorStatus(
                                      c.id,
                                      ov.force_status ?? "healthy",
                                      ov.latency_ms ?? 0,
                                      Number(e.target.value) / 100,
                                    ),
                                  )
                                }
                                className="w-20"
                              />
                            </td>
                            <td className="py-2">
                              <Button
                                type="button"
                                variant="outline"
                                size="sm"
                                onClick={() =>
                                  run(() =>
                                    controlFlipConnectorMode(
                                      c.id,
                                      ov.mode === "real" ? "mock" : "real",
                                    ),
                                  )
                                }
                              >
                                {ov.mode ?? "mock"}
                              </Button>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="agents" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Agents</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {agents.map((a) => {
                    const ov = state.agents[a.id] ?? {};
                    const conf = ov.confidence_override ?? 0.92;
                    return (
                      <div
                        key={a.id}
                        className="rounded-lg border border-border p-4 space-y-2"
                      >
                        <p className="font-medium">{a.name}</p>
                        <label className="flex items-center gap-2 text-sm">
                          Mode
                          <select
                            className="rounded border bg-background px-2 py-1"
                            value={ov.mode_override ?? a.mode}
                            onChange={(e) =>
                              run(() =>
                                controlOverrideAgent(a.id, {
                                  mode_override: e.target.value,
                                  confidence_override: ov.confidence_override,
                                  force_outcome: ov.force_outcome,
                                }),
                              )
                            }
                          >
                            <option value="advisory">advisory</option>
                            <option value="supervised">supervised</option>
                            <option value="autonomous">autonomous</option>
                          </select>
                        </label>
                        <label className="block text-sm">
                          Confidence: {conf.toFixed(2)}
                          <input
                            type="range"
                            min={0}
                            max={1}
                            step={0.01}
                            value={conf}
                            className="mt-1 w-full"
                            onChange={(e) =>
                              run(() =>
                                controlOverrideAgent(a.id, {
                                  mode_override: ov.mode_override,
                                  confidence_override: Number(e.target.value),
                                  force_outcome: ov.force_outcome,
                                }),
                              )
                            }
                          />
                          <Badge variant="secondary" className="mt-1">
                            would: {previewRoutingDecision(conf)}
                          </Badge>
                        </label>
                        <select
                          className="rounded border bg-background px-2 py-1 text-sm"
                          value={ov.force_outcome ?? ""}
                          onChange={(e) =>
                            run(() =>
                              controlOverrideAgent(a.id, {
                                mode_override: ov.mode_override,
                                confidence_override: ov.confidence_override,
                                force_outcome: e.target.value || undefined,
                              }),
                            )
                          }
                        >
                          <option value="">No force outcome</option>
                          <option value="success">success</option>
                          <option value="failure">failure</option>
                          <option value="approval">approval</option>
                        </select>
                      </div>
                    );
                  })}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="llm" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>LLM</CardTitle>
                  {llmSummary && (
                    <CardDescription>
                      Spend: ${llmSummary.totalCostUsd.toFixed(2)} · {llmSummary.totalCalls}{" "}
                      calls
                    </CardDescription>
                  )}
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      variant={state.llm.mode === "mock" ? "default" : "outline"}
                      size="sm"
                      disabled={busy}
                      onClick={() => run(() => controlUseRealLlm(false))}
                    >
                      Mock
                    </Button>
                    <Button
                      type="button"
                      variant={state.llm.mode === "real" ? "default" : "outline"}
                      size="sm"
                      disabled={busy}
                      onClick={() => run(() => controlUseRealLlm(true))}
                    >
                      Real
                    </Button>
                  </div>
                  <textarea
                    className="min-h-[80px] w-full rounded-md border bg-background p-2 text-sm"
                    value={nextLlmText}
                    onChange={(e) => setNextLlmText(e.target.value)}
                  />
                  <label className="block text-sm">
                    Latency: {state.llm.latency_ms ?? 400}ms
                    <input
                      type="range"
                      min={0}
                      max={5000}
                      step={50}
                      value={state.llm.latency_ms ?? 400}
                      className="mt-1 w-full"
                      onChange={(e) =>
                        run(() =>
                          controlPinLlmResponse({
                            text: nextLlmText,
                            latency_ms: Number(e.target.value),
                          }),
                        )
                      }
                    />
                  </label>
                  <Button
                    type="button"
                    disabled={busy}
                    onClick={() =>
                      run(() =>
                        controlPinLlmResponse({
                          text: nextLlmText,
                          latency_ms: state.llm.latency_ms ?? 400,
                        }),
                      )
                    }
                  >
                    Pin next response
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    disabled={busy}
                    onClick={() => run(controlInjectCostSpike)}
                  >
                    Inject cost spike ($12.40)
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="rbac" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>RBAC</CardTitle>
                  <CardDescription>
                    Log in as another demo role (sign out and use credentials below)
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  <p className="text-sm">
                    Current: <strong>{user?.email}</strong> ({user?.role})
                  </p>
                  {IMPERSONATE_ROLES.map((r) => (
                    <Button
                      key={r.role}
                      type="button"
                      variant="outline"
                      className="w-full justify-start"
                      disabled={busy}
                      onClick={async () => {
                        await run(() => controlImpersonate(r.role));
                        alert(
                          `Impersonation recorded. Sign out and log in as ${r.user} / ${r.password}`,
                        );
                      }}
                    >
                      Login as {r.role.replace("_", " ")}
                    </Button>
                  ))}
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={() => navigator.clipboard.writeText(MFA_SECRET)}
                  >
                    Copy MFA seed ({MFA_SECRET})
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="branding" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Branding</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <label className="block text-sm">
                    Client name
                    <Input
                      className="mt-1"
                      value={state.branding.client_name ?? ""}
                      onChange={(e) =>
                        setState({
                          ...state,
                          branding: { ...state.branding, client_name: e.target.value },
                        })
                      }
                      onBlur={() => run(() => controlSetBranding(state.branding))}
                    />
                  </label>
                  <label className="block text-sm">
                    Theme preset
                    <select
                      className="mt-1 w-full rounded border bg-background px-2 py-2"
                      value={state.branding.theme_preset ?? "enterprise-blue"}
                      onChange={(e) =>
                        run(() =>
                          controlSetBranding({
                            ...state.branding,
                            theme_preset: e.target.value,
                          }),
                        )
                      }
                    >
                      <option value="enterprise-blue">enterprise-blue</option>
                      <option value="healthcare-teal">healthcare-teal</option>
                      <option value="finance-navy">finance-navy</option>
                    </select>
                  </label>
                  <label className="flex items-center gap-2 text-sm">
                    <input
                      type="checkbox"
                      checked={state.branding.hide_banner ?? false}
                      onChange={(e) =>
                        run(() =>
                          controlSetBranding({
                            ...state.branding,
                            hide_banner: e.target.checked,
                          }),
                        )
                      }
                    />
                    Hide demo banner (screen sharing)
                  </label>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="gates" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Feature gates</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  {FEATURE_GATE_MODULES.map((m) => (
                    <label
                      key={m.id}
                      className="flex items-center justify-between rounded border px-3 py-2"
                    >
                      <span className="text-sm">{m.name}</span>
                      <input
                        type="checkbox"
                        checked={state.feature_gates[m.id] ?? false}
                        onChange={(e) =>
                          run(() =>
                            controlSetFeatureGates({
                              ...state.feature_gates,
                              [m.id]: e.target.checked,
                            }),
                          )
                        }
                      />
                    </label>
                  ))}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="audit" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Audit</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  {state.audit.tamper_injected && (
                    <Badge variant="danger">Tamper injected</Badge>
                  )}
                  <Button
                    type="button"
                    variant="outline"
                    className="border-red-500/50 text-red-400 hover:bg-red-500/10"
                    disabled={busy}
                    onClick={() => run(controlInjectAuditTamper)}
                  >
                    Inject tamper (auto-reverts ~60s)
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={async () => {
                      try {
                        const r = await verifyAuditChain();
                        setAuditResult(
                          r.valid
                            ? `Valid (${r.entries_checked} entries)`
                            : r.message,
                        );
                      } catch (e) {
                        setAuditResult(e instanceof Error ? e.message : "Verify failed");
                      }
                    }}
                  >
                    Verify chain
                  </Button>
                  {auditResult && <p className="text-sm">{auditResult}</p>}
                  <Button type="button" variant="outline" asChild>
                    <Link href="/audit">Open audit logs</Link>
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="time" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Time offset</CardTitle>
                  <CardDescription>Shift platform &quot;now&quot; for fresh-looking data</CardDescription>
                </CardHeader>
                <CardContent>
                  <label className="block text-sm">
                    {(state.time.offset_seconds ?? 0) / 86400} days
                    <input
                      type="range"
                      min={-7}
                      max={1}
                      step={0.25}
                      value={(state.time.offset_seconds ?? 0) / 86400}
                      className="mt-2 w-full"
                      onChange={(e) =>
                        run(() =>
                          controlSetTimeOffset(Math.round(Number(e.target.value) * 86400)),
                        )
                      }
                    />
                  </label>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="reset" className="mt-0">
              <Card>
                <CardHeader>
                  <CardTitle>Reset</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    {["all", "audit", "kg", "llm", "approvals", "agents", "connectors"].map(
                      (s) => (
                        <label key={s} className="flex items-center gap-2 text-sm">
                          <input
                            type="radio"
                            name="reset-scope"
                            checked={resetScope === s}
                            onChange={() => setResetScope(s)}
                          />
                          {s}
                        </label>
                      ),
                    )}
                  </div>
                  {!confirmReset ? (
                    <Button
                      type="button"
                      variant="outline"
                      className="border-red-500/50 text-red-400"
                      onClick={() => setConfirmReset(true)}
                    >
                      Reset {resetScope}
                    </Button>
                  ) : (
                    <div className="flex gap-2">
                      <Button
                        type="button"
                        variant="outline"
                        className="border-red-500/50 text-red-400"
                        disabled={busy}
                        onClick={() =>
                          run(async () => {
                            if (resetScope === "all") {
                              await resetDemo();
                            } else {
                              await controlResetScope(resetScope);
                            }
                            setConfirmReset(false);
                            return state!;
                          })
                        }
                      >
                        Confirm reset
                      </Button>
                      <Button type="button" variant="outline" onClick={() => setConfirmReset(false)}>
                        Cancel
                      </Button>
                    </div>
                  )}
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    disabled={busy}
                    onClick={() => run(() => controlResetScope("all"))}
                  >
                    <RefreshCw className="mr-1 h-3 w-3" />
                    Reset console state only
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        )}
      </main>
    </div>
  );
}
