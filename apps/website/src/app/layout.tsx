import { Sora, JetBrains_Mono } from "next/font/google";

import { SmoothScrollProvider } from "@/components/providers/smooth-scroll-provider";
import { JsonLd } from "@/components/layout/json-ld";
import { SiteShell } from "@/components/layout/site-shell";
import { createMetadata, organizationJsonLd, productJsonLd } from "@/lib/seo";

import "@/styles/globals.css";

const sora = Sora({
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700"],
  variable: "--font-sora",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains-mono",
  display: "swap",
});

export const metadata = createMetadata();

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={`${sora.variable} ${jetbrainsMono.variable}`}
      suppressHydrationWarning
      style={{ backgroundColor: "hsl(0 0% 10%)" }}
    >
      <head>
        <meta name="darkreader-lock" />
        <meta name="color-scheme" content="dark" />
        <JsonLd data={[organizationJsonLd(), productJsonLd()]} />
      </head>
      <body className="min-h-screen bg-background font-sora antialiased text-foreground">
        <SmoothScrollProvider>
          <SiteShell>{children}</SiteShell>
        </SmoothScrollProvider>
      </body>
    </html>
  );
}
