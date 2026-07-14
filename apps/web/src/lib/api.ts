import type {
  ActivityEvent,
  ActivityReport,
  Agent,
  ApprovalItem,
  AuditEvent,
  KnowledgeGraph,
  LLMInteractionSummary,
} from "@aiops/shared-types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function getStoredSession(): { token: string; sessionId: string } | null {
  if (typeof window === "undefined") return null;
  const token = sessionStorage.getItem("aiops_token");
  const sessionId = sessionStorage.getItem("aiops_session_id");
  if (!token || !sessionId) return null;
  return { token, sessionId };
}

export function storeSession(token: string, sessionId: string, refreshToken?: string) {
  sessionStorage.setItem("aiops_token", token);
  sessionStorage.setItem("aiops_session_id", sessionId);
  if (refreshToken) sessionStorage.setItem("aiops_refresh_token", refreshToken);
}

export function clearSession() {
  sessionStorage.removeItem("aiops_token");
  sessionStorage.removeItem("aiops_session_id");
  sessionStorage.removeItem("aiops_refresh_token");
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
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

export async function login(username: string, password: string) {
  const res = await fetch(`${API_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) throw new Error("Login failed");
  return res.json() as Promise<{
    access_token: string;
    refresh_token?: string;
    session_id: string;
    expires_in: number;
    mfa_required?: boolean;
  }>;
}

export async function verifyMfa(tempToken: string, code: string, sessionId: string) {
  const res = await fetch(`${API_URL}/api/v1/auth/mfa/verify`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${tempToken}`,
      "X-Session-ID": sessionId,
    },
    body: JSON.stringify({ code }),
  });
  if (!res.ok) throw new Error("Invalid MFA code");
  return res.json() as Promise<{
    access_token: string;
    refresh_token?: string;
    session_id: string;
    expires_in: number;
  }>;
}

export async function requestPasswordReset(email: string) {
  const res = await fetch(`${API_URL}/api/v1/auth/forgot-password`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email }),
  });
  if (!res.ok) throw new Error("Failed to send reset email");
  return res.json() as Promise<{ message: string }>;
}

export async function fetchCurrentUser() {
  return apiFetch<{
    sub: string;
    email?: string;
    name?: string;
    roles: string[];
  }>("/api/v1/auth/me");
}

export async function fetchAgent(agentId: string) {
  const a = await apiFetch<{
    id: string;
    name: string;
    agent_type: string;
    mode: string;
    status: string;
    environment: string;
    config: Record<string, unknown>;
    connector_ids?: string[];
  }>(`/api/v1/agents/${agentId}`);
  return {
    id: a.id,
    name: a.name,
    agentType: a.agent_type,
    mode: a.mode as Agent["mode"],
    status: a.status as Agent["status"],
    environment: a.environment,
    config: a.config,
    connectorIds: a.connector_ids,
  } satisfies Agent;
}

export async function fetchAgentTasks(agentId: string) {
  const data = await apiFetch<
    Array<{
      id: string;
      agent_id: string;
      status: string;
      mode: string;
      input: Record<string, unknown>;
      result?: Record<string, unknown>;
      recommendation?: Record<string, unknown>;
      confidence_score?: number;
      requires_approval: boolean;
      error?: string;
    }>
  >(`/api/v1/agents/${agentId}/tasks`);
  return data.map((t) => ({
    id: t.id,
    agentId: t.agent_id,
    status: t.status,
    mode: t.mode,
    input: t.input,
    result: t.result,
    recommendation: t.recommendation,
    confidenceScore: t.confidence_score,
    requiresApproval: t.requires_approval,
    error: t.error,
  }));
}

export async function startAgent(agentId: string) {
  const a = await apiFetch<{
    id: string;
    name: string;
    agent_type: string;
    mode: string;
    status: string;
    environment: string;
    config: Record<string, unknown>;
  }>(`/api/v1/agents/${agentId}/start`, { method: "POST" });
  return {
    id: a.id,
    name: a.name,
    agentType: a.agent_type,
    mode: a.mode as Agent["mode"],
    status: a.status as Agent["status"],
    environment: a.environment,
    config: a.config,
  } satisfies Agent;
}

