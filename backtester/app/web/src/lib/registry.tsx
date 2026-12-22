import { createContext, useContext } from "react";
import type { Registry } from "../api/types";

export interface RegistryCtx {
  registry: Registry;
  /** Re-read N and the open runs (after a trial, a cancel). */
  reload: () => void;
}
export const RegistryContext = createContext<RegistryCtx | null>(null);
export function useRegistry(): RegistryCtx {
  const v = useContext(RegistryContext);
  if (!v) throw new Error("RegistryContext is missing");
  return v;
}
