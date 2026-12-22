import type { RunResult, SuiteDoc } from "../../../api/types";
import { ErrorBox } from "../../../components/ui";
import type { Loaded } from "../../../lib/hooks";
import { Baseline } from "./Baseline";
import { CostStress } from "./CostStress";
import { NeighbourhoodPanel } from "./Neighbourhood";
import { PowerPanel, SizingPanel } from "./PowerSizing";
import { WalkForward } from "./WalkForward";

/** The Metrics tab's Robustness section: every part of GET /runs/{id}/suite; an absent part says it is off. */
export function Robustness({ run, suite }: { run: RunResult; suite: Loaded<SuiteDoc> }) {
  if (suite.error) return <ErrorBox error={suite.error} />;
  if (suite.loading || !suite.data) return <p className="muted" role="status">Loading robustness...</p>;
  const doc = suite.data;
  const parts = doc.suite;
  return (
    <section className="col" aria-label="Robustness" data-testid="robustness">
      <h2 className="section-title">Robustness</h2>
      {parts === null ? <p className="muted empty">No suite: this run was made without one (off or not applicable for this run).</p> : null}
      <div className="row two">
        <CostStress run={run} suite={parts} />
        <WalkForward wf={parts?.walk_forward} />
      </div>
      <Baseline base={parts?.baseline} hist={doc.baseline_hist} />
      <div className="row two">
        <NeighbourhoodPanel doc={doc.neighbourhood} run={run} />
        <PowerPanel power={parts?.power} />
      </div>
      <SizingPanel sizing={parts?.sizing} />
    </section>
  );
}
