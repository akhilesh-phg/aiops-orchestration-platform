"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bell,
  ChevronDown,
  Lock,
  LogOut,
  Menu,
  Search,
  User,
  X,
} from "lucide-react";
import { useEffect, useState } from "react";

import { ActionTooltip, Button, TooltipProvider } from "@aiops/ui";

import { useSession } from "@/lib/session";
import {
  filterNavByRole,
  getNavVisibility,
  requiredRoleMessage,
  SIDEBAR_NAV,
} from "@/lib/rbac";

import { DemoTenantChip } from "@/components/demo/DemoTenantChip";

import { Breadcrumbs } from "./breadcrumbs";
import { MobileBottomNav } from "./mobile-bottom-nav";
import { NavIcon } from "./nav-icons";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { isAuthenticated, isLoading, logout, user } = useSession();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [pendingCount, setPendingCount] = useState(0);

  const role = user?.role ?? "viewer";
  const navItems = filterNavByRole(SIDEBAR_NAV, role);
  const allNav = getNavVisibility(SIDEBAR_NAV, role);

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.replace("/login");
    }
  }, [isLoading, isAuthenticated, router]);

  useEffect(() => {
    import("@/lib/api")
      .then(({ fetchApprovals }) => fetchApprovals())
      .then((items) => setPendingCount(items.filter((i) => i.status === "pending").length))
      .catch(() => setPendingCount(0));
  }, [pathname]);

  if (isLoading) {
    return (
      <div className="flex min-h-[100dvh] items-center justify-center">
        <p className="text-sm text-muted-foreground">Loading…</p>
      </div>
    );
  }

  if (!isAuthenticated) return null;

  const renderNavLink = (item: (typeof SIDEBAR_NAV)[0], onNavigate?: () => void) => {
    const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
    const badge = item.href === "/approvals" ? pendingCount : 0;
    return (
      <ActionTooltip key={item.href} label={item.label}>
        <Link
          href={item.href}
          onClick={onNavigate}
          className={`flex min-h-11 items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
            active
              ? "bg-primary/15 font-medium text-primary"
              : "text-muted-foreground hover:bg-muted hover:text-foreground"
          }`}
        >
          <NavIcon name={item.icon} className="h-4 w-4 shrink-0" />
          <span className="flex-1">{item.label}</span>
          {badge > 0 && role !== "viewer" && (
            <span className="rounded-full bg-primary px-1.5 py-0.5 text-[10px] font-bold text-primary-foreground">
              {badge}
            </span>
          )}
        </Link>
      </ActionTooltip>
    );
  };

  return (
    <TooltipProvider delayDuration={300}>
      <div className="flex min-h-[100dvh] bg-background">
        <aside className="hidden w-14 shrink-0 flex-col border-r border-border bg-card md:flex lg:w-64">
          <div className="flex h-14 items-center gap-2 border-b border-border px-4">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-xs font-bold text-primary-foreground">
              AI
            </div>
            <span className="hidden font-semibold lg:inline">AIOps</span>
          </div>
          <nav className="flex-1 space-y-1 overflow-y-auto p-2 lg:p-3">
            {navItems.map((item) => renderNavLink(item))}
          </nav>
        </aside>

        {sidebarOpen && (
          <div className="fixed inset-0 z-50 md:hidden">
            <div
              className="absolute inset-0 bg-black/60"
              onClick={() => setSidebarOpen(false)}
              aria-hidden
            />
            <aside className="absolute left-0 top-0 flex h-full w-[min(18rem,85vw)] flex-col bg-card pb-[env(safe-area-inset-bottom)] shadow-xl">
              <div className="flex h-14 items-center justify-between border-b border-border px-4 pt-[env(safe-area-inset-top)]">
                <span className="font-semibold">AIOps</span>
                <ActionTooltip label="Close navigation menu">
                  <Button
                    variant="ghost"
                    size="sm"
                    className="min-h-11 min-w-11"
                    onClick={() => setSidebarOpen(false)}
                    aria-label="Close menu"
                  >
                    <X className="h-5 w-5" />
                  </Button>
                </ActionTooltip>
              </div>
              <nav className="flex-1 space-y-1 overflow-y-auto p-3">
                {allNav
                  .filter((n) => n.visible)
                  .map((n) => renderNavLink(n.item, () => setSidebarOpen(false)))}
                {allNav
                  .filter((n) => n.locked)
                  .map((n) => (
                    <ActionTooltip
                      key={n.item.href}
                      label={requiredRoleMessage(n.item.minRole!)}
                      disabled
                      disabledReason={requiredRoleMessage(n.item.minRole!)}
                    >
                      <span className="flex min-h-11 cursor-not-allowed items-center gap-3 rounded-lg px-3 py-2 text-sm text-muted-foreground/50">
                        <Lock className="h-4 w-4" />
                        <NavIcon name={n.item.icon} className="h-4 w-4 opacity-40" />
                        {n.item.label}
                      </span>
                    </ActionTooltip>
                  ))}
              </nav>
            </aside>
          </div>
        )}

        <div className="flex min-w-0 flex-1 flex-col">
          <header className="sticky top-0 z-40 flex h-14 items-center gap-3 border-b border-border bg-background/95 px-4 pt-[env(safe-area-inset-top)] backdrop-blur">
            <ActionTooltip label="Open navigation menu">
              <Button
                variant="ghost"
                size="sm"
                className="min-h-11 min-w-11 md:hidden"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open menu"
              >
                <Menu className="h-5 w-5" />
              </Button>
            </ActionTooltip>

            <ActionTooltip label="Switch organization">
              <button
                type="button"
                className="hidden min-h-11 items-center gap-1 rounded-md border border-border px-3 py-1.5 text-sm sm:flex"
              >
                Default Org
                <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
              </button>
            </ActionTooltip>

            <div className="relative mx-2 hidden max-w-md flex-1 md:block">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <input
                type="search"
                placeholder="Search agents, activity, audit…"
                aria-label="Search"
                className="w-full rounded-md border border-border bg-muted/50 py-2 pl-9 pr-3 text-sm"
              />
            </div>

            <div className="ml-auto flex items-center gap-2">
              <DemoTenantChip />
              <ActionTooltip label={`${pendingCount} unread notifications`}>
                <Button variant="ghost" size="sm" className="relative min-h-11 min-w-11">
                  <Bell className="h-4 w-4" />
                  {pendingCount > 0 && (
                    <span className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-primary" />
                  )}
                </Button>
              </ActionTooltip>

              <div className="relative">
                <ActionTooltip
                  label={`${user?.name ?? "User"} (${role.replace("_", " ")}) — click for account menu`}
                >
                  <button
                    type="button"
                    onClick={() => setUserMenuOpen((o) => !o)}
                    className="flex min-h-11 items-center gap-2 rounded-md border border-border px-2 py-1.5 text-sm"
                  >
                    <User className="h-4 w-4" />
                    <span className="hidden sm:inline">{user?.name?.split(" ")[0] ?? "Account"}</span>
                    <ChevronDown className="h-3.5 w-3.5" />
                  </button>
                </ActionTooltip>
                {userMenuOpen && (
                  <div className="absolute right-0 top-full z-50 mt-1 w-48 rounded-lg border border-border bg-card py-1 shadow-lg">
                    <div className="border-b border-border px-3 py-2 text-xs text-muted-foreground">
                      {user?.email}
                      <br />
                      <span className="capitalize">{role.replace("_", " ")}</span>
                    </div>
                    <ActionTooltip label="Sign out of the platform">
                      <button
                        type="button"
                        onClick={logout}
                        className="flex min-h-11 w-full items-center gap-2 px-3 py-2 text-sm hover:bg-muted"
                      >
                        <LogOut className="h-4 w-4" />
                        Sign out
                      </button>
                    </ActionTooltip>
                  </div>
                )}
              </div>
            </div>
          </header>

          <main className="mx-auto w-full max-w-[1440px] flex-1 overflow-y-auto px-4 py-4 pb-[max(5rem,env(safe-area-inset-bottom))] md:px-6 md:py-6 md:pb-6">
            <Breadcrumbs />
            {children}
          </main>

          <MobileBottomNav pendingCount={pendingCount} role={role} />
        </div>
      </div>
    </TooltipProvider>
  );
}