export async function stopAgent(agentId: string) {
  const a = await apiFetch<{
    id: string;
    name: string;
    agent_type: string;
    mode: string;
    status: string;
    environment: string;
    config: Record<string, unknown>;
  }>(`/api/v1/agents/${agentId}/stop`, { method: "POST" });
  return {
    id: a.id,
    name: a.name,
    agentType: a.agent_type,
    mode: a.mode as Agent["mode"],
    status: a.status as Agent["status"],
    environment: a.environment,
    config: a.config,
  } satisfies Agent;
}

export async function updateAgent(
  agentId: string,
  body: {
    mode?: string;
    config?: Record<string, unknown>;
    environment?: string;
  },
) {
  const a = await apiFetch<{
    id: string;
    name: string;
    agent_type: string;
    mode: string;
    status: string;
    environment: string;
    config: Record<string, unknown>;
    connector_ids?: string[];
  }>(`/api/v1/agents/${agentId}`, {
    method: "PATCH",
    body: JSON.stringify(body),
  });
  return {
    id: a.id,
    name: a.name,
    agentType: a.agent_type,
    mode: a.mode as Agent["mode"],
    status: a.status as Agent["status"],
    environment: a.environment,
    config: a.config,
    connectorIds: a.connector_ids,
  } satisfies Agent;
}

export async function promoteAgent(agentId: string, force = false) {
  const a = await apiFetch<{
    id: string;
    name: string;
    agent_type: string;
    mode: string;
    status: string;
    environment: string;
    config: Record<string, unknown>;
  }>(`/api/v1/agents/${agentId}/promote?force=${force}`, { method: "POST" });
  return {
    id: a.id,
    name: a.name,
    agentType: a.agent_type,
    mode: a.mode as Agent["mode"],
    status: a.status as Agent["status"],
    environment: a.environment,
    config: a.config,
  } satisfies Agent;
}

export async function fetchConnectors() {
  const data = await apiFetch<
    Array<{
      id: string;
      name: string;
      connector_type: string;
      enabled: boolean;
      config: Record<string, unknown>;
      last_health_status?: string;
    }>
  >("/api/v1/connectors");
  return data.map((c) => ({
    id: c.id,
    name: c.name,
    connectorType: c.connector_type,
    enabled: c.enabled,
    config: c.config,
    lastHealthStatus: c.last_health_status,
  }));
}

export async function fetchConnectorTypes() {
  const data = await apiFetch<{ types: string[] }>("/api/v1/connectors/types");
  return data.types;
}

export async function fetchConnector(id: string) {
  const c = await apiFetch<{
    id: string;
    name: string;
    connector_type: string;
    enabled: boolean;
    config: Record<string, unknown>;
    last_health_status?: string;
  }>(`/api/v1/connectors/${id}`);
  return {
    id: c.id,
    name: c.name,
    connectorType: c.connector_type,
    enabled: c.enabled,
    config: c.config,
    lastHealthStatus: c.last_health_status,
  };
}

