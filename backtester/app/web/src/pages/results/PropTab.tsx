import { useState } from "react";
import type { PlanRow, PropDoc, RuleRoomRow, RunResult } from "../../api/types";
import { BreachBar, Meter } from "../../components/SvgCharts";
import { Empty, ErrorBox, KeyValueTable, NotRecorded, Panel } from "../../components/ui";
import { BREACH_LABELS, fmt2, fmtPct, fmtUSD, money, signClass } from "../../lib/format";
import type { Loaded } from "../../lib/hooks";
import { useRegistry } from "../../lib/registry";
import { PropDetail } from "./PropDetail";

export function bestPlan(plans: PlanRow[]): PlanRow | null {
  const ok = plans.filter((p) => p.p_pass !== null && p.p_pass !== undefined);
  return ok.length ? ok.reduce((a, b) => ((b.p_pass ?? 0) > (a.p_pass ?? 0) ? b : a)) : null;
}

/** 95% interval of the pass rate from its Monte Carlo SE (given the day pool). */
export function passCi(p: PlanRow): string | null {
  if (p.p_pass === null || p.p_pass_se === null || p.p_pass === undefined || p.p_pass_se === undefined) return null;
  const lo = Math.max(0, p.p_pass - 1.96 * p.p_pass_se) * 100;
  const hi = Math.min(1, p.p_pass + 1.96 * p.p_pass_se) * 100;
  return `95% CI ${lo.toFixed(1)}-${hi.toFixed(1)}%`;
}

export function topBreach(ends: Record<string, number> | null): string | null {
  const entries = Object.entries(ends ?? {}).filter(([k, v]) => k !== "pass" && v > 0);
  const total = Object.values(ends ?? {}).reduce((s, v) => s + v, 0);
  if (!entries.length || !total) return null;
  const [k, v] = entries.sort((a, b) => b[1] - a[1])[0]!;
  return `${BREACH_LABELS[k] ?? k} ${Math.round((v / total) * 100)}%`;
}

export function PlanCard({ plan, best, selected, onSelect }: { plan: PlanRow; best: boolean; selected: boolean; onSelect: () => void }) {
  const ci = passCi(plan);
  const top = topBreach(plan.eval_ends);
  return (
    <article className={`plan-card${best ? " best" : ""}${selected ? " selected" : ""}`} data-testid="plan-card" aria-label={plan.plan}>
      <button className="plan-name" onClick={onSelect} aria-pressed={selected}>{plan.plan}</button>
      <div className="label">pass rate</div>
      <div className="big num">{fmtPct(plan.p_pass, 1)}</div>
      <div className="caption">{ci ?? "interval not recorded"}</div>
      <div className="label">EV per purchase</div>
      <div className={`big num ${signClass(plan.ev_per_purchase_cents)}`}>{money(plan.ev_per_purchase_cents, { decimals: 2, sign: true })}</div>
      <table className="tbl kv small">
        <tbody>
          <tr><td className="muted">eval price</td><td className="num right">{plan.eval_price_cents == null ? <NotRecorded /> : money(plan.eval_price_cents, { decimals: 0 })}</td></tr>
          <tr><td className="muted">mean payouts</td><td className="num right" data-testid="payouts">{plan.payout_count == null ? <NotRecorded /> : fmt2(plan.payout_count)}</td></tr>
          <tr><td className="muted">median days to pass</td><td className="num right">{plan.days_to_pass_median == null ? <NotRecorded /> : plan.days_to_pass_median}</td></tr>
        </tbody>
      </table>
      <div className="label">why evaluations fail</div>
      <BreachBar ends={plan.eval_ends} width="100%" />
      <div className="caption">{top ? `top reason: ${top}` : null}</div>
    </article>
  );
}

const RULE_FMT: Record<RuleRoomRow["unit"], (v: number) => string> = {
  cents: (v) => fmtUSD(v, { decimals: 0 }),
  pct: (v) => `${v}%`,
  days: (v) => `${v} d`,
};
function roomLine(r: RuleRoomRow): string {
  const left = r.limit - r.used;
  const f = RULE_FMT[r.unit];
  const tag = r.tag ? `${r.tag}: ` : "";
  return left >= 0 ? `${tag}room left ${f(left)}` : `${tag}over the limit by ${f(-left)}`;
}

