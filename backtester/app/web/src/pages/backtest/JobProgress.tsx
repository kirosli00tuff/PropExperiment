import { useState } from "react";
import { Link } from "react-router-dom";
import { ApiError } from "../../api/client";
import type { Job } from "../../api/types";
import { Dialog, ErrorBox } from "../../components/ui";
import { useApi } from "../../lib/context";
import { elapsed } from "../../lib/format";

export const CANCEL_TRIAL_TEXT = "A trial that has begun still counts toward N: cancelling stops the run, but the ledger keeps the begun trial as open or crashed.";
export const CANCEL_CHECK_TEXT = "A check is free: nothing counts, N stays as it is.";

export function JobProgress({ job, onChanged }: { job: Job; onChanged?: () => void }) {
  const api = useApi();
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const running = job.state === "running";
  const trial = job.kind === "trial";
  const total = job.windows_total ?? null;
  const index = job.window_index ?? null;
  async function cancel() {
    setAsking(false);
    try {
      await api.cancelJob(job.job_id);
      setError(null);
      onChanged?.();
    } catch (e) {
      setError(e instanceof ApiError ? e : new ApiError("Error", String(e), 0));
    }
  }
  const pct = total && index !== null ? Math.min(100, (index / total) * 100) : running ? 15 : 100;
  return (
    <div className="jobbox" data-testid="job-progress">
      <div className="row">
        <strong>{running ? "Running" : job.state === "done" ? "Done" : job.state === "cancelled" ? "Cancelled" : job.state === "timeout" ? "Timeout" : "Failed"}</strong>
        <span className="num">{job.step ? `step: ${job.step}` : null}</span>
        {trial && total ? <span className="num">{`window ${Math.max(1, index ?? 1)} of ${total}`}</span> : null}
        <span className="num muted">{`elapsed ${elapsed(job.elapsed_s)}`}</span>
        <div className="grow" />
        {running ? <button className="btn" onClick={() => setAsking(true)}>Cancel</button> : null}
      </div>
      <div className="progress" aria-label="progress"><i style={{ width: `${pct}%` }} /></div>
      {(job.steps ?? []).map((s, i) => (
        <p key={i} className="caption"><i className={`dot ${s.ok === false ? "fail" : s.ok ? "ok" : ""}`} />{`${s.name}${s.message ? `: ${s.message}` : ""}`}{s.run_id ? <> <Link to={`/runs/${s.run_id}/prop`}>{s.run_id}</Link></> : null}</p>
      ))}
      {error ? <ErrorBox error={error} /> : null}
      {asking ? (
        <Dialog title={trial ? "Cancel this trial run?" : "Cancel this check?"} onClose={() => setAsking(false)}>
          <p>{trial ? CANCEL_TRIAL_TEXT : CANCEL_CHECK_TEXT}</p>
          <div className="row end">
            <button className="btn" onClick={() => setAsking(false)}>Keep running</button>
            <button className="btn primary" onClick={() => void cancel()}>Cancel the run</button>
          </div>
        </Dialog>
      ) : null}
    </div>
  );
}
