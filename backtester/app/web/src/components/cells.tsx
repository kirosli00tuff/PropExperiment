import type { ReactNode } from "react";
import { fmt2, fmtPct, money, signClass } from "../lib/format";
import { NotRecorded } from "./ui";

/** Cell helpers: a missing value prints "not recorded", never "0" or "$0". */
export const cellNum = (v: number | null | undefined, d = 2): ReactNode => (v == null || Number.isNaN(v) ? <NotRecorded /> : fmt2(v, d));
export const cellInt = (v: number | null | undefined): ReactNode => (v == null ? <NotRecorded /> : String(v));
export const cellPct = (v: number | null | undefined, d = 1): ReactNode => (v == null ? <NotRecorded /> : fmtPct(v, d));
export const cellText = (v: unknown): ReactNode => (v === null || v === undefined || v === "" ? <NotRecorded /> : typeof v === "object" ? JSON.stringify(v) : String(v));
export function cellUsd(v: number | null | undefined, o: { sign?: boolean; decimals?: number } = {}): ReactNode {
  if (v == null) return <NotRecorded />;
  return <span className={o.sign ? signClass(v) : ""}>{money(v, { decimals: o.decimals ?? 2, sign: o.sign })}</span>;
}
/** value with its Monte Carlo standard error, e.g. 0.580 (0.005). */
export function cellWithSe(v: number | null | undefined, se: number | null | undefined, d = 3): ReactNode {
  if (v == null) return <NotRecorded />;
  return se == null ? v.toFixed(d) : `${v.toFixed(d)} (${se.toFixed(d)})`;
}
