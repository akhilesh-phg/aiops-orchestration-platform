"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { fetchInfo, type PlatformInfo } from "@/lib/api";

interface DemoContextValue {
  info: PlatformInfo | null;
  loading: boolean;
  refresh: () => Promise<void>;
}

const DemoContext = createContext<DemoContextValue>({
  info: null,
  loading: true,
  refresh: async () => {},
});

export function DemoProvider({ children }: { children: React.ReactNode }) {
  const [info, setInfo] = useState<PlatformInfo | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const data = await fetchInfo();
      setInfo(data);
    } catch {
      setInfo({ demo: false, version: "v1", env: "unknown" });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return (
    <DemoContext.Provider value={{ info, loading, refresh }}>{children}</DemoContext.Provider>
  );
}

export function useDemo() {
  return useContext(DemoContext);
}

export function useIsDemo() {
  const { info } = useDemo();
  return info?.demo === true;
}
