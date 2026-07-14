import type { UserRole } from "@aiops/shared-types";

const USERS_KEY = "aiops_users";
const ORG_KEY = "aiops_org";
const SETUP_KEY = "aiops_setup_complete";

export interface PlatformUser {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  status: "active" | "inactive" | "invited";
  lastLogin?: string;
  mfaEnabled: boolean;
  teams: string[];
}

export interface PlatformTeam {
  id: string;
  name: string;
  memberCount: number;
  services: string[];
}

export interface OrgProfile {
  name: string;
  logoUrl?: string;
  planTier: string;
  timezone: string;
  language: string;
  orgUnits: Array<{ id: string; name: string; parentId?: string }>;
  teams: PlatformTeam[];
}

const DEFAULT_USERS: PlatformUser[] = [
  {
    id: "u-1",
    name: "Alex Chen",
    email: "alex.chen@example.com",
    role: "super_admin",
    status: "active",
    lastLogin: new Date(Date.now() - 3600000).toISOString(),
    mfaEnabled: true,
    teams: ["platform"],
  },
  {
    id: "u-2",
    name: "Jordan Lee",
    email: "jordan.lee@example.com",
    role: "admin",
    status: "active",
    lastLogin: new Date(Date.now() - 86400000).toISOString(),
    mfaEnabled: true,
    teams: ["sre"],
  },
  {
    id: "u-3",
    name: "Sam Rivera",
    email: "sam.rivera@example.com",
    role: "operator",
    status: "active",
    lastLogin: new Date(Date.now() - 172800000).toISOString(),
    mfaEnabled: false,
    teams: ["sre", "security"],
  },
  {
    id: "u-4",
    name: "Casey Morgan",
    email: "casey.morgan@example.com",
    role: "viewer",
    status: "invited",
    mfaEnabled: false,
    teams: [],
  },
];

const DEFAULT_ORG: OrgProfile = {
  name: "Acme Corp",
  planTier: "Enterprise",
  timezone: "America/New_York",
  language: "en-US",
  orgUnits: [
    { id: "ou-1", name: "Engineering" },
    { id: "ou-2", name: "Platform", parentId: "ou-1" },
    { id: "ou-3", name: "Security", parentId: "ou-1" },
  ],
  teams: [
    { id: "platform", name: "Platform", memberCount: 4, services: ["api-gateway", "auth-service"] },
    { id: "sre", name: "SRE", memberCount: 6, services: ["payment-api", "checkout-worker"] },
    { id: "security", name: "Security", memberCount: 3, services: ["vault", "opa"] },
  ],
};

function readJson<T>(key: string, fallback: T): T {
  if (typeof window === "undefined") return fallback;
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function writeJson<T>(key: string, value: T) {
  if (typeof window === "undefined") return;
  localStorage.setItem(key, JSON.stringify(value));
}

export function isSetupComplete(): boolean {
  return readJson<boolean>(SETUP_KEY, false);
}

export function markSetupComplete() {
  writeJson(SETUP_KEY, true);
}

export function fetchUsers(): PlatformUser[] {
  return readJson(USERS_KEY, DEFAULT_USERS);
}

export function saveUsers(users: PlatformUser[]) {
  writeJson(USERS_KEY, users);
}

export function getUser(id: string): PlatformUser | undefined {
  return fetchUsers().find((u) => u.id === id);
}

export function inviteUser(email: string, role: UserRole, teams: string[]): PlatformUser {
  const users = fetchUsers();
  const user: PlatformUser = {
    id: `u-${Date.now()}`,
    name: email.split("@")[0] ?? email,
    email,
    role,
    status: "invited",
    mfaEnabled: false,
    teams,
  };
  saveUsers([...users, user]);
  return user;
}

export function updateUser(id: string, patch: Partial<PlatformUser>) {
  const users = fetchUsers().map((u) => (u.id === id ? { ...u, ...patch } : u));
  saveUsers(users);
}

export function fetchOrg(): OrgProfile {
  return readJson(ORG_KEY, DEFAULT_ORG);
}

export function saveOrg(org: OrgProfile) {
  writeJson(ORG_KEY, org);
}

export function getTeam(teamId: string): PlatformTeam | undefined {
  return fetchOrg().teams.find((t) => t.id === teamId);
}