export async function createConnector(body: {
  name: string;
  connector_type: string;
  config: Record<string, unknown>;
  credentials?: Record<string, string>;
}) {
  return apiFetch("/api/v1/connectors", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export async function testConnector(id: string) {
  return apiFetch<{ status: string; message?: string }>(`/api/v1/connectors/${id}/test`, {
    method: "POST",
  });
}

export async function fetchLlmInteractions(limit = 50) {
  const data = await apiFetch<
    Array<{
      id: string;
      timestamp: string;
      agent_id: string | null;
      model: string;
      provider: string;
      prompt_tokens: number;
      completion_tokens: number;
      total_tokens: number;
      cost_usd: number;
      latency_ms: number;
      status: string;
    }>
  >(`/api/v1/llm/interactions?limit=${limit}`);
  return data;
}

export async function verifyAuditChain(limit = 100) {
  return apiFetch<{ valid: boolean; message: string; entries_checked: number }>(
    `/api/v1/audit/verify?limit=${limit}`,
  );
}

export async function fetchActivityEvent(eventId: string) {
  const e = await apiFetch<{
    id: string;
    timestamp: string;
    event_type: string;
    severity: string;
    title: string;
    description?: string;
    actor_type: string;
    actor_id: string;
    resource_type?: string;
    resource_id?: string;
    agent_id?: string;
    metadata: Record<string, unknown>;
  }>(`/api/v1/activity/${eventId}`);
  return {
    id: e.id,
    timestamp: e.timestamp,
    eventType: e.event_type,
    severity: e.severity as ActivityEvent["severity"],
    title: e.title,
    description: e.description,
    actorType: e.actor_type as ActivityEvent["actorType"],
    actorId: e.actor_id,
    resourceType: e.resource_type,
    resourceId: e.resource_id,
    agentId: e.agent_id,
    metadata: e.metadata,
  } satisfies ActivityEvent;
}

export async function logPromptInspectorAccess() {
  try {
    await apiFetch("/api/v1/llm/prompts/access", { method: "POST" });
  } catch {
    /* audit endpoint may not exist yet */
  }
}

export async function fetchAgents(): Promise<Agent[]> {
  const data = await apiFetch<
    Array<{
      id: string;
      name: string;
      agent_type: string;
      mode: string;
      status: string;
      environment: string;
      config: Record<string, unknown>;
    }>
  >("/api/v1/agents");
  return data.map((a) => ({
    id: a.id,
    name: a.name,
    agentType: a.agent_type,
    mode: a.mode as Agent["mode"],
    status: a.status as Agent["status"],
    environment: a.environment,
    config: a.config,
  }));
}

export async function fetchActivity(limit = 50): Promise<ActivityEvent[]> {
  const data = await apiFetch<
    Array<{
      id: string;
      timestamp: string;
      event_type: string;
      severity: string;
      title: string;
      description?: string;
      actor_type: string;
      actor_id: string;
      metadata: Record<string, unknown>;
    }>
  >(`/api/v1/activity?limit=${limit}`);
  return data.map((e) => ({
    id: e.id,
    timestamp: e.timestamp,
    eventType: e.event_type,
    severity: e.severity as ActivityEvent["severity"],
    title: e.title,
    description: e.description,
    actorType: e.actor_type as ActivityEvent["actorType"],
    actorId: e.actor_id,
    metadata: e.metadata,
  }));
}

export async function fetchApprovals(): Promise<ApprovalItem[]> {
  const data = await apiFetch<
    Array<{
      id: string;
      agent_id: string;
      agent_name?: string;
      agent_type?: string;
      status: string;
      confidence_score?: number;
      risk_level?: string;
      recommendation?: Record<string, unknown>;
      input: Record<string, unknown>;
      created_at?: string;
    }>
  >("/api/v1/approvals");
  return data.map((a) => ({
    id: a.id,
    agentId: a.agent_id,
    agentName: a.agent_name,
    agentType: a.agent_type,
    status: a.status,
    confidenceScore: a.confidence_score,
    riskLevel: a.risk_level,
    recommendation: a.recommendation,
    input: a.input,
    createdAt: a.created_at,
  }));
}

export async function approveTask(taskId: string) {
  return apiFetch(`/api/v1/approvals/${taskId}/approve`, { method: "POST" });
}

export async function rejectTask(taskId: string, reason?: string) {
  return apiFetch(`/api/v1/approvals/${taskId}/reject`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  });
}

export async function fetchAuditEvents(limit = 50): Promise<AuditEvent[]> {
  const data = await apiFetch<
    Array<{
      id: string;
      timestamp: string;
      actor_type: string;
      actor_id: string;
      action: string;
      resource_type: string;
      resource_id: string;
      outcome: string;
      metadata: Record<string, unknown>;
      confidence_score?: number;
      hash_chain: string;
      sequence_number: number;
    }>
  >(`/api/v1/audit/events?limit=${limit}`);
  return data.map((e) => ({
    id: e.id,
    timestamp: e.timestamp,
    actorType: e.actor_type as AuditEvent["actorType"],
    actorId: e.actor_id,
    action: e.action,
    resourceType: e.resource_type,
    resourceId: e.resource_id,
    outcome: e.outcome as AuditEvent["outcome"],
    metadata: e.metadata,
    confidenceScore: e.confidence_score,
    hashChain: e.hash_chain,
    sequenceNumber: e.sequence_number,
  }));
}

export async function fetchLlmSummary(): Promise<LLMInteractionSummary> {
  const data = await apiFetch<{
    total_calls: number;
    total_tokens: number;
    total_cost_usd: number;
    avg_latency_ms: number;
  }>("/api/v1/llm/summary");
  return {
    totalCalls: data.total_calls,
    totalTokens: data.total_tokens,
    totalCostUsd: data.total_cost_usd,
    avgLatencyMs: data.avg_latency_ms,
  };
}

export async function fetchHealth() {
  const res = await fetch(`${API_URL}/health`);
  if (!res.ok) return null;
  return res.json();
}

export interface PlatformInfo {
  demo: boolean;
  mock_connectors?: boolean;
  mock_llm?: boolean;
  version: string;
  tenant_id?: string | null;
  env?: string;
  branding?: { client_name?: string; hide_banner?: boolean };
}

export async function fetchInfo(): Promise<PlatformInfo> {
  const res = await fetch(`${API_URL}/api/v1/info`);
  if (!res.ok) return { demo: false, version: "v1" };
  return res.json();
}

export async function fetchDemoTenant() {
  return apiFetch<{ tenant_id: string | null }>("/api/v1/demo/tenant");
}

export async function startDemoScenario(name: string) {
  return apiFetch(`/api/v1/demo/scenarios/${name}/start`, { method: "POST" });
}

export async function resetDemo() {
  return apiFetch<{ message: string }>("/api/v1/demo/reset", { method: "POST" });
}

export async function fetchKnowledgeGraph(environment?: string): Promise<KnowledgeGraph> {
  const query = environment ? `?environment=${encodeURIComponent(environment)}` : "";
  const data = await apiFetch<{
    nodes: Array<{ id: string; label: string; type: string; properties: Record<string, unknown> }>;
    edges: Array<{
      id: string;
      source: string;
      target: string;
      type: string;
      properties: Record<string, unknown>;
    }>;
    stats: Record<string, number>;
  }>(`/api/v1/knowledge-graph${query}`);
  return {
    nodes: data.nodes.map((n) => ({
      id: n.id,
      label: n.label,
      type: n.type,
      properties: n.properties,
    })),
    edges: data.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      type: e.type,
      properties: e.properties,
    })),
    stats: data.stats,
  };
}

