import { getStoredSession } from "@/lib/api";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface DemoControlState {
  scenario: { active: string | null; paused: boolean; current_step: number };
  connectors: Record<
    string,
    {
      force_status?: string;
      latency_ms?: number;
      error_rate?: number;
      mode?: string;
    }
  >;
  agents: Record<
    string,
    {
      mode_override?: string;
      confidence_override?: number;
      force_outcome?: string;
    }
  >;
  llm: {
    mode: string;
    next_canned_response?: string | null;
    latency_ms?: number;
    inject_cost_usd?: number;
    inject_token_count?: number;
  };
  branding: {
    client_name?: string;
    theme_preset?: string;
    hide_banner?: boolean;
    logo_url?: string | null;
  };
  rbac: { impersonate_user?: string | null };
  feature_gates: Record<string, boolean>;
  audit: { tamper_injected?: boolean };
  time: { offset_seconds?: number };
}

async function controlFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const session = getStoredSession();
  const devToken = process.env.NEXT_PUBLIC_DEV_TOKEN;
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init?.headers as Record<string, string>),
  };
  if (session?.token) {
    headers.Authorization = `Bearer ${session.token}`;
    headers["X-Session-ID"] = session.sessionId;
  } else if (devToken) {
    headers.Authorization = `Bearer ${devToken}`;
  }
  const res = await fetch(`${API_URL}${path}`, { ...init, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `API error ${res.status}`);
  }
  return res.json();
}

export function getDemoControlWsUrl(): string {
  const base = API_URL.replace(/^http/, "ws");
  return `${base}/api/v1/demo/control/stream`;
}

export async function fetchDemoControlState(): Promise<DemoControlState> {
  return controlFetch<DemoControlState>("/api/v1/demo/control/state");
}

export async function patchDemoControlState(
  updates: Partial<DemoControlState>,
): Promise<DemoControlState> {
  return controlFetch<DemoControlState>("/api/v1/demo/control/state", {
    method: "PATCH",
    body: JSON.stringify(updates),
  });
}

export async function controlStartScenario(name: string) {
  return controlFetch<DemoControlState>(`/api/v1/demo/control/scenarios/${name}/start`, {
    method: "POST",
  });
}

export async function controlPauseScenario() {
  return controlFetch<DemoControlState>("/api/v1/demo/control/scenarios/pause", {
    method: "POST",
  });
}

export async function controlStepScenario() {
  return controlFetch<DemoControlState>("/api/v1/demo/control/scenarios/step", {
    method: "POST",
  });
}

export async function controlReplayScenario() {
  return controlFetch<DemoControlState>("/api/v1/demo/control/scenarios/replay", {
    method: "POST",
  });
}

export async function controlForceConnectorStatus(
  id: string,
  force_status: string | null,
  latency_ms = 0,
  error_rate = 0,
) {
  return controlFetch<DemoControlState>(
    `/api/v1/demo/control/connectors/${id}/force-status`,
    {
      method: "POST",
      body: JSON.stringify({ force_status, latency_ms, error_rate, mode: "mock" }),
    },
  );
}

export async function controlFlipConnectorMode(id: string, mode: "mock" | "real") {
  return controlFetch<DemoControlState>(`/api/v1/demo/control/connectors/${id}/flip-mode`, {
    method: "POST",
    body: JSON.stringify({ mode, latency_ms: 0, error_rate: 0 }),
  });
}

