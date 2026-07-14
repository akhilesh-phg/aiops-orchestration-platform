"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Input } from "@aiops/ui";

import { AuthLayout } from "@/components/auth/auth-layout";
import { DemoCredentialsCard } from "@/components/demo/DemoCredentialsCard";
import { getKeycloakSsoUrl, isSsoEnabled } from "@/lib/auth";
import { useSession } from "@/lib/session";

export default function LoginPage() {
  const router = useRouter();
  const { login, isAuthenticated, mfaPending } = useSession();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (mfaPending) router.replace("/mfa");
    else if (isAuthenticated) router.replace("/dashboard");
  }, [isAuthenticated, mfaPending, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const result = await login(username, password);
      if (result.mfaRequired) router.push("/mfa");
      else router.push("/dashboard");
    } catch {
      setError("Invalid credentials. Verify Keycloak is running and try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleSso = () => {
    const redirect = `${window.location.origin}/dashboard`;
    window.location.href = getKeycloakSsoUrl(redirect);
  };

  return (
    <AuthLayout>
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle>Sign in</CardTitle>
          <CardDescription>Authenticate with Keycloak OIDC to access the dashboard</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label htmlFor="username" className="mb-1 block text-sm font-medium">
                Email or username
              </label>
              <Input
                id="username"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                autoComplete="username"
              />
            </div>
            <div>
              <label htmlFor="password" className="mb-1 block text-sm font-medium">
                Password
              </label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete="current-password"
              />
            </div>
            <div className="flex justify-end">
              <Link href="/forgot-password" className="text-xs text-primary hover:underline">
                Forgot password?
              </Link>
            </div>
            {error && <p className="text-sm text-red-400">{error}</p>}
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? "Signing in…" : "Sign in"}
            </Button>
          </form>

          {isSsoEnabled() && (
            <>
              <div className="my-4 flex items-center gap-3">
                <div className="h-px flex-1 bg-border" />
                <span className="text-xs text-muted-foreground">or</span>
                <div className="h-px flex-1 bg-border" />
              </div>
              <Button type="button" variant="outline" className="w-full" onClick={handleSso}>
                Sign in with SSO
              </Button>
            </>
          )}
        </CardContent>
      </Card>
      <DemoCredentialsCard onFill={(u, p) => { setUsername(u); setPassword(p); }} />
    </AuthLayout>
  );
}
