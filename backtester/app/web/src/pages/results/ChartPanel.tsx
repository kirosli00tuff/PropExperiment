import { useMemo } from "react";
import type { TradeRow } from "../../api/types";
import { EquityChart, PriceChart } from "../../components/LwcCharts";
import { Empty, ErrorBox, Panel } from "../../components/ui";
import { useApi } from "../../lib/context";
import { toUnixSeconds, isoUtc } from "../../lib/format";
import { useLoad } from "../../lib/hooks";
import type { EquityDoc } from "../../api/types";

export interface Focus {
  index: number;
  trade: TradeRow;
}
export type ChartMode = "equity" | "price";

const PAD_S = 3 * 3600;

export function focusQuery(f: Focus | null): { start?: string; end?: string } {
  if (!f) return {};
  const a = toUnixSeconds(f.trade.entry_ts);
  const b = toUnixSeconds(f.trade.exit_ts);
  return { start: isoUtc(a - PAD_S), end: isoUtc(b + PAD_S) };
}

function PricePane({ runId, focus }: { runId: string; focus: Focus | null }) {
  const api = useApi();
  const q = useMemo(() => focusQuery(focus), [focus]);
  const bars = useLoad(() => api.bars(runId, { ...q, max_bars: 1500 }), [runId, q.start, q.end]);
  if (bars.error) return <ErrorBox error={{ message: `Price chart not available: ${bars.error.message}` }} />;
  if (bars.loading || !bars.data) return <p className="muted" role="status">Loading price bars...</p>;
  const doc = bars.data;
  if (!doc.bars.length) return <Empty>No bars in this range.</Empty>;
  const aggregated = doc.bar_minutes !== doc.source_bar_minutes;
  return (
    <>
      <PriceChart bars={doc.bars} fills={doc.fills} tickSize={Number(doc.tick_size)} />
      <p className="caption">
        {`${doc.root}, ${doc.bar_minutes}-minute bars${aggregated ? ` (aggregated from ${doc.source_bar_minutes}-minute)` : ""}, ${doc.first} to ${doc.last}. Arrows are entries (up long, down short); circles are exits (green win, red loss).`}
        {focus ? ` Showing around trade #${focus.index + 1}.` : ""}
      </p>
    </>
  );
}

export function ChartPanel({ runId, equity, mode, onMode, focus, onClearFocus }: { runId: string; equity: { data: EquityDoc | null; error: { message: string } | null; loading: boolean }; mode: ChartMode; onMode: (m: ChartMode) => void; focus: Focus | null; onClearFocus: () => void }) {
  const toggle = (
    <div className="seg" role="group" aria-label="Chart">
      <button className={mode === "equity" ? "on" : ""} aria-pressed={mode === "equity"} onClick={() => onMode("equity")}>Equity</button>
      <button className={mode === "price" ? "on" : ""} aria-pressed={mode === "price"} onClick={() => onMode("price")}>Price</button>
      {focus ? <button onClick={onClearFocus}>{`Whole run (trade #${focus.index + 1} shown)`}</button> : null}
    </div>
  );
  return (
    <Panel title={mode === "equity" ? "Equity and drawdown" : "Price with entries and exits"} right={toggle}>
      {mode === "equity" ? (
        equity.error ? <ErrorBox error={equity.error} /> : equity.loading ? <p className="muted">Loading equity...</p> : equity.data?.points?.length ? (
          <>
            <EquityChart points={equity.data.points} />
            <p className="caption">{`End of day, USD (source ${equity.data.source}). Drawdown from the running peak, shown negative.`}</p>
          </>
        ) : <Empty>Equity is off or not applicable for this run.</Empty>
      ) : (
        <PricePane runId={runId} focus={focus} />
      )}
    </Panel>
  );
}
