import Image from "next/image";

import { cn } from "@/lib/utils";

export type StaticBackgroundVisibility = "mobile" | "desktop" | "both";

type StaticBackgroundProps = {
  /** Which viewport sizes show the image (home: mobile = odd sections, desktop = even sections after hero). */
  visibility?: StaticBackgroundVisibility;
  priority?: boolean;
};

function visibilityClass(visibility: StaticBackgroundVisibility) {
  if (visibility === "mobile") return "md:hidden";
  if (visibility === "desktop") return "hidden md:block";
  return "";
}

export function StaticBackground({
  visibility = "both",
  priority = false,
}: StaticBackgroundProps) {
  const hidden = visibilityClass(visibility);

  return (
    <>
      <div className={cn("absolute inset-0 z-0 overflow-hidden bg-hero-bg", hidden)}>
        <Image
          src="/hero-mobile-bg.png"
          alt=""
          fill
          priority={priority}
          sizes="100vw"
          className="object-cover object-center scale-105 md:scale-100"
        />
      </div>
      <div className={cn("absolute inset-0 z-[1] bg-black/40 pointer-events-none", hidden)} />
    </>
  );
}
