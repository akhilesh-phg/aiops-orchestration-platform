"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";
import { Lock } from "lucide-react";

import { Button } from "@aiops/ui";

import type { UserRole } from "@aiops/shared-types";

import {
  canAccessRoute,
  getRouteMinRole,
  hasRole,
  requiredRoleMessage,
} from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function RouteGuard({
  children,
  minRole,
}: {
  children: React.ReactNode;
  minRole?: UserRole;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, isLoading } = useSession();
  const role = user?.role ?? "viewer";
  const required = minRole ?? getRouteMinRole(pathname);
  const allowed = required ? hasRole(role, required) : canAccessRoute(pathname, role);

  useEffect(() => {
    if (!isLoading && !allowed && required) {
      router.replace("/dashboard");
    }
  }, [isLoading, allowed, required, router]);

  if (isLoading) {
    return (
      <p className="text-sm text-muted-foreground" role="status">
        Checking permissions…
      </p>
    );
  }

  if (!allowed && required) {
    return (
      <div className="mx-auto max-w-md rounded-lg border border-border bg-card p-8 text-center">
        <Lock className="mx-auto h-10 w-10 text-muted-foreground" aria-hidden />
        <h2 className="mt-4 text-lg font-semibold">Access restricted</h2>
        <p className="mt-2 text-sm text-muted-foreground">
          {requiredRoleMessage(required)} to view this page.
        </p>
        <Button asChild className="mt-6 min-h-11 min-w-11">
          <Link href="/dashboard">Return to dashboard</Link>
        </Button>
      </div>
    );
  }

  return <>{children}</>;
}
