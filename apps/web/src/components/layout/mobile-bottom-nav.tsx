"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { MoreHorizontal } from "lucide-react";

import { ActionTooltip } from "@aiops/ui";
import type { UserRole } from "@aiops/shared-types";

import { NavIcon } from "./nav-icons";

const MOBILE_NAV = [
  { href: "/dashboard", label: "Home", icon: "layout-dashboard", tooltip: "Dashboard" },
  { href: "/agents", label: "Agents", icon: "bot", tooltip: "View all agents" },
  { href: "/approvals", label: "Approvals", icon: "check-circle", tooltip: "Approval queue" },
  { href: "/activity", label: "Activity", icon: "activity", tooltip: "Activity feed" },
];

interface MobileBottomNavProps {
  pendingCount: number;
  role: UserRole;
}

export function MobileBottomNav({ pendingCount, role }: MobileBottomNavProps) {
  const pathname = usePathname();

  return (
    <nav
      aria-label="Mobile navigation"
      className="fixed bottom-0 left-0 right-0 z-40 flex border-t border-border bg-card pb-[env(safe-area-inset-bottom)] md:hidden"
    >
      {MOBILE_NAV.map((item) => {
        const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
        const badge = item.href === "/approvals" && pendingCount > 0 && role !== "viewer";
        return (
          <ActionTooltip key={item.href} label={item.tooltip}>
            <Link
              href={item.href}
              className={`relative flex min-h-11 flex-1 flex-col items-center justify-center gap-0.5 py-2 text-[10px] ${
                active ? "text-primary" : "text-muted-foreground"
              }`}
            >
              <NavIcon name={item.icon} className="h-5 w-5" />
              {item.label}
              {badge && (
                <span className="absolute right-1/4 top-1 h-2 w-2 rounded-full bg-primary" />
              )}
            </Link>
          </ActionTooltip>
        );
      })}
      <ActionTooltip label="More pages — connectors, reports, settings">
        <Link
          href="/connectors"
          className={`flex min-h-11 flex-1 flex-col items-center justify-center gap-0.5 py-2 text-[10px] ${
            pathname.startsWith("/connectors") || pathname.startsWith("/settings")
              ? "text-primary"
              : "text-muted-foreground"
          }`}
        >
          <MoreHorizontal className="h-5 w-5" />
          More
        </Link>
      </ActionTooltip>
    </nav>
  );
}
