import type { Metadata } from "next";
import "./globals.css";

import { ToastHost } from "@/components/ui/toast-host";
import { DemoProvider } from "@/lib/demo";
import { SessionProvider } from "@/lib/session";

export const metadata: Metadata = {
  title: "AIOps Orchestration Platform",
  description: "AI-powered DevOps orchestration with security-first architecture",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">
        <SessionProvider>
          <DemoProvider>
            {children}
            <ToastHost />
          </DemoProvider>
        </SessionProvider>
      </body>
    </html>
  );
}