export async function seedKnowledgeGraph(environment = "staging"): Promise<KnowledgeGraph> {
  const data = await apiFetch<{
    nodes: Array<{ id: string; label: string; type: string; properties: Record<string, unknown> }>;
    edges: Array<{
      id: string;
      source: string;
      target: string;
      type: string;
      properties: Record<string, unknown>;
    }>;
    stats: Record<string, number>;
  }>(`/api/v1/knowledge-graph/seed?environment=${encodeURIComponent(environment)}`, {
    method: "POST",
  });
  return {
    nodes: data.nodes.map((n) => ({
      id: n.id,
      label: n.label,
      type: n.type,
      properties: n.properties,
    })),
    edges: data.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      type: e.type,
      properties: e.properties,
    })),
    stats: data.stats,
  };
}

export interface ComplianceDashboard {
  overallScore: number;
  frameworks: Record<string, number>;
  evidenceCollected: number;
  evidenceTotal: number;
  pendingDsrCount: number;
  residency: Record<string, unknown>;
  sodEnabled: boolean;
  promptSanitizerEnabled: boolean;
}

export interface DSRRequest {
  id: string;
  subjectEmail: string;
  requestType: string;
  status: string;
}

export async function fetchComplianceDashboard(): Promise<ComplianceDashboard> {
  const data = await apiFetch<{
    overall_score: number;
    frameworks: Record<string, number>;
    evidence_collected: number;
    evidence_total: number;
    pending_dsr_count: number;
    residency: Record<string, unknown>;
    sod_enabled: boolean;
    prompt_sanitizer_enabled: boolean;
  }>("/api/v1/compliance/dashboard");
  return {
    overallScore: data.overall_score,
    frameworks: data.frameworks,
    evidenceCollected: data.evidence_collected,
    evidenceTotal: data.evidence_total,
    pendingDsrCount: data.pending_dsr_count,
    residency: data.residency,
    sodEnabled: data.sod_enabled,
    promptSanitizerEnabled: data.prompt_sanitizer_enabled,
  };
}

