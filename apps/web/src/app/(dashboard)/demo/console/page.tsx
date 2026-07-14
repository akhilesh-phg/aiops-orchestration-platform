"use client";

import { DemoConsole } from "@/components/demo/console/DemoConsole";
import { useDemo } from "@/lib/demo";
import { notFound } from "next/navigation";

export default function DemoConsolePage() {
  const { info, loading } = useDemo();

  if (!loading && !info?.demo) {
    notFound();
  }

  return <DemoConsole />;
}
