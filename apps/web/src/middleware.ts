import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const DISCLOSURE_COOKIE = "aiops_ai_disclosure_shown";
const DISCLOSURE_MAX_AGE = 60 * 60 * 24; // 24 hours
const GPC_COOKIE = "aiops_gpc_applied";

const DEFAULT_DISCLOSURE =
  "You are interacting with an AI system. Outputs may be inaccurate; human oversight is available.";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

/**
 * Article 50 — inject AI interaction disclosure on first dashboard visit per session.
 * US state privacy — honor Sec-GPC: 1 by forwarding opt-out to the API.
 */
export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  if (!pathname.startsWith("/") || pathname.startsWith("/login")) {
    return NextResponse.next();
  }

  const gpcHeader = request.headers.get("Sec-GPC");
  const gpcEnabled = gpcHeader === "1";
  const subjectId = request.cookies.get("aiops_subject_id")?.value;

  if (gpcEnabled && subjectId && !request.cookies.get(GPC_COOKIE)?.value) {
    try {
      await fetch(`${API_URL}/api/v1/privacy/gpc?subject_id=${encodeURIComponent(subjectId)}`, {
        method: "POST",
        headers: { "Sec-GPC": "1" },
      });
    } catch {
      // API may be unavailable in local dev; cookie still set to avoid retry storms
    }
  }

  const shown = request.cookies.get(DISCLOSURE_COOKIE)?.value;
  if (shown) {
    const response = NextResponse.next();
    if (gpcEnabled && subjectId && !request.cookies.get(GPC_COOKIE)?.value) {
      response.cookies.set(GPC_COOKIE, "1", { maxAge: DISCLOSURE_MAX_AGE, path: "/", sameSite: "lax" });
    }
    return response;
  }

  const response = NextResponse.next();
  response.cookies.set(DISCLOSURE_COOKIE, "1", {
    maxAge: DISCLOSURE_MAX_AGE,
    path: "/",
    sameSite: "lax",
  });
  if (gpcEnabled && subjectId) {
    response.cookies.set(GPC_COOKIE, "1", { maxAge: DISCLOSURE_MAX_AGE, path: "/", sameSite: "lax" });
  }
  response.headers.set("X-AI-Disclosure", DEFAULT_DISCLOSURE);
  response.headers.set("X-AI-Disclosure-Required", "true");
  if (gpcEnabled) {
    response.headers.set("X-GPC-Applied", "true");
  }
  return response;
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|api).*)"],
};
