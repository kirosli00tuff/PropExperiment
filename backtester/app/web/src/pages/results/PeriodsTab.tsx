import type { AnalysisDoc, BreakdownRow, SuiteDoc } from "../../api/types";
import { BarChart, Heatmap, LineChart, type BarDatum, type HeatCell } from "../../components/SvgCharts";
import { cellInt, cellNum, cellUsd } from "../../components/cells";
import { DataTable, type Col } from "../../components/DataTable";
import { Empty, ErrorBox, Panel } from "../../components/ui";
import type { Loaded } from "../../lib/hooks";

export function breakdownBars(rows: BreakdownRow[] | undefined, label: (b: string | number) => string = String): BarDatum[] {
  return (rows ?? []).map((r) => ({ label: label(r.bucket), value: r.net_cents }));
}
export function monthCells(rows: AnalysisDoc["by_month"]): HeatCell[] {
  return (rows ?? []).map((r) => ({ year: Number(r.month.slice(0, 4)), month: Number(r.month.slice(5, 7)), value: r.net_cents }));
}

const TERCILE_COLS: Col<BreakdownRow>[] = [
  { key: "bucket", label: "tercile", cell: (r) => String(r.bucket) },
  { key: "days", label: "days", num: true, cell: (r) => cellInt(r.days) },
  { key: "trades", label: "trades", num: true, cell: (r) => cellInt(r.trades) },
  { key: "net", label: "net", num: true, cell: (r) => cellUsd(r.net_cents, { sign: true }) },
  { key: "sharpe", label: "Sharpe", num: true, cell: (r) => cellNum(r.sharpe_annual) },
];

export function PeriodsTab({ suite, analysis }: { suite: Loaded<SuiteDoc>; analysis: Loaded<AnalysisDoc> }) {
  if (suite.error) return <ErrorBox error={suite.error} />;
  if (suite.loading || analysis.loading) return <p className="muted" role="status">Loading periods...</p>;
  const bd = suite.data?.breakdowns;
  const months = monthCells(analysis.data?.by_month ?? null);
  const rolling = suite.data?.rolling_sharpe ?? [];
  return (
    <div className="col">
      <Panel title="By month (net, USD)">
        {months.length ? <Heatmap cells={months} /> : <Empty>The by-month grid is off or not applicable for this run.</Empty>}
      </Panel>
      <div className="row three">
        <Panel title="By year">{bd?.by_year?.length ? <BarChart data={breakdownBars(bd.by_year)} showValues /> : <Empty />}</Panel>
        <Panel title="By weekday">{bd?.by_weekday?.length ? <BarChart data={breakdownBars(bd.by_weekday)} showValues /> : <Empty />}</Panel>
        <Panel title="By CT hour of entry">{bd?.by_entry_hour_ct?.length ? <BarChart data={breakdownBars(bd.by_entry_hour_ct, (b) => `${String(b).padStart(2, "0")}:00`)} showValues /> : <Empty />}</Panel>
      </div>
      <Panel title="By volatility tercile of the day">
        {bd?.by_vol_tercile?.length ? (
          <>
            <DataTable rows={bd.by_vol_tercile} cols={TERCILE_COLS} label="By volatility tercile" rowKey={(r) => String(r.bucket)} testId="vol-tercile" />
            <p className="caption">Descriptive: terciles of the same day's range, so the split uses information from the day itself.</p>
          </>
        ) : <Empty />}
      </Panel>
      <Panel title="Rolling Sharpe (63 and 252 days)">
        {rolling.length ? (
          <LineChart
            labels={rolling.map((r) => r.trade_date)}
            series={[
              { name: "63 days", colour: "var(--accent)", values: rolling.map((r) => r.sharpe_63) },
              { name: "252 days", colour: "var(--warn)", values: rolling.map((r) => r.sharpe_252) },
            ]}
          />
        ) : <Empty />}
      </Panel>
      <p className="caption">Descriptive only: these views never feed a selection.</p>
    </div>
  );
}
