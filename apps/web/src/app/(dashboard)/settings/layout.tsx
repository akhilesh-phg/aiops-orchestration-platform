import { RouteGuard } from "@/components/rbac/route-guard";
import { SettingsLayout } from "@/components/settings/settings-layout";

export default function SettingsRootLayout({ children }: { children: React.ReactNode }) {
  return (
    <RouteGuard>
      <div className="space-y-6">
        <section>
          <h2 className="text-2xl font-bold tracking-tight">Platform Settings</h2>
          <p className="mt-1 text-muted-foreground">
            Organization, security, notifications, and platform configuration
          </p>
        </section>
        <SettingsLayout>{children}</SettingsLayout>
      </div>
    </RouteGuard>
  );
}
