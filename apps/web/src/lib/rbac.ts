import type { UserRole } from "@aiops/shared-types";

const ROLE_RANK: Record<UserRole, number> = {
  viewer: 0,
  operator: 1,
  admin: 2,
  super_admin: 3,
};

export function normalizeRole(roles: string[]): UserRole {
  if (roles.includes("super_admin")) return "super_admin";
  if (roles.includes("admin")) return "admin";
  if (roles.includes("operator")) return "operator";
  return "viewer";
}

export function hasRole(userRole: UserRole, required: UserRole): boolean {
  return ROLE_RANK[userRole] >= ROLE_RANK[required];
}

export function canApprove(role: UserRole): boolean {
  return hasRole(role, "operator");
}

export function canConfigureAgents(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canManageConnectors(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canViewConnectors(role: UserRole): boolean {
  return hasRole(role, "operator");
}

export function canExportAudit(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canViewPromptInspector(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canScheduleReports(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canViewCompliance(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canManageCompliance(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canGenerateAccessReview(role: UserRole): boolean {
  return role === "super_admin";
}

export function canViewSettings(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canEditSettingsGeneral(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canEditSettingsSecurity(role: UserRole): boolean {
  return role === "super_admin";
}

export function canReadSettingsSecurity(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canEditFeatureGates(role: UserRole): boolean {
  return role === "super_admin";
}

export function canEditRetention(role: UserRole): boolean {
  return role === "super_admin";
}

export function canEditResidency(role: UserRole): boolean {
  return role === "super_admin";
}

export function canViewUsers(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canInviteUsers(role: UserRole): boolean {
  return role === "super_admin";
}

export function canChangeUserRoles(role: UserRole): boolean {
  return role === "super_admin";
}

export function canDeactivateUsers(role: UserRole): boolean {
  return role === "super_admin";
}

export function canForceLogout(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canViewOrganization(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function canEditOrganization(role: UserRole): boolean {
  return role === "super_admin";
}

export function canManageTeams(role: UserRole): boolean {
  return hasRole(role, "admin");
}

export function roleLabel(role: UserRole): string {
  return role.replace("_", " ");
}

export function requiredRoleMessage(required: UserRole): string {
  return `${roleLabel(required)} role required`;
}

export interface NavItem {
  href: string;
  label: string;
  icon: string;
  minRole?: UserRole;
  badge?: number;
}

export const SIDEBAR_NAV: NavItem[] = [
  { href: "/dashboard", label: "Dashboard", icon: "layout-dashboard" },
  { href: "/agents", label: "Agents", icon: "bot" },
  { href: "/approvals", label: "Approval Queue", icon: "check-circle" },
  { href: "/activity", label: "Activity Feed", icon: "activity" },
  { href: "/connectors", label: "Connectors", icon: "plug", minRole: "operator" },
  { href: "/knowledge-graph", label: "Knowledge Graph", icon: "share-2" },
  { href: "/reports", label: "Reports", icon: "file-text" },
  { href: "/llm", label: "LLM Observability", icon: "brain" },
  { href: "/audit", label: "Audit Logs", icon: "shield" },
  { href: "/compliance", label: "Compliance", icon: "scale", minRole: "admin" },
  { href: "/demo", label: "Demo Scenarios", icon: "zap", minRole: "operator" },
  { href: "/demo/console", label: "Demo Console", icon: "terminal", minRole: "super_admin" },
  { href: "/settings", label: "Platform Settings", icon: "settings", minRole: "admin" },
];

export interface NavVisibility {
  item: NavItem;
  visible: boolean;
  locked: boolean;
}

export function getNavVisibility(items: NavItem[], role: UserRole): NavVisibility[] {
  return items.map((item) => {
    if (!item.minRole) return { item, visible: true, locked: false };
    const allowed = hasRole(role, item.minRole);
    return { item, visible: allowed, locked: !allowed };
  });
}

export function filterNavByRole(items: NavItem[], role: UserRole): NavItem[] {
  return items.filter((item) => !item.minRole || hasRole(role, item.minRole));
}

/** Route patterns and minimum roles for route guards */
export const ROUTE_GUARDS: Array<{ pattern: RegExp; minRole: UserRole }> = [
  { pattern: /^\/compliance/, minRole: "admin" },
  { pattern: /^\/settings/, minRole: "admin" },
  { pattern: /^\/connectors/, minRole: "operator" },
  { pattern: /^\/llm\/prompts/, minRole: "admin" },
];

export function getRouteMinRole(pathname: string): UserRole | null {
  for (const guard of ROUTE_GUARDS) {
    if (guard.pattern.test(pathname)) return guard.minRole;
  }
  return null;
}

export function canAccessRoute(pathname: string, role: UserRole): boolean {
  const required = getRouteMinRole(pathname);
  if (!required) return true;
  return hasRole(role, required);
}

export function canAccessDemoConsole(roles: string[]): boolean {
  return roles.includes("demo_engineer") || roles.includes("super_admin");
}
