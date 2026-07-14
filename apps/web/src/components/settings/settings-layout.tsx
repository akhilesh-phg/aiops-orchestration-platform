"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { ActionTooltip } from "@aiops/ui";

const SETTINGS_NAV = [
  { href: "/settings/general", label: "General" },
  { href: "/settings/security", label: "Security" },
  { href: "/settings/notifications", label: "Notifications" },
  { href: "/settings/theme", label: "Theme" },
  { href: "/settings/features", label: "Features" },
  { href: "/settings/retention", label: "Data retention" },
  { href: "/settings/residency", label: "Data residency" },
  { href: "/settings/api-keys", label: "API keys" },
  { href: "/settings/users", label: "Users" },
  { href: "/settings/organization", label: "Organization" },
];

export function SettingsLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="flex flex-col gap-6 lg:flex-row">
      <nav
        aria-label="Settings"
        className="flex shrink-0 gap-1 overflow-x-auto pb-2 lg:w-52 lg:flex-col lg:overflow-visible lg:border-r lg:border-border lg:pr-4 lg:pb-0"
      >
        {SETTINGS_NAV.map((item) => {
          const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
          return (
            <ActionTooltip key={item.href} label={`${item.label} settings`}>
              <Link
                href={item.href}
                className={`whitespace-nowrap rounded-md px-3 py-2 text-sm transition-colors lg:min-h-11 ${
                  active
                    ? "bg-primary/15 font-medium text-primary"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                }`}
              >
                {item.label}
              </Link>
            </ActionTooltip>
          );
        })}
      </nav>
      <div className="min-w-0 flex-1">{children}</div>
    </div>
  );
}