export async function fetchDSRRequests(): Promise<DSRRequest[]> {
  const data = await apiFetch<
    Array<{
      id: string;
      subject_email: string;
      request_type: string;
      status: string;
    }>
  >("/api/v1/compliance/dsr");
  return data.map((r) => ({
    id: r.id,
    subjectEmail: r.subject_email,
    requestType: r.request_type,
    status: r.status,
  }));
}

export async function createDSR(subjectEmail: string, requestType: string) {
  return apiFetch("/api/v1/compliance/dsr", {
    method: "POST",
    body: JSON.stringify({ subject_email: subjectEmail, request_type: requestType }),
  });
}

export async function collectComplianceEvidence() {
  return apiFetch("/api/v1/compliance/evidence/collect", { method: "POST" });
}

export interface EvidenceItem {
  id: string;
  type: string;
  source: string;
  status: string;
  summary: string;
  collectedAt?: string;
}

export async function fetchComplianceEvidence(): Promise<EvidenceItem[]> {
  const data = await apiFetch<{
    items: Array<{
      id: string;
      evidence_type: string;
      source: string;
      status: string;
      summary: string;
      collected_at?: string;
    }>;
  }>("/api/v1/compliance/evidence");
  return data.items.map((i) => ({
    id: i.id,
    type: i.evidence_type,
    source: i.source,
    status: i.status,
    summary: i.summary,
    collectedAt: i.collected_at,
  }));
}

export async function exportComplianceEvidence() {
  return apiFetch<{
    format: string;
    item_count: number;
    download_uri: string;
  }>("/api/v1/compliance/evidence/export", { method: "POST" });
}

export async function processDSR(requestId: string) {
  return apiFetch(`/api/v1/compliance/dsr/${requestId}/process`, { method: "POST" });
}

export async function fetchResidency() {
  return apiFetch<Record<string, unknown>>("/api/v1/compliance/residency");
}

export async function updateResidency(updates: Record<string, unknown>) {
  return apiFetch("/api/v1/compliance/residency", {
    method: "PUT",
    body: JSON.stringify(updates),
  });
}

export interface AccessReviewReport {
  id: string;
  generatedAt: string;
  period: string;
  totalUsers: number;
  stalePermissions: number;
  status: string;
}

export async function generateAccessReview(): Promise<AccessReviewReport> {
  const { fetchUsers } = await import("./platform-store");
  const now = new Date().toISOString();
  return {
    id: `ar-${Date.now()}`,
    generatedAt: now,
    period: "Q2 2026",
    totalUsers: fetchUsers().length,
    stalePermissions: 2,
    status: "completed",
  };
}

export type { PlatformUser, PlatformTeam, OrgProfile } from "./platform-store";
export {
  fetchUsers,
  getUser,
  inviteUser,
  updateUser,
  fetchOrg,
  saveOrg,
  getTeam,
  isSetupComplete,
  markSetupComplete,
} from "./platform-store";

export async function fetchEnterpriseTheme() {
  return apiFetch<{ theme: Record<string, unknown> }>("/api/v1/enterprise/theme");
}

export async function fetchEnterpriseModules() {
  const data = await apiFetch<{
    modules: Array<{ id: string; name: string; enabled: boolean }>;
  }>("/api/v1/enterprise/modules");
  return data.modules;
}

export async function fetchRetentionPolicies() {
  const data = await apiFetch<{
    policies: Array<{ category: string; retention_days: number }>;
  }>("/api/v1/compliance/retention");
  return data.policies;
}

