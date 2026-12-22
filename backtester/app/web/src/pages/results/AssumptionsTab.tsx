import type { RunResult } from "../../api/types";
import { Empty, KeyValueTable, NotRecorded, Panel } from "../../components/ui";
import { useApi } from "../../lib/context";
import { useState } from "react";
import { ApiError } from "../../api/client";
import { ErrorBox } from "../../components/ui";

const FACT_KEYS = ["kind", "status", "hypothesis_id", "root", "first", "last", "session", "params", "seed", "cost_model", "fees", "engine_version", "n_before", "n_after", "time_utc", "git_commit"];
const show = (v: unknown) => (v === undefined || v === null ? <NotRecorded /> : typeof v === "object" ? JSON.stringify(v) : String(v));

export function runWarnings(run: RunResult, extra: string[] = []): string[] {
  const out: string[] = [];
  for (const w of [...(run.notes ?? []), ...(run.errors ?? []), ...(run.missing ?? []).map((m) => `missing artifact: ${m}`), ...run.warnings, ...extra]) if (!out.includes(w)) out.push(w);
  return out;
}

export function AssumptionsTab({ run, extraWarnings }: { run: RunResult; extraWarnings: string[] }) {
  const api = useApi();
  const [err, setErr] = useState<ApiError | null>(null);
  const begin = run.begin ?? {};
  const warnings = runWarnings(run, extraWarnings);
  async function exportJson() {
    try {
      const doc = await api.exportRun(run.run_id);
      const url = URL.createObjectURL(new Blob([doc.text], { type: "application/json" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = `${run.run_id}.json`;
      a.click();
      URL.revokeObjectURL(url);
      setErr(null);
    } catch (e) {
      setErr(e instanceof ApiError ? e : new ApiError("Error", String(e), 0));
    }
  }
  return (
    <div className="row two">
      <div className="col">
        <Panel title="Run facts">
          <KeyValueTable rows={FACT_KEYS.map((k): [string, React.ReactNode] => [k, show(begin[k])])} />
        </Panel>
        <Panel title="Hypothesis">
          <p className="num">{run.hypothesis_id ?? "none (a check or synthetic run)"}</p>
          <p className="caption">{run.strategy ? `strategy ${run.strategy}` : "strategy not recorded"}</p>
        </Panel>
        <Panel title="Warnings">
          {warnings.length ? warnings.map((w) => <p key={w} className="warnline"><i className="dot warn" />{w}</p>) : <Empty>No warnings.</Empty>}
        </Panel>
      </div>
      <div className="col">
        <Panel title="Costs">
          {run.costs?.length ? <KeyValueTable rows={run.costs.map((c): [string, React.ReactNode] => [c.cost, c.value])} /> : <Empty>Costs are off or not applicable for this run.</Empty>}
        </Panel>
        <Panel title="Export and files" right={<button className="btn" onClick={() => void exportJson()}>Export JSON</button>}>
          {err ? <ErrorBox error={err} /> : null}
          <p className="caption">{run.saved === false ? "result.json was not saved: the export is built from the run's records." : "The saved result.json, byte for byte."}</p>
          {run.artifacts.length ? <ul className="files">{run.artifacts.map((f) => <li key={f} className="num">{f}</li>)}</ul> : <Empty>No files recorded.</Empty>}
        </Panel>
      </div>
    </div>
  );
}
