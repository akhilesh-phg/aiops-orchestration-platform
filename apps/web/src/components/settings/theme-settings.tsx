"use client";

import { useEffect, useState } from "react";

import { Input } from "@aiops/ui";

import { SettingsSection } from "./settings-section";
import { fetchEnterpriseTheme } from "@/lib/api";
import { canEditSettingsGeneral } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function ThemeSettings() {
  const { user } = useSession();
  const readOnly = !canEditSettingsGeneral(user?.role ?? "viewer");

  const [primaryColor, setPrimaryColor] = useState("#6366f1");
  const [darkMode, setDarkMode] = useState(true);

  useEffect(() => {
    fetchEnterpriseTheme()
      .then((t) => {
        const theme = t.theme as Record<string, string>;
        if (theme.primary_color) setPrimaryColor(theme.primary_color);
      })
      .catch(() => {});
  }, []);

  return (
    <SettingsSection
      title="Theme"
      description="Logo, colors, fonts, and dark mode (Enterprise module)"
      onSave={() => {}}
      readOnly={readOnly}
    >
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-4">
          <div>
            <label className="text-sm font-medium" htmlFor="primary-color">
              Primary color
            </label>
            <Input
              id="primary-color"
              type="color"
              className="mt-1 h-11 w-full cursor-pointer"
              value={primaryColor}
              disabled={readOnly}
              onChange={(e) => setPrimaryColor(e.target.value)}
            />
          </div>
          <label className="flex items-center gap-3 min-h-11">
            <input
              type="checkbox"
              checked={darkMode}
              disabled={readOnly}
              onChange={(e) => setDarkMode(e.target.checked)}
              className="h-5 w-5"
            />
            <span className="text-sm">Dark mode default</span>
          </label>
        </div>
        <div
          className="rounded-lg border border-border p-4"
          style={{ borderColor: primaryColor }}
        >
          <p className="text-xs text-muted-foreground">Live preview</p>
          <div
            className="mt-3 rounded-md px-4 py-2 text-sm font-medium text-white"
            style={{ backgroundColor: primaryColor }}
          >
            Primary button
          </div>
          <p className="mt-2 text-sm text-muted-foreground">
            Sidebar and accent elements use this color
          </p>
        </div>
      </div>
    </SettingsSection>
  );
}
