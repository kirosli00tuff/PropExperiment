import type { SuiteDoc } from "../../api/types";
import { useApi } from "../../lib/context";
import { useLoad } from "../../lib/hooks";

export interface PowerSourceFigures {
  trades: number;
  days: number;
  sd: number;
  skew: number;
  kurtosis: number;
}

const finite = (v: unknown): v is number => typeof v === "number" && Number.isFinite(v);

/** The realized figures of the synthetic run's suite power block (hypgen.power_source reads the same keys). */
export function powerFigures(doc: SuiteDoc | null): PowerSourceFigures | null {
  const p = doc?.suite?.power;
  if (!p) return null;
  const { trades, days, trade_sd_cents: sd, trade_skew: skew, trade_kurtosis: kurtosis } = p as Record<string, unknown>;
  return finite(trades) && finite(days) && finite(sd) && finite(skew) && finite(kurtosis) ? { trades, days, sd, skew, kurtosis } : null;
}

export function powerSourceText(runId: string, f: PowerSourceFigures | null): string {
  return f
    ? `[power] from synthetic run ${runId}: ${f.trades} trades in ${f.days} days, sd ${f.sd} cents, skew ${f.skew.toFixed(3)}, kurtosis ${f.kurtosis.toFixed(3)}.`
    : `[power] from synthetic run ${runId} (trades, days, sd, skew and kurtosis not recorded).`;
}

/** The [power] source line of the Run step: read from the synthetic run's own suite. */
export function PowerSourceLine({ runId }: { runId: string }) {
  const api = useApi();
  const suite = useLoad(() => api.suite(runId), [runId]);
  return <p className="caption num" data-testid="power-source">{suite.loading ? `[power] from synthetic run ${runId}...` : powerSourceText(runId, powerFigures(suite.data))}</p>;
}