export async function fetchAgentActivityReport(periodDays = 7): Promise<ActivityReport> {
  const data = await apiFetch<{
    generated_at: string;
    period_days: number;
    total_tasks: number;
    total_agents: number;
    agents: Array<{
      agent_id: string;
      agent_name: string;
      agent_type: string;
      mode: string;
      environment: string;
      total_tasks: number;
      completed_tasks: number;
      pending_approval_tasks: number;
      rejected_tasks: number;
      avg_confidence?: number;
    }>;
    event_counts_by_type: Record<string, number>;
  }>(`/api/v1/reports/agent-activity?period_days=${periodDays}`);
  return {
    generatedAt: data.generated_at,
    periodDays: data.period_days,
    totalTasks: data.total_tasks,
    totalAgents: data.total_agents,
    agents: data.agents.map((a) => ({
      agentId: a.agent_id,
      agentName: a.agent_name,
      agentType: a.agent_type,
      mode: a.mode,
      environment: a.environment,
      totalTasks: a.total_tasks,
      completedTasks: a.completed_tasks,
      pendingApprovalTasks: a.pending_approval_tasks,
      rejectedTasks: a.rejected_tasks,
      avgConfidence: a.avg_confidence,
    })),
    eventCountsByType: data.event_counts_by_type,
  };
}

export interface EUAIActDashboard {
  riskClassifications: Array<{
    id: string;
    agentId: string;
    environment: string;
    riskLevel: string;
    annexIiiCategory?: string | null;
    justification: string;
  }>;
  friaOpenCount: number;
  friaCompletedCount: number;
  literacyCompletionPct: number;
  killSwitchActive: boolean;
  activeKillSwitches: Array<{ id: string; scope: string; reason: string }>;
  recentOversightInterventions: Array<{
    id: string;
    action: string;
    actorId: string;
    timestamp: string;
  }>;
  recentTransparencyDisclosures: number;
}

export async function fetchEUAIActDashboard(): Promise<EUAIActDashboard> {
  const data = await apiFetch<{
    risk_classifications: Array<{
      id: string;
      agent_id: string;
      environment: string;
      risk_level: string;
      annex_iii_category?: string | null;
      justification: string;
    }>;
    fria_open_count: number;
    fria_completed_count: number;
    literacy_completion_pct: number;
    kill_switch_active: boolean;
    active_kill_switches: Array<{ id: string; scope: string; reason: string }>;
    recent_oversight_interventions: Array<{
      id: string;
      action: string;
      actor_id: string;
      timestamp: string;
    }>;
    recent_transparency_disclosures: number;
  }>("/api/v1/eu-ai-act/dashboard");
  return {
    riskClassifications: data.risk_classifications.map((r) => ({
      id: r.id,
      agentId: r.agent_id,
      environment: r.environment,
      riskLevel: r.risk_level,
      annexIiiCategory: r.annex_iii_category,
      justification: r.justification,
    })),
    friaOpenCount: data.fria_open_count,
    friaCompletedCount: data.fria_completed_count,
    literacyCompletionPct: data.literacy_completion_pct,
    killSwitchActive: data.kill_switch_active,
    activeKillSwitches: data.active_kill_switches.map((s) => ({
      id: s.id,
      scope: s.scope,
      reason: s.reason,
    })),
    recentOversightInterventions: data.recent_oversight_interventions.map((e) => ({
      id: e.id,
      action: e.action,
      actorId: e.actor_id,
      timestamp: e.timestamp,
    })),
    recentTransparencyDisclosures: data.recent_transparency_disclosures,
  };
}

export async function activateKillSwitch(scope: string, reason: string, target?: string) {
  return apiFetch("/api/v1/eu-ai-act/safety/kill", {
    method: "POST",
    body: JSON.stringify({ scope, target, reason }),
  });
}

export async function releaseKillSwitch(switchId: string) {
  return apiFetch(`/api/v1/eu-ai-act/safety/release/${switchId}`, { method: "POST" });
}

export async function recordLiteracyCompletion(userId: string, score?: number) {
  return apiFetch("/api/v1/compliance/training/completions", {
    method: "POST",
    body: JSON.stringify({ user_id: userId, score }),
  });
}

export async function checkTransparency(channel = "web") {
  return apiFetch<{
    should_disclose: boolean;
    disclosure_text?: string;
    disclosed: boolean;
  }>(`/api/v1/eu-ai-act/transparency/check?channel=${channel}`, { method: "POST" });
}
