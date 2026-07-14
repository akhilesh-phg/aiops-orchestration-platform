"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { isSetupComplete } from "@/lib/api";
import { useSession } from "@/lib/session";

/** Redirects first-time Super Admins to /setup before dashboard. */
export function SetupRedirect({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, isAuthenticated, isLoading } = useSession();

  useEffect(() => {
    if (isLoading || !isAuthenticated) return;
    if (pathname.startsWith("/setup") || pathname.startsWith("/login") || pathname.startsWith("/mfa")) {
      return;
    }
    if (user?.role === "super_admin" && !isSetupComplete()) {
      router.replace("/setup");
    }
  }, [isLoading, isAuthenticated, user?.role, pathname, router]);

  return <>{children}</>;
}
