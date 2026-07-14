import type { ReactNode } from "react";

export function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-background px-4 py-12">
      <div className="mb-8 flex flex-col items-center gap-2">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary text-lg font-bold text-primary-foreground">
          AI
        </div>
        <h1 className="text-xl font-bold">AIOps Platform</h1>
        <p className="text-sm text-muted-foreground">Secure orchestration for AI agents</p>
      </div>
      {children}
    </div>
  );
}
