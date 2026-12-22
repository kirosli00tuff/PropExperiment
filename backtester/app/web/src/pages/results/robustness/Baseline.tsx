import type { BaselineMode, BaselineSuite, SuiteDoc } from "../../../api/types";
import { Histogram, type HistBin } from "../../../components/SvgCharts";
import { cellInt, cellNum, cellUsd } from "../../../components/cells";
import { DataTable, type Col } from "../../../components/DataTable";
import { Empty, Panel } from "../../../components/ui";
import { fmt2, money } from "../../../lib/format";

const MODES = ["uniform", "tod", "cost_matched"] as const;

export interface BaselineRow {
  mode: string;
  measure: "net" | "sharpe";
  overlaps: number | null;
  strategy: number | null;
  percentile: number | null;
  p: number | null;
  mean: number | null;
  sd: number | null;
  q05: number | null;
  q50: number | null;
  q95: number | null;
}

export function baselineRows(base: BaselineSuite): BaselineRow[] {
  const rows: BaselineRow[] = [];
  for (const mode of MODES) {
    const block: BaselineMode | undefined = base[mode];
    if (!block) continue;
    for (const measure of ["net", "sharpe"] as const) {
      const s = block[measure];
      if (!s) continue;
      rows.push({ mode, measure, overlaps: block.overlaps ?? null, strategy: s.strategy ?? null, percentile: s.percentile ?? null, p: s.p ?? null, mean: s.mean ?? null, sd: s.sd ?? null, q05: s.q05 ?? null, q50: s.q50 ?? null, q95: s.q95 ?? null });
    }
  }
  return rows;
}

export function histBins(h: NonNullable<SuiteDoc["baseline_hist"]>): HistBin[] {
  return h.counts.map((count, i) => ({ lo: h.bins[i] ?? 0, hi: h.bins[i + 1] ?? h.bins[i] ?? 0, count }));
}

export function baselineLine(base: BaselineSuite): string {
  const mode = String(base.mode ?? base.headline ?? "uniform"); // "headline": the mode of older runs
  const f = (v: number | null | undefined) => (v == null ? "not recorded" : fmt2(v, 3));
  return `Reported mode (${mode}): net percentile ${f(base.net_percentile)}, p ${f(base.p_net)}; Sharpe percentile ${f(base.sharpe_percentile)}, p ${f(base.p_sharpe)}; ${base.draws ?? "not recorded"} draws, seed ${base.seed ?? "not recorded"}.`;
}

const cell = (r: BaselineRow, v: number | null) => (r.measure === "net" ? cellUsd(v) : cellNum(v, 3));
const COLS: Col<BaselineRow>[] = [
  { key: "mode", label: "mode", cell: (r) => r.mode },
  { key: "measure", label: "measure", cell: (r) => r.measure },
  { key: "overlaps", label: "overlaps", num: true, cell: (r) => cellInt(r.overlaps) },
  { key: "strategy", label: "strategy", num: true, cell: (r) => cell(r, r.strategy) },
  { key: "percentile", label: "percentile", num: true, cell: (r) => cellNum(r.percentile, 3) },
  { key: "p", label: "p", num: true, cell: (r) => cellNum(r.p, 3) },
  { key: "mean", label: "mean", num: true, cell: (r) => cell(r, r.mean) },
  { key: "sd", label: "sd", num: true, cell: (r) => cell(r, r.sd) },
  { key: "q05", label: "q05", num: true, cell: (r) => cell(r, r.q05) },
  { key: "q50", label: "q50", num: true, cell: (r) => cell(r, r.q50) },
  { key: "q95", label: "q95", num: true, cell: (r) => cell(r, r.q95) },
];

export function Baseline({ base, hist }: { base: BaselineSuite | null | undefined; hist: SuiteDoc["baseline_hist"] | undefined }) {
  if (!base) return <Panel title="Random-entry baseline"><Empty /></Panel>;
  const rows = baselineRows(base);
  const bins = hist && hist.counts.length ? histBins(hist) : [];
  const lo = bins[0]?.lo ?? 0;
  const hi = bins[bins.length - 1]?.hi ?? 0;
  const net = hist?.strategy_net_cents ?? null;
  const marker = net == null ? undefined : { value: Math.min(Math.max(net, lo), hi), label: `strategy ${money(net, { decimals: 0 })}${net < lo || net > hi ? " (off range)" : ""}` };
  return (
    <Panel title="Random-entry baseline">
      <p className="caption" data-testid="baseline-line">{baselineLine(base)}</p>
      {rows.length ? <DataTable rows={rows} cols={COLS} label="Baseline per mode" rowKey={(r) => `${r.mode}${r.measure}`} /> : <Empty>No per-mode table in this run.</Empty>}
      <p className="caption">percentile: share of draws strictly below plus half the ties; p = (1 + #draws at or above the strategy) / (draws + 1).</p>
      {bins.length ? (
        <>
          <Histogram bins={bins} height={200} marker={marker} />
          <p className="caption">{`${hist?.mode ?? "reported-mode"} draws' net (USD); the strategy netted ${net == null ? "not recorded" : money(net, { decimals: 2 })}.`}</p>
        </>
      ) : <p className="caption">baseline_draws is not present: no histogram.</p>}
    </Panel>
  );
}
