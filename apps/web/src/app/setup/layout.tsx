"use client";

import { TooltipProvider } from "@aiops/ui";

import { ToastHost } from "@/components/ui/toast-host";

export default function SetupLayout({ children }: { children: React.ReactNode }) {
  return (
    <TooltipProvider delayDuration={300}>
      <div className="min-h-[100dvh] bg-background">{children}</div>
      <ToastHost />
    </TooltipProvider>
  );
}
