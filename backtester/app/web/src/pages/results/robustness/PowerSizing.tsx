import type { SizingRule, SizingSuite } from "../../../api/types";
import { cellInt, cellNum, cellPct, cellText, cellUsd } from "../../../components/cells";
import { DataTable, type Col } from "../../../components/DataTable";
import { Empty, NotRecorded, Panel } from "../../../components/ui";
import { money } from "../../../lib/format";

const isMap = (v: unknown): v is Record<string, unknown> => typeof v === "object" && v !== null && !Array.isArray(v);

/** One value of the power table: money fields in cents print as dollars, everything else as stored. */
function powerValue(key: string, v: unknown) {
  if (v === null || v === undefined) return <NotRecorded />;
  if (typeof v === "number" && key.endsWith("_cents")) return money(v, { decimals: 2 });
  if (typeof v === "number") return Number.isInteger(v) ? String(v) : v.toFixed(4);
  return cellText(v);
}

export function PowerPanel({ power }: { power: Record<string, unknown> | null | undefined }) {
  if (!isMap(power)) return <Panel title="Power"><Empty /></Panel>;
  const rows = Object.entries(power).filter(([k]) => k !== "detail");
  const detail = power.detail;
  return (
    <Panel title="Power">
      <table className="tbl small kv" aria-label="Power">
        <tbody>
          {rows.map(([k, v]) => (
            <tr key={k}><td className="muted">{k}</td><td className="num right">{powerValue(k, v)}</td></tr>
          ))}
        </tbody>
      </table>
      <p className="caption">Realized: the run's own trades per year, sd, skew and kurtosis; N is the run's.</p>
      {detail != null ? (
        <details className="fold" data-testid="power-detail">
          <summary>Power detail</summary>
          <pre className="code-box json">{JSON.stringify(detail, null, 2)}</pre>
        </details>
      ) : null}
    </Panel>
  );
}

interface RuleRow extends SizingRule {
  rule: string;
}
const RULE_COLS: Col<RuleRow>[] = [
  { key: "rule", label: "rule", cell: (r) => r.rule },
  { key: "net", label: "net", num: true, cell: (r) => cellUsd(r.net_cents, { sign: true }) },
  { key: "sharpe", label: "Sharpe", num: true, cell: (r) => cellNum(r.sharpe_annual) },
  { key: "dd", label: "max drawdown", num: true, cell: (r) => cellUsd(r.max_drawdown_cents == null ? null : -Math.abs(r.max_drawdown_cents)) },
  { key: "maxc", label: "max contracts", num: true, cell: (r) => cellInt(r.max_contracts) },
  { key: "taken", label: "trades taken", num: true, cell: (r) => cellInt(r.trades_taken) },
  { key: "capped", label: "share capped", num: true, cell: (r) => cellPct(r.share_capped) },
  { key: "floor", label: "floor breached", cell: (r) => (r.floor_breached == null ? <NotRecorded /> : r.floor_breached ? "yes" : "no") },
];

interface KellyRow extends RuleRow {
  fraction: number | null;
}
export function kellyRows(kelly: Record<string, unknown> | null | undefined): KellyRow[] {
  if (!isMap(kelly)) return [];
  return Object.entries(kelly)
    .filter((e): e is [string, Record<string, unknown>] => isMap(e[1]))
    .map(([rule, v]) => ({ ...(v as SizingRule), rule, fraction: typeof v.fraction === "number" ? v.fraction : null }));
}

const KELLY_COLS: Col<KellyRow>[] = [
  { key: "rule", label: "Kelly rule", cell: (r) => r.rule },
  { key: "fraction", label: "fraction", num: true, cell: (r) => cellNum(r.fraction, 4) },
  ...(RULE_COLS.slice(1) as Col<KellyRow>[]),
];

export function SizingPanel({ sizing }: { sizing: SizingSuite | null | undefined }) {
  if (!sizing) return <Panel title="Sizing and Kelly"><Empty /></Panel>;
  const rules: RuleRow[] = Object.entries(sizing.rules ?? {}).map(([rule, v]) => ({ rule, ...v }));
  const kelly = kellyRows(sizing.kelly);
  const flag = isMap(sizing.kelly) ? sizing.kelly.flag : null;
  return (
    <Panel title="Sizing and Kelly">
      <p className="caption">
        {`Plan ${sizing.plan ?? "(none)"}: drawdown ${money(sizing.drawdown_cents, { decimals: 0 })}, daily loss ${money(sizing.daily_loss_cents, { decimals: 0 })}, cap ${sizing.cap_contracts ?? "not recorded"} contracts, risk from ${sizing.risk_source ?? "not recorded"}. ${sizing.approximation ?? ""}`}
      </p>
      {rules.length ? <DataTable rows={rules} cols={RULE_COLS} label="Sizing rules" rowKey={(r) => r.rule} /> : <Empty>No sizing rules in this run.</Empty>}
      {kelly.length ? (
        <>
          <DataTable rows={kelly} cols={KELLY_COLS} label="Kelly" rowKey={(r) => r.rule} />
          <p className="caption">{`Kelly: ${typeof flag === "string" ? flag : "not recorded"}.`}</p>
        </>
      ) : null}
    </Panel>
  );
}