export async function controlOverrideAgent(
  id: string,
  body: {
    mode_override?: string;
    confidence_override?: number;
    force_outcome?: string;
  },
) {
  return controlFetch<DemoControlState>(`/api/v1/demo/control/agents/${id}/override`, {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export async function controlPinLlmResponse(body: {
  text: string;
  latency_ms?: number;
  cost_usd?: number;
  token_count?: number;
}) {
  return controlFetch<DemoControlState>("/api/v1/demo/control/llm/next-response", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export async function controlInjectCostSpike() {
  return controlFetch<DemoControlState>("/api/v1/demo/control/llm/inject-cost-spike", {
    method: "POST",
  });
}

export async function controlUseRealLlm(enabled: boolean) {
  return controlFetch<DemoControlState>(
    `/api/v1/demo/control/llm/use-real?enabled=${enabled}`,
    { method: "POST" },
  );
}

export async function controlInjectAuditTamper() {
  return controlFetch<DemoControlState>("/api/v1/demo/control/audit/inject-tamper", {
    method: "POST",
  });
}

export async function controlSetFeatureGates(gates: Record<string, boolean>) {
  return controlFetch<DemoControlState>("/api/v1/demo/control/feature-gates", {
    method: "POST",
    body: JSON.stringify(gates),
  });
}

export async function controlImpersonate(role: string) {
  return controlFetch<DemoControlState>("/api/v1/demo/control/rbac/impersonate", {
    method: "POST",
    body: JSON.stringify({ role }),
  });
}

export async function controlSetBranding(branding: DemoControlState["branding"]) {
  return controlFetch<DemoControlState>("/api/v1/demo/control/branding", {
    method: "POST",
    body: JSON.stringify(branding),
  });
}

export async function controlSetTimeOffset(offset_seconds: number) {
  return controlFetch<DemoControlState>(
    `/api/v1/demo/control/time/offset?offset_seconds=${offset_seconds}`,
    { method: "POST" },
  );
}

export async function controlResetScope(scope: string) {
  return controlFetch<DemoControlState>(`/api/v1/demo/control/reset/${scope}`, {
    method: "POST",
  });
}

export async function controlListPresets(): Promise<Record<string, DemoControlState>> {
  return controlFetch<Record<string, DemoControlState>>("/api/v1/demo/control/presets");
}

export async function controlSavePreset(name: string) {
  return controlFetch<Record<string, DemoControlState>>("/api/v1/demo/control/presets", {
    method: "POST",
    body: JSON.stringify({ name }),
  });
}

export async function controlApplyPreset(name: string) {
  return controlFetch<DemoControlState>(`/api/v1/demo/control/presets/${encodeURIComponent(name)}/apply`, {
    method: "POST",
  });
}

export function previewRoutingDecision(confidence: number): string {
  if (confidence < 0.5) return "reject";
  if (confidence < 0.85) return "await_approval";
  if (confidence >= 0.92) return "execute";
  return "recommend";
}

export const SCENARIO_STEPS: Record<string, string[]> = {
  cicd_failure: [
    "Push failing commit fixture",
    "GitHub workflow reports failure",
    "CI/CD agent diagnoses lint error",
    "Recommendation in Advisory mode",
    "Promote to Supervised and approve redeploy",
  ],
  prod_incident: [
    "Prometheus alert fires",
    "Monitoring agent correlates KG",
    "PagerDuty incident opened",
    "Approval to scale deployment",
    "Blast radius shrinks on KG",
  ],
  cost_spike: [
    "AWS spend spike detected (+38%)",
    "Cost agent surfaces rightsizing",
    "Admin reviews recommendation",
    "Approve rightsizing action",
  ],
  security_vuln: [
    "Trivy reports CVE",
    "Security agent opens Jira ticket",
    "Low confidence triggers approval",
    "Operator approves remediation",
  ],
  compliance_audit: [
    "Collect compliance evidence",
    "Verify audit hash chain",
    "Open GDPR DSR",
    "Export evidence PDF",
  ],
};

export const FEATURE_GATE_MODULES = [
  { id: "cicd_agent", name: "CI/CD Agent" },
  { id: "infra_agent", name: "Infrastructure Agent" },
  { id: "monitoring_agent", name: "Monitoring Agent" },
  { id: "security_agent", name: "Security Agent" },
  { id: "cost_agent", name: "Cost Agent" },
  { id: "knowledge_graph", name: "Knowledge Graph" },
  { id: "slack_app", name: "Slack App" },
  { id: "report_engine", name: "Report Engine" },
  { id: "custom_theming", name: "Custom Theming" },
  { id: "sso_saml", name: "SSO / SAML" },
  { id: "compliance_dashboard", name: "Compliance Dashboard" },
  { id: "module_marketplace", name: "Module Marketplace" },
  { id: "air_gapped_mode", name: "Air-Gapped Mode" },
  { id: "fine_tuning", name: "Fine-Tuning Pipeline" },
] as const;
