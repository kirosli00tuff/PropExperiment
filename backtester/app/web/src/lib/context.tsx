import { createContext, useContext, type ReactNode } from "react";
import type { Api } from "../api/client";

export interface AppConfig {
  api: Api;
  /** Job poll interval in ms (the contract says 1 s; tests shorten it). */
  pollMs: number;
  /** Shown in the About panel. */
  appVersion: string;
}

const Ctx = createContext<AppConfig | null>(null);

export function ApiProvider({ api, pollMs = 1000, appVersion = "0.1.0", children }: Partial<AppConfig> & { api: Api; children: ReactNode }) {
  return <Ctx.Provider value={{ api, pollMs, appVersion }}>{children}</Ctx.Provider>;
}

export function useConfig(): AppConfig {
  const value = useContext(Ctx);
  if (!value) throw new Error("ApiProvider is missing");
  return value;
}
export const useApi = (): Api => useConfig().api;