export function RuleRoom({ plan }: { plan: PlanRow }) {
  const rows = plan.rule_room;
  return (
    <Panel title={`Rule room: ${plan.plan}, one sample path (not a forecast)`}>
      {rows && rows.length ? (
        rows.map((r) => (
          <div key={r.key}>
            <Meter label={r.label} used={r.used} limit={r.limit} fmt={RULE_FMT[r.unit]} warnAt={0.5} goal={r.key === "profit_target"} />
            <div className="caption">{roomLine(r)}</div>
          </div>
        ))
      ) : (
        <Empty>Rule room is not recorded for this plan: pfb prop keeps no sample path.</Empty>
      )}
    </Panel>
  );
}

export function RealEdge({ run, plans }: { run: RunResult; plans: PlanRow[] }) {
  const { registry } = useRegistry();
  const best = bestPlan(plans);
  const baseline = run.baseline;
  const power = run.power;
  return (
    <Panel title="Is the edge real?">
      <div className="row">
        <div>
          <div className="label">deflated Sharpe</div>
          <div className="big num" data-testid="dsr-big">{fmt2(run.dsr)}</div>
          <div className="caption">{`at N ${run.n}`}</div>
        </div>
        <KeyValueTable
          rows={[
            ["Sharpe", fmt2(run.sharpe)],
            ["PSR", fmt2(run.psr)],
            ["Benchmark Sharpe (SR0 at N " + registry.n + ")", registry.dsr_bar?.sr0_annual == null ? "n/a" : fmt2(registry.dsr_bar.sr0_annual)],
            ["Baseline net percentile", baseline ? `${Math.round(baseline.net_percentile * 100)}% (p ${baseline.p_net.toFixed(3)})` : "n/a"],
            ["Power", power ? `${power.passed ? "passed" : "not passed"} (min edge ${money(power.realized_min_edge_cents, { decimals: 2 })}, realized ${money(power.realized_edge_cents, { decimals: 2 })})` : "n/a"],
            ["Best plan", best ? `${best.plan}: ${fmtPct(best.p_pass, 1)}` : "n/a"],
          ]}
        />
      </div>
      <p className="caption">{`Deflated Sharpe 0 to 1 is the run's value at the N it began at; the benchmark is the bar at today's N.`}</p>
    </Panel>
  );
}

export function PropTab({ run, prop }: { run: RunResult; prop: Loaded<PropDoc> }) {
  const [picked, setPicked] = useState<string | null>(null);
  if (prop.error) return <ErrorBox error={prop.error} />;
  if (prop.loading || !prop.data) return <p className="muted" role="status">Loading prop plans...</p>;
  const plans = prop.data.plans;
  if (!plans.length) return <Empty>Prop plans are off or not applicable for this run (no plan output).</Empty>;
  const best = bestPlan(plans);
  const selected = plans.find((p) => p.plan === picked) ?? best ?? plans[0]!;
  const warnings = Object.entries(prop.data.warnings_by_plan ?? {}).filter(([, w]) => w.length);
  return (
    <div className="col">
      <div className="plan-grid">
        {plans.map((p) => (
          <PlanCard key={`${p.firm}/${p.plan}`} plan={p} best={p === best} selected={p === selected} onSelect={() => setPicked(p.plan)} />
        ))}
      </div>
      <div className="row two">
        <RuleRoom plan={selected} />
        <RealEdge run={run} plans={plans} />
      </div>
      {warnings.length ? (
        <Panel title="Plan warnings">
          {warnings.flatMap(([plan, list]) => list.map((w) => <p key={plan + w} className="warnline"><i className="dot warn" />{`${plan}: ${w}`}</p>))}
        </Panel>
      ) : null}
      <PropDetail prop={prop.data} />
    </div>
  );
}
