"use client";

import { ActionTooltip, Button } from "@aiops/ui";

interface SettingsSectionProps {
  title: string;
  description?: string;
  children: React.ReactNode;
  onSave?: () => void;
  saveLabel?: string;
  saveDisabled?: boolean;
  saveTooltip?: string;
  readOnly?: boolean;
}

export function SettingsSection({
  title,
  description,
  children,
  onSave,
  saveLabel = "Save changes",
  saveDisabled,
  saveTooltip = "Save settings (audit-logged)",
  readOnly,
}: SettingsSectionProps) {
  return (
    <section className="rounded-lg border border-border bg-card p-4 md:p-6">
      <div className="mb-4">
        <h3 className="text-lg font-semibold">{title}</h3>
        {description && (
          <p className="mt-1 text-sm text-muted-foreground">{description}</p>
        )}
        {readOnly && (
          <p className="mt-1 text-xs text-amber-400">Read-only for your role</p>
        )}
      </div>
      {children}
      {onSave && !readOnly && (
        <div className="mt-6 flex justify-end">
          <ActionTooltip label={saveTooltip}>
            <Button
              className="min-h-11 min-w-[7rem]"
              onClick={onSave}
              disabled={saveDisabled}
            >
              {saveLabel}
            </Button>
          </ActionTooltip>
        </div>
      )}
    </section>
  );
}
