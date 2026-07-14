import { DemoBanner } from "@/components/demo/DemoBanner";
import { AppShell } from "@/components/layout/app-shell";
import { SetupRedirect } from "@/components/layout/setup-redirect";
import { RouteGuard } from "@/components/rbac/route-guard";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <SetupRedirect>
      <DemoBanner />
      <AppShell>
        <RouteGuard>{children}</RouteGuard>
      </AppShell>
    </SetupRedirect>
  );
}
