"use client";

import React, { Suspense } from "react";

import { StaticBackground } from "@/components/ui/static-background";
import { useMediaQuery } from "@/lib/use-media-query";

const Spline = React.lazy(() => import("@splinetool/react-spline"));

export function SplineBackground() {
  const isMobile = useMediaQuery("(max-width: 767px)");

  if (isMobile) {
    return <StaticBackground visibility="mobile" priority />;
  }

  return (
    <>
      <div className="absolute inset-0 z-0 pointer-events-none touch-none">
        <Suspense fallback={<div className="absolute inset-0 bg-hero-bg" />}>
          <Spline
            scene="https://prod.spline.design/Slk6b8kz3LRlKiyk/scene.splinecode"
            className="pointer-events-none h-full w-full"
          />
        </Suspense>
      </div>
      <div className="absolute inset-0 z-[1] bg-black/30 pointer-events-none" />
    </>
  );
}
