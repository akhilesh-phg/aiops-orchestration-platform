"use client";

import { ScenarioLauncher } from "@/components/demo/ScenarioLauncher";
import { RouteGuard } from "@/components/rbac/route-guard";

export default function DemoPage() {
  return (
    <RouteGuard minRole="operator">
      <ScenarioLauncher />
    </RouteGuard>
  );
}
