import { useEffect, useMemo, useState } from "react";
import { ApiError } from "../api/client";
import type { CheckResult, Job, StrategySaved, WindowRow } from "../api/types";
import { useApi } from "../lib/context";
import { useJob, useLoad } from "../lib/hooks";
import { CheckPanel } from "./backtest/CheckPanel";
import { DataPanel, windowKey } from "./backtest/DataPanel";
import { JobProgress } from "./backtest/JobProgress";
import { RunPanel } from "./backtest/RunPanel";
import { StrategyPanel } from "./backtest/StrategyPanel";

const asError = (e: unknown): ApiError => (e instanceof ApiError ? e : new ApiError("Error", String(e), 0));
const NO_WINDOWS = { data: null, error: null, loading: false, reload: () => undefined };

export function BacktestPage() {
  const api = useApi();
  const [text, setText] = useState("");
  const [saved, setSaved] = useState<StrategySaved | null>(null);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<ApiError | null>(null);
  const [checks, setChecks] = useState<Record<string, CheckResult>>({}); // remembered per sha256
  const [checkJobId, setCheckJobId] = useState<string | null>(null);
  const [checkError, setCheckError] = useState<ApiError | null>(null);
  const [picked, setPicked] = useState<Set<string>>(new Set());
  const { job } = useJob(checkJobId);
  const root = saved?.spec?.root ?? null;
  const windows = useLoad(() => (root ? api.windows(root) : Promise.resolve({ root: "", rows: [] as WindowRow[] })), [root]);
  const firms = useLoad(() => api.firms(), []);

  const checkJob: Job | null = job && job.kind === "check" ? job : null;
  useEffect(() => {
    if (checkJob?.state === "done" && saved && checkJob.result) setChecks((c) => ({ ...c, [saved.sha256]: checkJob.result as CheckResult }));
  }, [checkJob?.state]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    let live = true;
    api.currentJob().then((c) => { if (live && c.job?.kind === "check" && c.job.state === "running") setCheckJobId(c.job.job_id); }, () => undefined);
    return () => { live = false; };
  }, [api]);

  // Default window: the newest open one.
  const rows = windows.data?.rows ?? [];
  useEffect(() => {
    const open = rows.filter((w) => w.status === "open");
    setPicked(open.length ? new Set([windowKey(open[open.length - 1]!)]) : new Set());
  }, [windows.data]); // eslint-disable-line react-hooks/exhaustive-deps

  async function save(body: string) {
    setSaving(true);
    setSaveError(null);
    try {
      setSaved(await api.saveStrategy(body));
      setCheckJobId(null);
    } catch (e) {
      setSaveError(asError(e));
    } finally {
      setSaving(false);
    }
  }
  async function check() {
    if (!saved) return;
    setCheckError(null);
    try {
      setCheckJobId((await api.check(saved.sha256)).job_id);
    } catch (e) {
      setCheckError(asError(e));
    }
  }
  const result = saved ? (checks[saved.sha256] ?? null) : null;
  const checking = checkJob?.state === "running";
  const failedJob = checkJob && checkJob.state !== "running" && checkJob.state !== "done";
  const firmRows = useMemo(() => (firms.data?.rows ?? firms.data?.firms ?? []).filter((f) => !f.error), [firms.data]);
  return (
    <div className="twocol">
      <div className="col">
        <StrategyPanel text={text} setText={setText} onSave={(t) => void save(t)} saving={saving} saved={saved} error={saveError} />
      </div>
      <div className="col">
        <CheckPanel saved={saved} result={result} running={checking} onCheck={() => void check()} error={checkError} />
        {checkJob && checkJob.state !== "done" ? <JobProgress job={checkJob} /> : null}
        {failedJob ? <p className="loss" role="alert">{`The check ended as ${checkJob?.state}.`}</p> : null}
        <DataPanel root={root} windows={root ? windows : NO_WINDOWS} selected={picked} onToggle={(k) => setPicked((cur) => { const n = new Set(cur); if (n.has(k)) n.delete(k); else n.add(k); return n; })} />
        <RunPanel saved={saved} checkPassed={!!result?.passed} root={root} windows={rows} picked={picked} firms={firmRows} />
      </div>
    </div>
  );
}
