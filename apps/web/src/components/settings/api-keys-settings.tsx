"use client";

import { useState } from "react";
import { Copy, Plus, Trash2 } from "lucide-react";

import { ActionTooltip, Button, Input } from "@aiops/ui";

import { ResponsiveTable } from "@/components/layout/responsive-table";
import { SettingsSection } from "./settings-section";
import { canEditSettingsGeneral } from "@/lib/rbac";
import { useSession } from "@/lib/session";

interface ApiKey {
  id: string;
  name: string;
  prefix: string;
  createdAt: string;
}

const MOCK_KEYS: ApiKey[] = [
  { id: "k1", name: "CI pipeline", prefix: "aio_••••7f3a", createdAt: new Date().toISOString() },
];

export function ApiKeysSettings() {
  const { user } = useSession();
  const readOnly = !canEditSettingsGeneral(user?.role ?? "viewer");
  const [keys, setKeys] = useState(MOCK_KEYS);
  const [newName, setNewName] = useState("");

  const createKey = () => {
    if (!newName.trim()) return;
    setKeys((prev) => [
      ...prev,
      {
        id: `k-${Date.now()}`,
        name: newName,
        prefix: `aio_••••${Math.random().toString(36).slice(2, 6)}`,
        createdAt: new Date().toISOString(),
      },
    ]);
    setNewName("");
  };

  return (
    <SettingsSection
      title="API keys"
      description="Create and revoke API keys for programmatic access"
      readOnly={readOnly}
    >
      <div className="mb-4 flex flex-wrap gap-2">
        <Input
          placeholder="Key name"
          className="min-h-11 max-w-xs"
          value={newName}
          disabled={readOnly}
          onChange={(e) => setNewName(e.target.value)}
        />
        <ActionTooltip label="Create a new API key">
          <Button size="sm" className="min-h-11" onClick={createKey} disabled={readOnly}>
            <Plus className="h-4 w-4" />
            Create key
          </Button>
        </ActionTooltip>
      </div>
      <ResponsiveTable
        columns={[
          { key: "name", header: "Name", primary: true, render: (k) => k.name },
          { key: "prefix", header: "Key", render: (k) => k.prefix },
          {
            key: "created",
            header: "Created",
            render: (k) => new Date(k.createdAt).toLocaleDateString(),
          },
          {
            key: "actions",
            header: "Actions",
            render: (k) => (
              <div className="flex gap-1">
                <ActionTooltip label="Copy key prefix to clipboard">
                  <Button variant="ghost" size="sm" className="min-h-11 min-w-11">
                    <Copy className="h-4 w-4" />
                  </Button>
                </ActionTooltip>
                <ActionTooltip label="Revoke this API key permanently">
                  <Button
                    variant="ghost"
                    size="sm"
                    className="min-h-11 min-w-11 text-destructive"
                    disabled={readOnly}
                    onClick={() => setKeys((prev) => prev.filter((x) => x.id !== k.id))}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </ActionTooltip>
              </div>
            ),
          },
        ]}
        rows={keys}
        rowKey={(k) => k.id}
      />
    </SettingsSection>
  );
}
