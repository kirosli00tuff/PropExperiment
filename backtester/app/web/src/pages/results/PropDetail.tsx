import type { MatrixRow, PlanRow, PropDoc, PropMatrix } from "../../api/types";
import { cellInt, cellNum, cellText, cellUsd, cellWithSe } from "../../components/cells";
import { DataTable, type Col } from "../../components/DataTable";
import { Empty, NotRecorded, Panel } from "../../components/ui";
import { fmtPct, money } from "../../lib/format";

const PLAN_COLS: Col<PlanRow>[] = [
  { key: "firm", label: "firm", cell: (r) => r.firm },
  { key: "plan", label: "plan", cell: (r) => r.plan },
  { key: "status", label: "status", cell: (r) => cellText(r.status) },
  { key: "p_pass", label: "p_pass (SE)", num: true, cell: (r) => cellWithSe(r.p_pass, r.p_pass_se) },
  { key: "d50", label: "median days to pass", num: true, cell: (r) => cellNum(r.days_to_pass_median, 0) },
  { key: "d90", label: "p90 days to pass", num: true, cell: (r) => cellNum(r.days_to_pass_p90, 0) },
  { key: "ev", label: "EV per purchase (SE)", num: true, cell: (r) => (r.ev_per_purchase_cents == null ? <NotRecorded /> : `${money(r.ev_per_purchase_cents, { decimals: 2, sign: true })}${r.ev_se_cents == null ? "" : ` (${money(r.ev_se_cents, { decimals: 2 })})`}`) },
  { key: "cost", label: "cost per attempt", num: true, cell: (r) => cellUsd(r.cost_per_attempt_cents) },
  { key: "fev", label: "funded EV", num: true, cell: (r) => cellUsd(r.funded_ev_cents, { sign: true }) },
  { key: "breach", label: "P(breach before first payout)", num: true, cell: (r) => cellNum(r.p_breach_before_first_payout, 3) },
  { key: "paths", label: "paths", num: true, cell: (r) => cellInt(r.paths) },
  { key: "seed", label: "seed", num: true, cell: (r) => cellInt(r.seed) },
  { key: "stress", label: "stress ticks", num: true, cell: (r) => cellInt(r.stress_ticks) },
];

const MATRIX_COLS: Col<MatrixRow>[] = [
  { key: "firm", label: "firm", cell: (r) => r.firm },
  { key: "plan", label: "plan", cell: (r) => r.plan },
  { key: "size", label: "size", cell: (r) => cellText(r.size) },
  { key: "status", label: "status", cell: (r) => cellText(r.status) },
  { key: "p_pass", label: "p_pass (SE)", num: true, cell: (r) => cellWithSe(r.p_pass, r.p_pass_se) },
  { key: "d50", label: "days median", num: true, cell: (r) => cellNum(r.days_to_pass_median, 0) },
  { key: "ev", label: "EV per purchase", num: true, cell: (r) => cellUsd(r.ev_per_purchase_cents, { sign: true }) },
  { key: "reason", label: "reason", cell: (r) => (r.reason ? r.reason : "") },
];

const MATRIX_META = ["n_paths", "seed", "generator", "mean_block", "stress_ticks", "n_plans", "n_ok", "n_skipped"] as const;

export function matrixMeta(m: PropMatrix): string {
  const flat = m as unknown as Record<string, unknown>;
  const meta = m.meta ?? {};
  return MATRIX_META.filter((k) => meta[k] !== undefined || flat[k] !== undefined).map((k) => `${k} ${String(meta[k] ?? flat[k])}`).join(", ");
}

/** warnings of one plan row: its own list, else the by-plan map the server also sends. */
export function planWarnings(p: PlanRow, byPlan: PropDoc["warnings_by_plan"]): string[] {
  if (p.warnings?.length) return p.warnings;
  return byPlan?.[`${p.firm}/${p.plan}`] ?? byPlan?.[p.plan] ?? [];
}

type PivotRow = Record<string, string | number | null>;

/** Pivot columns are the plans; the cell formatter is the metric's (pass rate or cents). */
export function Pivot({ rows, label, fmt }: { rows: PivotRow[] | null | undefined; label: string; fmt: (v: number) => string }) {
  if (!rows?.length) return <Empty />;
  const plans = [...new Set(rows.flatMap((r) => Object.keys(r)).filter((k) => k !== "firm"))];
  const cols: Col<PivotRow>[] = [
    { key: "firm", label: "firm", cell: (r) => String(r.firm ?? "") },
    ...plans.map((p): Col<PivotRow> => ({ key: p, label: p, num: true, cell: (r) => (typeof r[p] === "number" ? fmt(r[p] as number) : <NotRecorded />) })),
  ];
  return <DataTable rows={rows} cols={cols} label={label} rowKey={(r, i) => `${r.firm}${i}`} testId={`pivot-${label}`} />;
}

export function MatrixSection({ matrix }: { matrix: PropMatrix | null | undefined }) {
  if (!matrix) return <Panel title="Firm-by-plan matrix"><Empty>No prop_matrix.json for this run: off or not applicable.</Empty></Panel>;
  const rows = matrix.rows ?? [];
  return (
    <Panel title="Firm-by-plan matrix">
      <p className="caption" data-testid="matrix-meta">{matrixMeta(matrix) || "Matrix settings are not recorded."}</p>
      {rows.length ? <DataTable rows={rows} cols={MATRIX_COLS} label="Matrix rows" rowKey={(r, i) => `${r.firm}${r.plan}${i}`} /> : <Empty>The matrix has no rows.</Empty>}
      <div className="row two pivots">
        <div>
          <div className="h3">Pass probability (firm by plan)</div>
          <Pivot rows={matrix.pivot_p_pass} label="p_pass" fmt={(v) => fmtPct(v, 1)} />
        </div>
        <div>
          <div className="h3">EV per purchase, USD (firm by plan)</div>
          <Pivot rows={matrix.pivot_ev} label="ev" fmt={(v) => money(v, { decimals: 0, sign: true })} />
        </div>
      </div>
      {matrix.se_scope ? <p className="caption">{matrix.se_scope}</p> : null}
    </Panel>
  );
}

export function PropDetail({ prop }: { prop: PropDoc }) {
  const plans = prop.plans;
  const warned = plans.map((p) => ({ p, w: planWarnings(p, prop.warnings_by_plan) })).filter((x) => x.w.length);
  return (
    <section className="col" aria-label="Prop detail" data-testid="prop-detail">
      <h2 className="section-title">Prop detail</h2>
      <Panel title="Plans run on this run">
        <DataTable rows={plans} cols={PLAN_COLS} label="Plans" rowKey={(r) => `${r.firm}/${r.plan}`} testId="plans-table" />
        <p className="caption">p_pass and EV per purchase with their Monte Carlo SEs; money in USD; days are trading days. Every SE is given the day pool; it says nothing about how well the history represents the strategy.</p>
        {warned.map(({ p, w }) => (
          <details key={`${p.firm}/${p.plan}`} className="fold">
            <summary>{`Warnings: ${p.firm}/${p.plan} (${w.length})`}</summary>
            {w.map((x) => <p key={x} className="warnline"><i className="dot warn" />{x}</p>)}
          </details>
        ))}
      </Panel>
      <MatrixSection matrix={prop.matrix} />
    </section>
  );
}
