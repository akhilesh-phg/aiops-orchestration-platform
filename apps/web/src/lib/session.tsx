"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import type { UserRole } from "@aiops/shared-types";

import {
  clearSession,
  fetchCurrentUser,
  getStoredSession,
  login as apiLogin,
  storeSession,
  verifyMfa,
} from "./api";
import { getKeycloakLogoutUrl } from "./auth";
import { normalizeRole } from "./rbac";

export interface SessionUser {
  sub: string;
  email: string;
  name: string;
  roles: string[];
  role: UserRole;
}

interface SessionContextValue {
  isAuthenticated: boolean;
  isLoading: boolean;
  mfaPending: boolean;
  user: SessionUser | null;
  login: (username: string, password: string) => Promise<{ mfaRequired: boolean }>;
  verifyMfaCode: (code: string) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue | null>(null);

const IDLE_TIMEOUT_MS = 30 * 60 * 1000;
const IDLE_WARNING_MS = 25 * 60 * 1000;

export function SessionProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [mfaPending, setMfaPending] = useState(false);
  const [user, setUser] = useState<SessionUser | null>(null);
  const [lastActivity, setLastActivity] = useState(Date.now());
  const [idleWarning, setIdleWarning] = useState(false);

  const loadUser = useCallback(async () => {
    try {
      const me = await fetchCurrentUser();
      setUser({
        sub: me.sub,
        email: me.email ?? "",
        name: me.name ?? me.email ?? "User",
        roles: me.roles,
        role: normalizeRole(me.roles),
      });
      setIsAuthenticated(true);
    } catch {
      const session = getStoredSession();
      if (session || process.env.NEXT_PUBLIC_DEV_TOKEN) {
        setUser({
          sub: "dev",
          email: "dev@localhost",
          name: "Dev User",
          roles: ["super_admin"],
          role: "super_admin",
        });
        setIsAuthenticated(true);
      }
    }
  }, []);

  useEffect(() => {
    const session = getStoredSession();
    const mfaFlag = sessionStorage.getItem("aiops_mfa_pending");
    if (mfaFlag === "true") {
      setMfaPending(true);
      setIsLoading(false);
      return;
    }
    if (session || process.env.NEXT_PUBLIC_DEV_TOKEN) {
      loadUser().finally(() => setIsLoading(false));
    } else {
      setIsLoading(false);
    }
  }, [loadUser]);

  useEffect(() => {
    const onActivity = () => {
      setLastActivity(Date.now());
      setIdleWarning(false);
    };
    window.addEventListener("mousemove", onActivity);
    window.addEventListener("keydown", onActivity);
    return () => {
      window.removeEventListener("mousemove", onActivity);
      window.removeEventListener("keydown", onActivity);
    };
  }, []);

  useEffect(() => {
    if (!isAuthenticated) return;
    const interval = setInterval(() => {
      const idle = Date.now() - lastActivity;
      if (idle > IDLE_TIMEOUT_MS) {
        clearSession();
        setIsAuthenticated(false);
        setUser(null);
        setIdleWarning(false);
      } else if (idle > IDLE_WARNING_MS) {
        setIdleWarning(true);
      }
    }, 30_000);
    return () => clearInterval(interval);
  }, [isAuthenticated, lastActivity]);

  const login = useCallback(async (username: string, password: string) => {
    const tokens = await apiLogin(username, password);
    if (tokens.mfa_required) {
      sessionStorage.setItem("aiops_mfa_pending", "true");
      sessionStorage.setItem("aiops_temp_token", tokens.access_token);
      if (tokens.session_id) {
        sessionStorage.setItem("aiops_temp_session_id", tokens.session_id);
      }
      setMfaPending(true);
      return { mfaRequired: true };
    }
    storeSession(tokens.access_token, tokens.session_id, tokens.refresh_token);
    sessionStorage.removeItem("aiops_mfa_pending");
    await loadUser();
    setIsAuthenticated(true);
    setMfaPending(false);
    setLastActivity(Date.now());
    return { mfaRequired: false };
  }, [loadUser]);

  const verifyMfaCode = useCallback(async (code: string) => {
    const tempToken = sessionStorage.getItem("aiops_temp_token");
    const tempSessionId = sessionStorage.getItem("aiops_temp_session_id");
    if (!tempToken || !tempSessionId) throw new Error("No MFA session");
    const tokens = await verifyMfa(tempToken, code, tempSessionId);
    storeSession(tokens.access_token, tokens.session_id ?? tempSessionId, tokens.refresh_token);
    sessionStorage.removeItem("aiops_mfa_pending");
    sessionStorage.removeItem("aiops_temp_token");
    sessionStorage.removeItem("aiops_temp_session_id");
    setMfaPending(false);
    await loadUser();
    setIsAuthenticated(true);
    setLastActivity(Date.now());
  }, [loadUser]);

  const logout = useCallback(() => {
    clearSession();
    sessionStorage.removeItem("aiops_mfa_pending");
    sessionStorage.removeItem("aiops_temp_token");
    sessionStorage.removeItem("aiops_temp_session_id");
    setIsAuthenticated(false);
    setUser(null);
    setMfaPending(false);
    if (typeof window !== "undefined") {
      const redirect = `${window.location.origin}/login`;
      window.location.href = getKeycloakLogoutUrl(redirect);
    }
  }, []);

  const value = useMemo(
    () => ({
      isAuthenticated,
      isLoading,
      mfaPending,
      user,
      login,
      verifyMfaCode,
      logout,
      refreshUser: loadUser,
    }),
    [isAuthenticated, isLoading, mfaPending, user, login, verifyMfaCode, logout, loadUser],
  );

  return (
    <SessionContext.Provider value={value}>
      {idleWarning && isAuthenticated ? (
        <div
          role="alert"
          className="fixed bottom-20 left-1/2 z-[100] -translate-x-1/2 rounded-lg border border-amber-500/50 bg-amber-500/10 px-4 py-2 text-sm text-amber-200 md:bottom-4"
        >
          Session expires in 5 minutes due to inactivity
        </div>
      ) : null}
      {children}
    </SessionContext.Provider>
  );
}

export function useSession() {
  const ctx = useContext(SessionContext);
  if (!ctx) throw new Error("useSession must be used within SessionProvider");
  return ctx;
}
