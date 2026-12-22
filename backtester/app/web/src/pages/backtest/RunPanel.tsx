import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ApiError } from "../../api/client";
import type { FirmRow, Job, Preview, StrategySaved, WindowRow } from "../../api/types";
import { Dialog, Dot, Empty, ErrorBox, Panel } from "../../components/ui";
import { useApi } from "../../lib/context";
import { money } from "../../lib/format";
import { useJob } from "../../lib/hooks";
import { useRegistry } from "../../lib/registry";
import { JobProgress } from "./JobProgress";
import { PowerSourceLine } from "./PowerSourceLine";

const asError = (e: unknown): ApiError => (e instanceof ApiError ? e : new ApiError("Error", String(e), 0));
export const planId = (f: FirmRow): string => `${f.firm}/${f.plan}`;

export function PreviewView({ preview }: { preview: Preview }) {
  const expected = preview.dry_run.refusals.filter((r) => r.expected);
  const real = preview.dry_run.refusals.filter((r) => !r.expected);
  return (
    <div className="col tight" data-testid="preview">
      {preview.power_source_run_id ? <PowerSourceLine runId={preview.power_source_run_id} /> : null}
      <div className="h3">{`Hypothesis ${preview.hypothesis_id} (${preview.rel_path})`}</div>
      <pre className="code-box toml" aria-label="Hypothesis text">{preview.text}</pre>
      <table className="tbl" aria-label="Power per window">
        <thead><tr><th>window</th><th className="num">trades used</th><th className="num">min detectable edge</th><th>power</th></tr></thead>
        <tbody>
          {preview.power.map((p) => (
            <tr key={`${p.first}${p.last}`}>
              <td className="mono">{`${p.first} to ${p.last ?? "open"}`}</td>
              <td className="num">{p.n_used ?? "n/a"}</td>
              <td className="num">{p.min_edge_cents == null ? "undetectable" : money(p.min_edge_cents, { decimals: 2 })}</td>
              <td>{p.passed == null ? "n/a" : p.passed ? "passed" : "not passed"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div>
        <Dot kind={preview.dry_run.ok ? "ok" : real.length ? "fail" : "warn"} />
        {`Dry run (nothing appended): ${preview.dry_run.ok ? "ok" : real.length ? "refused" : expected.length ? "waiting for the commit" : "did not finish"}`}
        {!preview.dry_run.ok && !preview.dry_run.refusals.length && preview.dry_run.message ? <p className="loss">{preview.dry_run.message}</p> : null}
        {real.map((r) => <p key={r.code} className="loss">{`${r.code}: ${r.reason}`}</p>)}
        {expected.map((r) => <p key={r.code} className="muted">{`${r.code} (expected before the commit): ${r.reason}`}</p>)}
      </div>
      <div className="caption">
        {preview.commit.committed.map(([rel, ok]) => <div key={rel}><Dot kind={ok ? "ok" : "warn"} />{`${rel}: ${ok ? "committed" : "not committed"}`}</div>)}
        {preview.commit.dirty.length ? <div>{`Tree not clean: ${preview.commit.dirty.slice(0, 3).join(", ")}`}</div> : null}
      </div>
      {preview.code_change ? <p className="warnline"><i className="dot warn" />{preview.code_change}</p> : null}
    </div>
  );
}

export function RunPanel({ saved, checkPassed, root, windows, picked, firms }: { saved: StrategySaved | null; checkPassed: boolean; root: string | null; windows: WindowRow[]; picked: Set<string>; firms: FirmRow[] }) {
  const api = useApi();
  const { registry, reload } = useRegistry();
  const [plans, setPlans] = useState<Set<string>>(new Set());
  const [statement, setStatement] = useState("");
  const [target, setTarget] = useState("1000");
  const [fullGrid, setFullGrid] = useState(false);
  const [events, setEvents] = useState<"off" | "on">("off");
  const [stance, setStance] = useState("");
  const [preview, setPreview] = useState<Preview | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const [committing, setCommitting] = useState(false);
  const [allowChange, setAllowChange] = useState(false);
  const [jobId, setJobId] = useState<string | null>(null);
  const { job: polled } = useJob(jobId);
  const config = firms;

  // Default plans: the first three listed, in the order the server gave them.
  useEffect(() => {
    setPlans((cur) => (cur.size || !config.length ? cur : new Set(config.slice(0, 3).map(planId))));
  }, [config]);

  // Reattach after a reload: a running trial job is shown again.
  useEffect(() => {
    let live = true;
    api.currentJob().then((c) => { if (live && c.job && c.job.kind === "trial" && c.job.state === "running") setJobId(c.job.job_id); }, () => undefined);
    return () => { live = false; };
  }, [api]);

  const trialJob: Job | null = polled && polled.kind === "trial" ? polled : null;
  const finished = trialJob !== null && trialJob.state !== "running";
  useEffect(() => { if (finished) reload(); }, [finished]); // eslint-disable-line react-hooks/exhaustive-deps

  const openWindows = windows.filter((w) => picked.has(`${w.first}|${w.last ?? ""}`));
  const missing: string[] = [];
  if (!statement.trim()) missing.push("statement");
  if (!Number.isInteger(Number(target)) || Number(target) <= 0) missing.push("target edge (whole cents)");
  if (events === "off" && !stance.trim()) missing.push("event stance (required when event costs are off)");
  if (!openWindows.length) missing.push("at least one open window");
  if (!plans.size) missing.push("at least one plan");
  const lockText = !saved ? "Locked: save a strategy first." : !checkPassed ? "Locked: a passing check (free, N unchanged) comes first." : !root ? "Locked: the SPEC names no root." : null;

  async function doPreview() {
    if (!saved) return;
    setBusy(true);
    setError(null);
    try {
      setPreview(await api.preview({ sha256: saved.sha256, windows: openWindows.map((w) => ({ first: w.first, last: w.last })), plans: [...plans], full_grid: fullGrid, statement, target_edge_cents: Number(target), event_costs: events, event_stance: stance }));
      setAllowChange(false);
    } catch (e) {
      setError(asError(e));
    } finally {
      setBusy(false);
    }
  }
  async function doCommit() {
    if (!preview) return;
    setCommitting(false);
    setBusy(true);
    try {
      const r = await api.commit(preview.preview_id);
      const state = r.commit_state ?? (r.commit !== null && typeof r.commit === "object" ? r.commit : null);
      if (!state) throw new ApiError("BadResponse", "the server's commit answer has no commit state", 0);
      setPreview({ ...preview, commit: state, dry_run: r.dry_run ?? preview.dry_run });
      setError(null);
    } catch (e) {
      setError(asError(e));
    } finally {
      setBusy(false);
    }
  }
  async function doConfirm() {
    if (!preview) return;
    setBusy(true);
    try {
      const r = await api.confirm({ preview_id: preview.preview_id, n_expected: preview.n, confirm_text: preview.confirm_text, allow_code_change: allowChange });
      setJobId(r.job_id);
      setError(null);
    } catch (e) {
      setError(asError(e));
    } finally {
      setBusy(false);
    }
  }

  const ready = preview !== null && preview.commit.ready && preview.dry_run.ok;
  const needsChangeOk = !!preview?.code_change && !allowChange;
  const running = trialJob?.state === "running";
  return (
    <Panel title="Run">
      {lockText ? <p className="locked">{lockText}</p> : null}
      <p className="num muted" data-testid="run-n">{`N in the ledger: ${registry.n}`}</p>
      {!lockText ? (
        <fieldset className="runform" disabled={running}>
          <div className="chips" role="group" aria-label="Plans">
            {config.map((f) => {
              const id = planId(f);
              return (
                <label key={id} className="chip" title={f.label ?? id}>
                  <input type="checkbox" checked={plans.has(id)} onChange={() => setPlans((cur) => { const n = new Set(cur); if (n.has(id)) n.delete(id); else n.add(id); return n; })} />
                  {id}
                </label>
              );
            })}
            {!config.length ? <span className="muted">No plan files listed.</span> : null}
          </div>
          <label className="field">Statement (the claim)<textarea rows={2} value={statement} onChange={(e) => setStatement(e.target.value)} aria-label="Statement" /></label>
          <div className="row">
            <label className="field grow">Target edge (cents per trade)<input type="number" min={1} value={target} onChange={(e) => setTarget(e.target.value)} aria-label="Target edge cents" /></label>
            <label className="field grow">Event costs<select value={events} onChange={(e) => setEvents(e.target.value as "off" | "on")} aria-label="Event costs"><option value="off">off</option><option value="on">on</option></select></label>
            <label className="field grow">Event stance (why event minutes do not matter; required when off)<input value={stance} onChange={(e) => setStance(e.target.value)} aria-label="Event stance" /></label>
            <label className="check-inline"><input type="checkbox" checked={fullGrid} onChange={(e) => setFullGrid(e.target.checked)} />Full grid</label>
          </div>
          {missing.length ? <p className="caption">{`To fill in: ${missing.join(", ")}.`}</p> : null}
          <div className="row">
            <button className="btn" disabled={busy || missing.length > 0} onClick={() => void doPreview()}>Preview the hypothesis (N unchanged)</button>
          </div>
        </fieldset>
      ) : null}
      {error ? <ErrorBox error={error} /> : null}
      {preview && !finished ? <PreviewView preview={preview} /> : null}
      {preview && !preview.commit.ready && !running ? (
        <div className="row">
          <button className="btn" disabled={busy} onClick={() => setCommitting(true)}>Commit these files</button>
          <span className="caption">Only the upload and its hypothesis are committed; never a push.</span>
        </div>
      ) : null}
      {committing && preview ? (
        <Dialog title="Commit these files?" onClose={() => setCommitting(false)}>
          <p>{preview.commit.message ?? "Add and commit the strategy upload and its hypothesis file."}</p>
          {preview.commit.command ? <pre className="code-box">{preview.commit.command}</pre> : null}
          <div className="row end">
            <button className="btn" onClick={() => setCommitting(false)}>Cancel</button>
            <button className="btn primary" onClick={() => void doCommit()}>Commit (no push)</button>
          </div>
        </Dialog>
      ) : null}
      {preview && ready && !trialJob ? (
        <div className="confirm-box" data-testid="confirm-box">
          <p className="counter" data-testid="confirm-text">{preview.confirm_text}</p>
          <p className="caption">{`${preview.hypothesis_id}: ${preview.trials} window${preview.trials === 1 ? "" : "s"}, each a trial.`}</p>
          {preview.code_change ? <label className="check-inline"><input type="checkbox" checked={allowChange} onChange={(e) => setAllowChange(e.target.checked)} />I confirm the code change noted above.</label> : null}
          <div className="row end">
            <button className="btn" onClick={() => setPreview(null)}>Cancel</button>
            <button className="btn primary" disabled={busy || needsChangeOk} onClick={() => void doConfirm()}>{`Confirm and run (N ${preview.n} -> ${preview.n_after})`}</button>
          </div>
        </div>
      ) : null}
      {trialJob ? <JobProgress job={trialJob} onChanged={reload} /> : null}
      {finished && trialJob ? (
        <div className="col tight">
          {trialJob.state === "done" ? <p>{`Done. N is now ${registry.n}.`}</p> : <p className="loss">{`The run ended as ${trialJob.state}. A begun trial still counts.`}</p>}
          {(trialJob.run_ids ?? []).map((id) => <Link key={id} to={`/runs/${id}/prop`}>{`Open ${id}`}</Link>)}
          <button className="btn" onClick={() => { setPreview(null); setJobId(null); }}>Start a new hypothesis</button>
        </div>
      ) : null}
      {!preview && !lockText && !trialJob && windows.length === 0 ? <Empty>{`${root}: no open window on disk`}</Empty> : null}
    </Panel>
  );
}
