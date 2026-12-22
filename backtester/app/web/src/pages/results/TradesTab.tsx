import { useMemo } from "react";
import type { AnalysisDoc, SuiteDoc } from "../../api/types";
import { BarChart, Histogram, Scatter, binTrades } from "../../components/SvgCharts";
import { Empty, ErrorBox, Panel } from "../../components/ui";
import type { Loaded } from "../../lib/hooks";
import { breakdownBars } from "./PeriodsTab";
import { useAllTrades } from "./useTrades";

export function TradesTab({ runId, suite, analysis }: { runId: string; suite: Loaded<SuiteDoc>; analysis: Loaded<AnalysisDoc> }) {
  const trades = useAllTrades(runId);
  const points = useMemo(
    () => trades.rows.filter((t) => t.mae_ticks != null && t.mfe_ticks != null).map((t) => ({ x: Math.abs(t.mae_ticks as number), y: Math.abs(t.mfe_ticks as number), win: t.net_cents > 0 })),
    [trades.rows],
  );
  const bins = useMemo(() => binTrades(trades.rows.map((t) => t.net_cents)), [trades.rows]);
  const avg = trades.rows.length ? trades.rows.reduce((s, t) => s + t.net_cents, 0) / trades.rows.length : 0;
  const streaks = analysis.data?.streaks;
  const streakBars = streaks
    ? [...streaks.win_runs.map(([len, count]) => ({ label: `W${len}`, value: count })), ...streaks.loss_runs.map(([len, count]) => ({ label: `L${len}`, value: -count }))]
    : [];
  const bd = suite.data?.breakdowns;
  if (trades.error) return <ErrorBox error={trades.error} />;
  return (
    <div className="col">
      <div className="row three">
        <Panel title="MAE vs MFE (ticks)">
          {trades.loading ? <p className="muted">Loading trades...</p> : points.length ? <Scatter points={points} xLabel="MAE (ticks)" yLabel="MFE (ticks)" height={300} /> : <Empty>MAE and MFE are not recorded for these trades.</Empty>}
        </Panel>
        <Panel title="Trade P&L distribution">
          {trades.loading ? <p className="muted">Loading trades...</p> : <Histogram bins={bins} height={300} marker={{ value: avg, label: "avg trade" }} />}
        </Panel>
        <Panel title="Win and loss streaks">
          {streaks ? (
            <>
              <BarChart data={streakBars} showValues valueFmt={(v) => String(Math.abs(v))} height={300} />
              <p className="caption">{`Longest win ${streaks.longest_win}, longest loss ${streaks.longest_loss}, now ${streaks.current >= 0 ? `${streaks.current} wins` : `${-streaks.current} losses`}.`}</p>
            </>
          ) : <Empty>Streaks are off or not applicable for this run.</Empty>}
        </Panel>
      </div>
      {trades.total > trades.rows.length ? <p className="caption">{`Charts use the first ${trades.rows.length} of ${trades.total} trades.`}</p> : null}
      <div className="row three">
        <Panel title="By CT hour (net)">{bd?.by_entry_hour_ct?.length ? <BarChart data={breakdownBars(bd.by_entry_hour_ct, (b) => `${String(b).padStart(2, "0")}`)} showValues /> : <Empty />}</Panel>
        <Panel title="By weekday (net)">{bd?.by_weekday?.length ? <BarChart data={breakdownBars(bd.by_weekday)} showValues /> : <Empty />}</Panel>
        <Panel title="By month (net)">{analysis.data?.by_month?.length ? <BarChart data={analysis.data.by_month.map((m) => ({ label: m.month.slice(2), value: m.net_cents }))} labelEvery={3} /> : <Empty />}</Panel>
      </div>
    </div>
  );
}
