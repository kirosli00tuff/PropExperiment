import type { AnalysisDoc, RunResult, SuiteDoc } from "../../api/types";
import { KeyValueTable, NotRecorded, Panel } from "../../components/ui";
import { fmt2, fmtPct, fmtNum, money, signClass } from "../../lib/format";
import type { Loaded } from "../../lib/hooks";
import { Robustness } from "./robustness/Robustness";

const dash = <NotRecorded />;
const mnum = (v: number | null | undefined, d = 2) => (v == null ? dash : fmt2(v, d));
const musd = (v: number | null | undefined, sign = false) => (v == null ? dash : <span className={sign ? signClass(v) : ""}>{money(v, { decimals: 2, sign })}</span>);

export function MetricsTab({ run, suite, analysis }: { run: RunResult; suite: Loaded<SuiteDoc>; analysis: Loaded<AnalysisDoc> }) {
  const best = suite.data?.breakdowns?.best_day_cents;
  const streaks = analysis.data?.streaks;
  const dd = run.max_drawdown_cents;
  return (
    <div className="col">
      <div className="grid3">
        <Panel>
          <KeyValueTable
            title="Returns"
            rows={[
              ["Net", musd(run.net_cents, true)],
              ["Average trade", musd(run.expectancy_cents, true)],
              ["Best day", best == null ? dash : musd(best, true)],
              ...(run.costs ?? []).map((c): [string, React.ReactNode] => [c.cost, c.value]),
            ]}
          />
        </Panel>
        <Panel>
          <KeyValueTable
            title="Risk"
            rows={[
              ["Max drawdown", dd == null ? dash : <span className="loss">{money(-Math.abs(dd), { decimals: 2 })}</span>],
              ["Sharpe", mnum(run.sharpe)],
              ["Sortino", mnum(run.sortino)],
              ["PSR", mnum(run.psr)],
              [`Deflated Sharpe at N ${run.n}`, mnum(run.dsr)],
              ["MinBTL (years)", mnum(run.minbtl_years)],
            ]}
          />
        </Panel>
        <Panel>
          <KeyValueTable
            title="Trades"
            rows={[
              ["Trades", run.trades == null ? dash : fmtNum(run.trades)],
              ["Win rate", run.win_rate == null ? dash : fmtPct(run.win_rate, 1)],
              ["Profit factor", mnum(run.profit_factor)],
              ["Longest win streak", streaks ? streaks.longest_win : dash],
              ["Longest loss streak", streaks ? streaks.longest_loss : dash],
            ]}
          />
        </Panel>
      </div>
      <Robustness run={run} suite={suite} />
    </div>
  );
}
