"use client";

import { useEffect, useState } from "react";

export function ToastHost() {
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    const handler = (e: Event) => {
      const detail = (e as CustomEvent<{ message: string }>).detail;
      setMessage(detail.message);
      window.setTimeout(() => setMessage(null), 4000);
    };
    window.addEventListener("aiops:toast", handler);
    return () => window.removeEventListener("aiops:toast", handler);
  }, []);

  if (!message) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed bottom-24 left-1/2 z-[200] max-w-sm -translate-x-1/2 rounded-lg border border-border bg-card px-4 py-3 text-sm shadow-lg motion-reduce:transition-none md:bottom-6"
    >
      {message}
    </div>
  );
}
