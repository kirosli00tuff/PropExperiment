import type { WalkFold, WalkForwardSuite, WalkPairs } from "../../../api/types";
import { cellInt, cellNum, cellText, cellUsd } from "../../../components/cells";
import { DataTable, type Col } from "../../../components/DataTable";
import { Empty, Panel } from "../../../components/ui";

const COLS: Col<WalkFold>[] = [
  { key: "fold", label: "fold", cell: (r) => r.fold },
  { key: "first", label: "first", cell: (r) => cellText(r.first) },
  { key: "last", label: "last", cell: (r) => cellText(r.last) },
  { key: "days", label: "days", num: true, cell: (r) => cellInt(r.days) },
  { key: "trades", label: "trades", num: true, cell: (r) => cellInt(r.trades) },
  { key: "net", label: "net", num: true, cell: (r) => cellUsd(r.net_cents, { sign: true }) },
  { key: "sharpe", label: "Sharpe", num: true, cell: (r) => cellNum(r.sharpe_annual) },
];

const f = (v: number | null | undefined) => (v == null ? "not recorded" : v.toFixed(2));

export function pairsLine(name: string, p: WalkPairs | undefined): string {
  return `${name}: same-sign share ${f(p?.same_sign_share)}, mean OOS / IS Sharpe ${f(p?.mean_oos_over_is)} over ${p?.n_pairs_scored ?? "not recorded"} pairs.`;
}

export function WalkForward({ wf }: { wf: WalkForwardSuite | null | undefined }) {
  if (!wf) return <Panel title="Walk-forward folds"><Empty /></Panel>;
  const pairs = [...(wf.anchored?.pairs ?? []).map((p) => ({ kind: "anchored", ...p })), ...(wf.rolling?.pairs ?? []).map((p) => ({ kind: "rolling", ...p }))];
  return (
    <Panel title="Walk-forward folds">
      <p className="caption" data-testid="wf-line">
        {`${wf.n_folds ?? "not recorded"} folds over ${wf.n_days ?? "not recorded"} days; Sharpe spread ${f(wf.sharpe_spread)} (min ${f(wf.sharpe_min)}, max ${f(wf.sharpe_max)}); positive folds ${wf.positive_folds ?? "not recorded"}.`}
      </p>
      {wf.folds?.length ? <DataTable rows={wf.folds} cols={COLS} label="Walk-forward folds" rowKey={(r) => String(r.fold)} /> : <Empty>No fold list in this run.</Empty>}
      <p className="caption">{pairsLine("anchored", wf.anchored)}</p>
      <p className="caption">{pairsLine("rolling", wf.rolling)}</p>
      {pairs.length ? (
        <details className="fold">
          <summary>Anchored and rolling pairs</summary>
          <DataTable
            rows={pairs}
            label="Walk-forward pairs"
            rowKey={(r) => `${r.kind}${r.oos_fold}`}
            cols={[
              { key: "kind", label: "pairing", cell: (r) => r.kind },
              { key: "oos", label: "OOS fold", cell: (r) => r.oos_fold },
              { key: "is", label: "IS Sharpe", num: true, cell: (r) => cellNum(r.is_sharpe) },
              { key: "oos_s", label: "OOS Sharpe", num: true, cell: (r) => cellNum(r.oos_sharpe) },
            ]}
          />
        </details>
      ) : null}
    </Panel>
  );
}
