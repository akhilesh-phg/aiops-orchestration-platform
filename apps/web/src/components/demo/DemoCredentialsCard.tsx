"use client";

import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle } from "@aiops/ui";

import { useDemo } from "@/lib/demo";

const DEMO_USERS = [
  { label: "Super Admin", username: "superadmin", password: "SuperAdminDemo!", mfa: true },
  { label: "Admin", username: "admin", password: "AdminDemo!", mfa: true },
  { label: "Operator", username: "operator", password: "OperatorDemo!", mfa: false },
  { label: "Viewer", username: "viewer", password: "ViewerDemo!", mfa: false },
];

const MFA_SECRET = "JBSWY3DPEHPK3PXP";

interface Props {
  onFill: (username: string, password: string) => void;
}

export function DemoCredentialsCard({ onFill }: Props) {
  const { info } = useDemo();

  if (!info?.demo) return null;

  return (
    <Card className="mt-4 border-amber-500/30 bg-amber-500/5">
      <CardHeader className="pb-2">
        <CardTitle className="text-base">Demo credentials</CardTitle>
        <CardDescription>
          Pre-enrolled users for the demo realm. Admin and superadmin have MFA pre-seeded.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-2">
        {DEMO_USERS.map((u) => (
          <div key={u.username} className="flex items-center justify-between gap-2">
            <div className="text-sm">
              <span className="font-medium">{u.label}</span>
              <span className="ml-2 text-muted-foreground">
                {u.username} / {u.password}
              </span>
            </div>
            <Button type="button" variant="outline" size="sm" onClick={() => onFill(u.username, u.password)}>
              Fill
            </Button>
          </div>
        ))}
        <p className="mt-2 text-xs text-muted-foreground">
          MFA secret for admin/superadmin:{" "}
          <code className="rounded bg-muted px-1">{MFA_SECRET}</code> —{" "}
          <a
            href={`https://totp.app.link/${MFA_SECRET}`}
            target="_blank"
            rel="noopener noreferrer"
            className="text-primary hover:underline"
          >
            add to Authenticator
          </a>
        </p>
      </CardContent>
    </Card>
  );
}
