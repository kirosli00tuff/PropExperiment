// Formatters. Money is integer cents in the data, dollars on screen.
export const NOT_RECORDED = "not recorded";

export function fmtNum(v: number, d = 0): string {
  const s = Math.abs(v).toFixed(d).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return (v < 0 ? "-" : "") + s;
}

export interface UsdOpts {
  compact?: boolean;
  decimals?: number;
  sign?: boolean;
}
export function fmtUSD(cents: number, o: UsdOpts = {}): string {
  const usd = cents / 100;
  const a = Math.abs(usd);
  let s: string;
  if (o.compact && a >= 10000) s = `$${(a / 1000).toFixed(a >= 100000 ? 0 : 1)}k`;
  else if (o.compact && a >= 1000) s = `$${(a / 1000).toFixed(1)}k`;
  else s = `$${fmtNum(a, o.decimals ?? (a < 100 && a % 1 ? 2 : 0))}`;
  const rounded = Number(s.replace(/[^0-9.]/g, ""));
  const negative = usd < 0 && rounded !== 0;
  return (negative ? "-" : o.sign && usd > 0 ? "+" : "") + s;
}
export const fmtCompact = (c: number): string => fmtUSD(c, { compact: true });

/** Money cell: null or undefined prints "n/a", never "$0". */
export function money(cents: number | null | undefined, o: UsdOpts = {}): string {
  return cents === null || cents === undefined ? "n/a" : fmtUSD(cents, o);
}
export function fmtPct(v: number | null | undefined, d = 1): string {
  return v === null || v === undefined ? "n/a" : `${(v * 100).toFixed(d)}%`;
}
export function fmt2(v: number | null | undefined, d = 2): string {
  return v === null || v === undefined || Number.isNaN(v) ? "n/a" : v.toFixed(d);
}
export function signClass(v: number | null | undefined): string {
  if (v === null || v === undefined || v === 0) return "";
  return v > 0 ? "gain" : "loss";
}
export function elapsed(seconds: number | null | undefined): string {
  if (seconds === null || seconds === undefined) return "n/a";
  const s = Math.max(0, Math.round(seconds));
  const m = Math.floor(s / 60);
  return m ? `${m}m ${String(s % 60).padStart(2, "0")}s` : `${s}s`;
}

/** unix seconds from a seconds, milliseconds or nanoseconds number or an ISO string. */
export function toUnixSeconds(v: number | string): number {
  if (typeof v === "string") return Date.parse(v) / 1000;
  const a = Math.abs(v);
  if (a > 1e17) return v / 1e9;
  if (a > 1e14) return v / 1e6;
  if (a > 1e11) return v / 1e3;
  return v;
}
export function isoUtc(seconds: number): string {
  return new Date(seconds * 1000).toISOString();
}
export function timeUtc(v: number | string): string {
  return `${isoUtc(toUnixSeconds(v)).slice(11, 16)} UTC`;
}

export const BREACH_LABELS: Record<string, string> = {
  trailing_drawdown: "trailing drawdown",
  daily_loss: "daily loss",
  consistency: "consistency",
  time_limit: "time limit",
  breach: "breach",
  timeout: "timeout",
  payout_limit: "payout limit",
  size_limit: "size limit",
};
export const BREACH_COLOURS: Record<string, string> = {
  daily_loss: "var(--loss)",
  trailing_drawdown: "var(--warn)",
  breach: "var(--warn)",
  consistency: "var(--accent)",
  time_limit: "var(--closed-grey)",
  timeout: "var(--closed-grey)",
};
