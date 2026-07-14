"use client";

import * as TooltipPrimitive from "@radix-ui/react-tooltip";
import * as React from "react";

import { cn } from "../lib/utils";

export const TooltipProvider = TooltipPrimitive.Provider;

export const Tooltip = TooltipPrimitive.Root;

export const TooltipTrigger = TooltipPrimitive.Trigger;

export const TooltipContent = React.forwardRef<
  React.ElementRef<typeof TooltipPrimitive.Content>,
  React.ComponentPropsWithoutRef<typeof TooltipPrimitive.Content>
>(({ className, sideOffset = 4, ...props }, ref) => (
  <TooltipPrimitive.Content
    ref={ref}
    role="tooltip"
    sideOffset={sideOffset}
    className={cn(
      "z-50 max-w-xs overflow-hidden rounded-md border border-border bg-popover px-3 py-1.5 text-xs text-popover-foreground shadow-md",
      "animate-in fade-in-0 zoom-in-95 motion-reduce:animate-none",
      className,
    )}
    {...props}
  />
));
TooltipContent.displayName = TooltipPrimitive.Content.displayName;

export interface ActionTooltipProps {
  label: string;
  shortcut?: string;
  disabled?: boolean;
  disabledReason?: string;
  side?: "top" | "bottom" | "left" | "right";
  children: React.ReactNode;
}

function useCoarsePointer() {
  const [coarse, setCoarse] = React.useState(false);
  React.useEffect(() => {
    const mq = window.matchMedia("(pointer: coarse)");
    const touch = "ontouchstart" in window;
    const update = () => setCoarse(mq.matches || touch);
    update();
    mq.addEventListener("change", update);
    return () => mq.removeEventListener("change", update);
  }, []);
  return coarse;
}

export function ActionTooltip({
  label,
  shortcut,
  disabled,
  disabledReason,
  side = "top",
  children,
}: ActionTooltipProps) {
  const coarse = useCoarsePointer();
  const text = disabled && disabledReason ? disabledReason : label;
  const fullText = shortcut ? `${text} (${shortcut})` : text;
  const [open, setOpen] = React.useState(false);
  const longPressRef = React.useRef<ReturnType<typeof setTimeout> | null>(null);

  const showDisabledToast = React.useCallback(() => {
    if (!disabled || !disabledReason || typeof window === "undefined") return;
    window.dispatchEvent(
      new CustomEvent("aiops:toast", { detail: { message: disabledReason } }),
    );
  }, [disabled, disabledReason]);

  const clearLongPress = () => {
    if (longPressRef.current) {
      clearTimeout(longPressRef.current);
      longPressRef.current = null;
    }
  };

  const onTouchStart = () => {
    if (!coarse) return;
    clearLongPress();
    longPressRef.current = setTimeout(() => setOpen(true), 500);
  };

  const onTouchEnd = () => {
    clearLongPress();
    if (coarse && open) {
      setTimeout(() => setOpen(false), 3000);
    }
  };

  const wrapped = (
    <span
      className="inline-flex"
      onTouchStart={onTouchStart}
      onTouchEnd={onTouchEnd}
      onTouchCancel={clearLongPress}
      onClick={(e) => {
        if (coarse && disabled && disabledReason) {
          e.preventDefault();
          showDisabledToast();
        }
      }}
    >
      {children}
    </span>
  );

  return (
    <Tooltip open={open} onOpenChange={setOpen}>
      <TooltipTrigger asChild>
        <span
          className="inline-flex"
          aria-label={fullText}
          onFocus={() => setOpen(true)}
          onBlur={() => setOpen(false)}
        >
          {wrapped}
        </span>
      </TooltipTrigger>
      <TooltipContent side={side} aria-live="polite">
        {fullText}
      </TooltipContent>
    </Tooltip>
  );
}
