import type { ApiError } from "../../api/client";
import type { CheckResult, StrategySaved } from "../../api/types";
import { Dot, ErrorBox, Panel } from "../../components/ui";
import { PowerSourceLine } from "./PowerSourceLine";

export function CheckPanel({ saved, result, running, onCheck, error }: { saved: StrategySaved | null; result: CheckResult | null; running: boolean; onCheck: () => void; error: ApiError | null }) {
  return (
    <Panel title="Check: free, N unchanged" right={<button className="btn" disabled={!saved || running} onClick={onCheck}>{running ? "Checking..." : "Check (free, N unchanged)"}</button>}>
      {!saved ? <p className="muted">Locked: save a strategy first.</p> : null}
      {error ? <ErrorBox error={error} /> : null}
      {result ? (
        <>
          <ul className="checks">
            {result.items.map((it) => (
              <li key={it.name} className={`check ${it.ok ? "ok" : "fail"}`}>
                <span className="name">{it.name}</span>
                <Dot kind={it.ok ? "ok" : "fail"} />
                <span className="msg">{it.message}</span>
              </li>
            ))}
          </ul>
          {result.synthetic_run_id ? <PowerSourceLine runId={result.synthetic_run_id} /> : null}
          <p className="caption num" data-testid="check-n">{`N ${result.n_before} before, ${result.n_after} after: ${result.n_after === result.n_before ? "+0" : "CHANGED"}${result.synthetic_run_id ? `. Synthetic run ${result.synthetic_run_id}.` : ""}`}</p>
        </>
      ) : saved && !running ? <p className="muted">Not checked yet. Checks and synthetic runs are free and add nothing to N.</p> : null}
    </Panel>
  );
}
