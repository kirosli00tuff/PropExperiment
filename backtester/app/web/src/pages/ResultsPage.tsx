import { useState } from "react";
import { Navigate, useParams } from "react-router-dom";
import type { RunResult, PlanRow } from "../api/types";
import { ErrorBox, Kpi, TabBar, type TabDef } from "../components/ui";
import { useApi } from "../lib/context";
import { fmt2, fmtPct, money, signClass } from "../lib/format";
import { useLoad } from "../lib/hooks";
import { AssumptionsTab } from "./results/AssumptionsTab";
import { ChartPanel, type ChartMode, type Focus } from "./results/ChartPanel";
import { ListTab } from "./results/ListTab";
import { MetricsTab } from "./results/MetricsTab";
import { PeriodsTab } from "./results/PeriodsTab";
import { PropTab, bestPlan } from "./results/PropTab";
import { RunSwitcher } from "./results/RunSwitcher";
import { TradesTab } from "./results/TradesTab";

// Fixed order: the prop cockpit leads (the program's question), then the rest.
export const RESULT_TABS: TabDef[] = [
  { id: "prop", label: "Prop cockpit" },
  { id: "metrics", label: "Metrics" },
  { id: "periods", label: "Periods" },
  { id: "trades", label: "Trades analysis" },
  { id: "list", label: "List of trades" },
  { id: "assumptions", label: "Assumptions" },
];

function assumedLine(run: RunResult): string {
  const b = run.begin ?? {};
  const parts: string[] = [];
  if (run.root) parts.push(run.root);
  if (b.session) parts.push(String(b.session));
  if (run.window) parts.push(`${run.window[0]} to ${run.window[1]}`);
  if (b.fees) parts.push(`fees ${String(b.fees)}`);
  if (b.cost_model) parts.push(`costs ${String(b.cost_model)}`);
  return parts.length ? `Assumed: ${parts.join(", ")}` : "Assumptions not recorded for this run.";
}

function Headline({ run, best, tab }: { run: RunResult; best: PlanRow | null; tab: string }) {
  const dd = run.max_drawdown_cents;
  return (
    <div className="kpis" data-testid="headline">
      <Kpi label="Run" value={<span className="runid" title={run.run_id}>{run.run_id}</span>} sub={<>{run.n_added == null ? `N ${run.n}` : `N ${run.n}, this run +${run.n_added}`}<RunSwitcher current={run.run_id} tab={tab} /></>} />
      <Kpi label="Net" value={money(run.net_cents, { decimals: 0 })} tone={signClass(run.net_cents)} />
      <Kpi label="Trades" value={run.trades ?? "n/a"} />
      <Kpi label="Win rate" value={fmtPct(run.win_rate, 1)} />
      <Kpi label="Sharpe" value={fmt2(run.sharpe)} />
      <Kpi label="Deflated Sharpe" value={fmt2(run.dsr)} sub={`at N ${run.n}`} testId="kpi-dsr" />
      <Kpi label="Max drawdown" value={dd == null ? "n/a" : money(-Math.abs(dd), { decimals: 0 })} tone={dd ? "loss" : ""} sub="from the running peak" />
      <Kpi label="Best plan" value={best ? fmtPct(best.p_pass, 1) : "n/a"} sub={best ? `${best.plan}, EV ${money(best.ev_per_purchase_cents, { decimals: 2, sign: true })}` : "no plan output"} />
    </div>
  );
}

export function ResultsPage() {
  const { runId = "", tab = "prop" } = useParams();
  const api = useApi();
  const run = useLoad(() => api.run(runId), [runId]);
  const equity = useLoad(() => api.equity(runId), [runId]);
  const prop = useLoad(() => api.prop(runId), [runId]);
  const suite = useLoad(() => api.suite(runId), [runId]);
  const analysis = useLoad(() => api.analysis(runId), [runId]);
  const [mode, setMode] = useState<ChartMode>("equity");
  const [focus, setFocus] = useState<Focus | null>(null);

  if (!RESULT_TABS.some((t) => t.id === tab)) return <Navigate to={`/runs/${encodeURIComponent(runId)}/prop`} replace />;
  if (run.error) return <ErrorBox error={run.error} />;
  if (!run.data) return <p className="muted" role="status">Loading run {runId}...</p>;
  const doc = run.data;
  const base = `/runs/${encodeURIComponent(runId)}`;
  const extra = Object.values(prop.data?.warnings_by_plan ?? {}).flat();
  return (
    <div className="col">
      <Headline run={doc} best={bestPlan(prop.data?.plans ?? [])} tab={tab} />
      <p className="caption assumed">{assumedLine(doc)}</p>
      <ChartPanel runId={runId} equity={equity} mode={mode} onMode={setMode} focus={focus} onClearFocus={() => setFocus(null)} />
      <TabBar tabs={RESULT_TABS} base={base} />
      <div className="tabbox">
        {tab === "prop" ? <PropTab run={doc} prop={prop} /> : null}
        {tab === "metrics" ? <MetricsTab run={doc} suite={suite} analysis={analysis} /> : null}
        {tab === "periods" ? <PeriodsTab suite={suite} analysis={analysis} /> : null}
        {tab === "trades" ? <TradesTab runId={runId} suite={suite} analysis={analysis} /> : null}
        {tab === "list" ? (
          <ListTab
            runId={runId}
            onPick={(t, index) => {
              setFocus({ index, trade: t });
              setMode("price");
              document.documentElement.scrollTop = 0;
            }}
          />
        ) : null}
        {tab === "assumptions" ? <AssumptionsTab run={doc} extraWarnings={extra} /> : null}
      </div>
    </div>
  );
}
