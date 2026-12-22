import type { RunResult, StressLevel, SuiteParts } from "../../../api/types";
import { cellInt, cellNum, cellText, cellUsd } from "../../../components/cells";
import { DataTable, type Col } from "../../../components/DataTable";
import { Empty, Panel } from "../../../components/ui";

export interface StressRow {
  k: number;
  label: string;
  net: number | null;
  sharpe: number | null;
  trades: number | null;
  slippage: number | null;
  model: string | null;
}

/** Row k = 0 is the run itself; the levels are the suite's, else the result contract's. */
export function stressRows(run: RunResult, suite: SuiteParts | null): StressRow[] {
  let levels: [string, StressLevel][] = Object.entries(suite?.cost_stress ?? {});
  if (!levels.length && run.cost_stress) {
    levels = Object.entries(run.cost_stress).map(([k, v]) => [k, { net_cents: v.net_cents, sharpe_annual: v.sharpe }]);
  }
  if (!levels.length) return [];
  const rows: StressRow[] = levels
    .sort((a, b) => Number(a[0]) - Number(b[0]))
    .map(([k, v]) => ({ k: Number(k), label: `+${k}`, net: v.net_cents, sharpe: v.sharpe_annual, trades: v.trades ?? null, slippage: v.slippage_cents ?? null, model: v.cost_model ?? null }));
  return [{ k: 0, label: "0 (the run)", net: run.net_cents, sharpe: run.sharpe, trades: run.trades, slippage: null, model: null }, ...rows];
}

const COLS: Col<StressRow>[] = [
  { key: "k", label: "extra ticks per side", cell: (r) => r.label },
  { key: "net", label: "net", num: true, cell: (r) => cellUsd(r.net, { sign: true }) },
  { key: "sharpe", label: "Sharpe", num: true, cell: (r) => cellNum(r.sharpe) },
  { key: "trades", label: "trades", num: true, cell: (r) => cellInt(r.trades) },
  { key: "slip", label: "slippage", num: true, cell: (r) => cellUsd(r.slippage) },
  { key: "model", label: "cost model", cell: (r) => (r.k === 0 ? "the run's own" : cellText(r.model)) },
];

export function CostStress({ run, suite }: { run: RunResult; suite: SuiteParts | null }) {
  const rows = stressRows(run, suite);
  return (
    <Panel title="Cost stress">
      {rows.length ? (
        <>
          <DataTable rows={rows} cols={COLS} label="Cost stress" rowKey={(r) => String(r.k)} testId="cost-stress" />
          <p className="caption">Same trades, slippage raised by k ticks per side per fill.</p>
        </>
      ) : <Empty />}
    </Panel>
  );
}
