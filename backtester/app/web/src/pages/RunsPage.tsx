import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Empty, ErrorBox, Pill } from "../components/ui";
import { useApi } from "../lib/context";
import { money, signClass } from "../lib/format";
import { useLoad } from "../lib/hooks";
import { useRegistry } from "../lib/registry";

const KINDS = ["all", "trial", "synthetic", "engine_check"] as const;
const VERDICTS = ["all", "completed", "plateau", "spike", "failed", "open"] as const;
const KIND_LABEL: Record<string, string> = { all: "All", trial: "Trial", synthetic: "Synthetic", engine_check: "Check" };
const FREE = new Set(["synthetic", "engine_check"]);

function verdictTone(v: string): string {
  if (v === "plateau" || v === "completed" || v === "ok") return v === "plateau" ? "gain" : "";
  if (v === "failed" || v === "spike") return "loss";
  if (v === "open") return "accent";
  return "";
}

export function RunsPage() {
  const api = useApi();
  const { registry } = useRegistry();
  const navigate = useNavigate();
  const runs = useLoad(() => api.runs(), []);
  const [kind, setKind] = useState<(typeof KINDS)[number]>("all");
  const [verdict, setVerdict] = useState<(typeof VERDICTS)[number]>("all");
  const [text, setText] = useState("");
  const rows = useMemo(() => {
    const q = text.trim().toLowerCase();
    return (runs.data?.rows ?? []).filter((r) => (kind === "all" || r.kind === kind) && (verdict === "all" || r.verdict === verdict) && (!q || `${r.strategy ?? ""} ${r.run_id}`.toLowerCase().includes(q)));
  }, [runs.data, kind, verdict, text]);
  if (runs.error) return <ErrorBox error={runs.error} />;
  const open = Array.isArray(registry.open_runs) ? registry.open_runs : [];
  return (
    <div className="col">
      <div className="row filters">
        <div className="seg" role="group" aria-label="Kind">
          {KINDS.map((k) => (
            <button key={k} className={kind === k ? "on" : ""} aria-pressed={kind === k} onClick={() => setKind(k)}>{KIND_LABEL[k]}</button>
          ))}
        </div>
        <label className="sr">Verdict<select value={verdict} onChange={(e) => setVerdict(e.target.value as (typeof VERDICTS)[number])} aria-label="Verdict">
          {VERDICTS.map((v) => <option key={v} value={v}>{v === "all" ? "any verdict" : v}</option>)}
        </select></label>
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder="filter by strategy" aria-label="Filter by strategy" />
        {open.length ? <button className="btn" onClick={() => { setVerdict("open"); setKind("all"); }}>{`Open or crashed (${open.length})`}</button> : null}
      </div>
      {runs.loading || !runs.data ? <p className="muted" role="status">Loading runs...</p> : rows.length === 0 ? <Empty>No run matches these filters.</Empty> : (
        <table className="tbl" aria-label="Runs">
          <thead><tr><th>run id</th><th>date</th><th>strategy</th><th>kind</th><th>root</th><th className="num">net</th><th className="num">trades</th><th>verdict</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.run_id} className="clickable" tabIndex={0} onClick={() => navigate(`/runs/${encodeURIComponent(r.run_id)}/prop`)} onKeyDown={(e) => { if (e.key === "Enter") navigate(`/runs/${encodeURIComponent(r.run_id)}/prop`); }}>
                <td className="mono">{r.run_id}</td>
                <td className="mono">{r.date}</td>
                <td>{r.strategy ?? "n/a"}</td>
                <td>{r.kind}{FREE.has(r.kind) ? <span className="muted"> free</span> : null}</td>
                <td>{r.root ?? "n/a"}</td>
                <td className={`num ${signClass(r.net_cents)}`}>{money(r.net_cents, { decimals: 2, sign: true })}</td>
                <td className="num">{r.trades ?? "n/a"}</td>
                <td><Pill tone={verdictTone(r.verdict)}>{r.verdict}</Pill></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="caption">{`${rows.length} of ${runs.data?.total ?? 0} runs listed; N ${registry.n} trials counted. A verdict is open or failed, else the neighbourhood verdict, else completed.`}</p>
    </div>
  );
}
