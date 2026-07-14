export type UserRole = "super_admin" | "admin" | "operator" | "viewer";

export interface User {
  id: string;
  email: string;
  name: string;
  roles: UserRole[];
}

export interface AuditEvent {
  id: string;
  timestamp: string;
  actorType: "user" | "agent" | "system";
  actorId: string;
  action: string;
  resourceType: string;
  resourceId: string;
  outcome: "success" | "failure" | "denied";
  metadata: Record<string, unknown>;
  confidenceScore?: number;
  hashChain: string;
  sequenceNumber: number;
}

export interface HealthStatus {
  status: "healthy" | "degraded" | "unhealthy";
  service: string;
  checks?: Record<string, string>;
}

export interface ApiInfo {
  service: string;
  version: string;
  api_version: string;
}

export type AgentMode = "advisory" | "supervised" | "autonomous";

export type AgentStatus = "idle" | "running" | "stopped";

export interface Agent {
  id: string;
  name: string;
  agentType: string;
  mode: AgentMode;
  status: AgentStatus;
  environment: string;
  config: Record<string, unknown>;
  connectorIds?: string[];
}

export interface ActivityEvent {
  id: string;
  timestamp: string;
  eventType: string;
  severity: "info" | "warning" | "error" | "critical";
  title: string;
  description?: string;
  actorType: "user" | "agent" | "system";
  actorId: string;
  resourceType?: string;
  resourceId?: string;
  agentId?: string;
  taskId?: string;
  metadata: Record<string, unknown>;
}

export interface Connector {
  id: string;
  name: string;
  connectorType: string;
  enabled: boolean;
  config: Record<string, unknown>;
  lastHealthStatus?: string;
}

export interface LLMInteractionSummary {
  totalCalls: number;
  totalTokens: number;
  totalCostUsd: number;
  avgLatencyMs: number;
}

export interface ApprovalItem {
  id: string;
  agentId: string;
  agentName?: string;
  agentType?: string;
  status: string;
  confidenceScore?: number;
  riskLevel?: string;
  recommendation?: Record<string, unknown>;
  input: Record<string, unknown>;
  createdAt?: string;
}

export interface AgentTask {
  id: string;
  agentId: string;
  status: string;
  mode: string;
  input: Record<string, unknown>;
  result?: Record<string, unknown>;
  recommendation?: Record<string, unknown>;
  confidenceScore?: number;
  requiresApproval: boolean;
  error?: string;
}

export type ConfidenceLevel = "high" | "medium" | "low" | "rejected";

export interface KnowledgeGraphNode {
  id: string;
  label: string;
  type: string;
  properties: Record<string, unknown>;
}

export interface KnowledgeGraphEdge {
  id: string;
  source: string;
  target: string;
  type: string;
  properties: Record<string, unknown>;
}

export interface KnowledgeGraph {
  nodes: KnowledgeGraphNode[];
  edges: KnowledgeGraphEdge[];
  stats: Record<string, number>;
}

export interface AgentActivitySummary {
  agentId: string;
  agentName: string;
  agentType: string;
  mode: string;
  environment: string;
  totalTasks: number;
  completedTasks: number;
  pendingApprovalTasks: number;
  rejectedTasks: number;
  avgConfidence?: number;
}

export interface ActivityReport {
  generatedAt: string;
  periodDays: number;
  totalTasks: number;
  totalAgents: number;
  agents: AgentActivitySummary[];
  eventCountsByType: Record<string, number>;
}
