import { useMemo } from "react";
import { Link } from "react-router-dom";
import type { NeighbourhoodDoc, NeighbourMember, RunResult } from "../../../api/types";
import { cellNum, cellText, cellUsd } from "../../../components/cells";
import { DataTable, type Col } from "../../../components/DataTable";
import { Empty, Panel } from "../../../components/ui";
import { useApi } from "../../../lib/context";
import { useLoad } from "../../../lib/hooks";

interface MemberRow {
  role: string;
  runId: string | null;
  params: unknown;
  net: number | null;
  sharpe: number | null;
}

export function memberIds(doc: NeighbourhoodDoc | null | undefined): string[] {
  const all = [doc?.centre, ...(doc?.neighbours ?? [])].map((m) => m?.run_id).filter((x): x is string => typeof x === "string");
  return [...new Set(all)];
}

export function memberRows(doc: NeighbourhoodDoc, results: Record<string, RunResult | null>): MemberRow[] {
  const members: [string, NeighbourMember | null | undefined][] = [["centre", doc.centre], ...(doc.neighbours ?? []).map((m): [string, NeighbourMember] => ["neighbour", m])];
  return members.map(([role, m]) => {
    const r = m?.run_id ? results[m.run_id] : null;
    return { role, runId: m?.run_id ?? null, params: m?.params, net: r?.net_cents ?? m?.net_cents ?? null, sharpe: r?.sharpe ?? m?.sharpe_annual ?? null };
  });
}

const COLS: Col<MemberRow>[] = [
  { key: "role", label: "role", cell: (r) => r.role },
  { key: "run", label: "run id", cell: (r) => (r.runId ? <Link to={`/runs/${encodeURIComponent(r.runId)}/metrics`}>{r.runId}</Link> : cellText(null)) },
  { key: "params", label: "params", cell: (r) => cellText(r.params) },
  { key: "net", label: "net", num: true, cell: (r) => cellUsd(r.net, { sign: true }) },
  { key: "sharpe", label: "Sharpe", num: true, cell: (r) => cellNum(r.sharpe) },
];

function Members({ doc }: { doc: NeighbourhoodDoc }) {
  const api = useApi();
  const ids = useMemo(() => memberIds(doc), [doc]);
  // The member's net and Sharpe come from its own result; a member that cannot be read prints "not recorded".
  const results = useLoad(async () => {
    const out: Record<string, RunResult | null> = {};
    await Promise.all(ids.map(async (id) => { out[id] = await api.run(id).catch(() => null); }));
    return out;
  }, [ids.join("|")]);
  const rows = memberRows(doc, results.data ?? {});
  return <DataTable rows={rows} cols={COLS} label="Neighbourhood members" rowKey={(r, i) => `${r.role}${i}`} />;
}

export function NeighbourhoodPanel({ doc, run }: { doc: NeighbourhoodDoc | null | undefined; run: RunResult }) {
  const v = doc?.verdict;
  if (!doc) {
    const c = run.neighbourhood;
    return (
      <Panel title="Neighbourhood">
        {c ? <p className="caption">{`Verdict ${c.verdict}${c.ratio == null ? "" : `, ratio ${c.ratio.toFixed(2)}`}; the member table is not recorded for this run.`}</p> : <Empty>No neighbourhood.json: this run is not the centre of a neighbourhood run.</Empty>}
      </Panel>
    );
  }
  return (
    <Panel title="Neighbourhood">
      <p data-testid="nbh-line">
        {`Verdict: ${v?.verdict ?? "not recorded"}, ratio ${v?.ratio == null ? "not recorded" : v.ratio.toFixed(2)} (mean neighbour Sharpe / centre Sharpe), ${v?.n_same_sign ?? "not recorded"} same sign, ${v?.n_other_sign ?? "not recorded"} other sign.`}
      </p>
      <Members doc={doc} />
      <p className="caption">{`N ${doc.n_before ?? "not recorded"} before, ${doc.n_after ?? "not recorded"} after the set.`}</p>
    </Panel>
  );
}
