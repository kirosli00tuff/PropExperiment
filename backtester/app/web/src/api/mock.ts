// Synthetic demo layer: every value is generated here from a seeded PRNG (N 1234, fictional windows, plans A..E).
// Used by vitest and `npm run dev:mock`. No real market value, run or ledger entry appears anywhere in it.
import { ApiError, type Api } from "./client";
import type {
  AnalysisDoc, BarsDoc, Bar, CheckResult, EquityPoint, Fill, Job, MatrixRow, PlanRow, Preview, PropMatrix, RunResult, RunRow, StressLevel, SuiteDoc, SuiteParts, TradeRow, WindowRow,
} from "./types";

const DAY_S = 86400;
const START_S = Date.UTC(2031, 10, 3, 14, 30) / 1000;
const TICK = 0.25;
const PLANS = [
  ["Plan A 50K", "50K", 14900, 0.58, 4820, 2.1],
  ["Plan B 75K", "75K", 22900, 0.51, -460, 2.36],
  ["Plan C 100K", "100K", 29900, 0.44, -6580, 2.56],
  ["Plan D 125K", "125K", 36900, 0.37, -10260, 2.88],
  ["Plan E 150K", "150K", 44900, 0.29, -12420, 2.92],
] as const;

export function prng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const isoDate = (s: number): string => new Date(s * 1000).toISOString().slice(0, 10);

export function demoTrades(count = 400, seed = 7): TradeRow[] {
  const rnd = prng(seed);
  const rows: TradeRow[] = [];
  let day = 0;
  for (let i = 0; i < count; i++) {
    day += 1 + Math.floor(rnd() * 2);
    while ([0, 6].includes(new Date((START_S + day * DAY_S) * 1000).getUTCDay())) day += 1;
    const entry = START_S + day * DAY_S + Math.floor(rnd() * 20) * 300;
    const held = 3 + Math.floor(rnd() * 20);
    const win = rnd() < 0.46;
    const ticks = win ? 20 + Math.floor(rnd() * 90) : -(10 + Math.floor(rnd() * 45));
    const contracts = 1 + Math.floor(rnd() * 4);
    const gross = ticks * 50 * contracts;
    const fees = 124 * contracts;
    const slip = 50 * contracts;
    const long = rnd() < 0.5;
    const entryPrice = 80000 + Math.floor(rnd() * 400);
    rows.push({
      side: long ? "long" : "short",
      contracts,
      entry_ts: entry,
      exit_ts: entry + held * 300,
      entry_price: entryPrice,
      exit_price: entryPrice + (long ? ticks : -ticks),
      gross_cents: gross,
      commission_cents: fees,
      slippage_cents: slip,
      net_cents: gross - fees - slip,
      mae_ticks: win ? Math.floor(rnd() * 25) : 10 + Math.floor(rnd() * 40),
      mfe_ticks: win ? 20 + Math.floor(rnd() * 100) : Math.floor(rnd() * 20),
      entry_bar: i * 12,
      exit_bar: i * 12 + held,
      exit_reason: win ? "TARGET" : "STOP",
      trade_date: isoDate(entry),
    });
  }
  return rows;
}

function demoEquity(trades: TradeRow[]): EquityPoint[] {
  const byDay = new Map<string, number>();
  for (const t of trades) byDay.set(t.trade_date, (byDay.get(t.trade_date) ?? 0) + t.net_cents);
  let eq = 0;
  let peak = 0;
  return [...byDay.entries()].sort().map(([trade_date, net]) => {
    eq += net;
    peak = Math.max(peak, eq);
    return { trade_date, equity_cents: eq, drawdown_cents: peak - eq };
  });
}

function demoBars(first: number, last: number, maxBars: number, seed = 3): { bars: Bar[]; minutes: number } {
  const rnd = prng(seed);
  const span = Math.max(300, last - first);
  const minutes = Math.max(5, Math.ceil(span / 60 / maxBars / 5) * 5);
  const step = minutes * 60;
  const out: Bar[] = [];
  let price = 80100;
  for (let t = first; t <= last && out.length < maxBars; t += step) {
    const o = price;
    const c = o + Math.round((rnd() - 0.5) * 24);
    out.push({ t: t - (t % step), o, h: Math.max(o, c) + Math.floor(rnd() * 8), l: Math.min(o, c) - Math.floor(rnd() * 8), c });
    price = c;
  }
  return { bars: out, minutes };
}

function demoPlans(): PlanRow[] {
  return PLANS.map(([plan, size, price, pass, ev, payouts], i) => ({
    firm: "demo_firm",
    plan,
    size,
    status: "ok",
    p_pass: pass,
    p_pass_se: 0.0049,
    ev_per_purchase_cents: ev,
    ev_se_cents: 225,
    payout_count: i === 0 ? null : payouts,
    eval_ends: { pass: Math.round(pass * 10000), breach: Math.round((1 - pass) * 6000), timeout: Math.round((1 - pass) * 4000) },
    funded_ends: { breach: 3100, payout_limit: 900 },
    eval_price_cents: price,
    days_to_pass_median: 11 + i * 2,
    days_to_pass_p90: 19 + i * 3,
    cost_per_attempt_cents: Math.round(price * 0.62),
    funded_ev_cents: ev + price,
    p_breach_before_first_payout: 0.21 + i * 0.04,
    seed: 20261120 + i,
    stress_ticks: 0,
    warnings: i === 2 ? ["rule not modelled: price-limit and locked-market rules (demo)", "rule unknown, assumed: consistency target 50% (demo)"] : [],
    paths: 10000,
    rule_room: i === 0 ? [
      { key: "daily_loss", label: "Daily loss", used: 42575, limit: 110000, unit: "cents" as const, tag: "breach, resets 17:00 CT" },
      { key: "trailing_drawdown", label: "Trailing drawdown", used: 87889, limit: 200000, unit: "cents" as const, tag: "breach, trailing" },
      { key: "consistency", label: "Consistency (best day share of profit)", used: 31.2, limit: 50, unit: "pct" as const, tag: "payout condition" },
      { key: "time", label: "Time", used: 11, limit: 30, unit: "days" as const, tag: "limit" },
      { key: "profit_target", label: "Profit target", used: 323000, limit: 300000, unit: "cents" as const, tag: "goal" },
    ] : null,
  }));
}

export function demoRunResult(runId: string, n = 1235): RunResult {
  const trades = demoTrades();
  const net = trades.reduce((s, t) => s + t.net_cents, 0);
  const wins = trades.filter((t) => t.net_cents > 0).length;
  return {
    run_id: runId,
    kind: runId.startsWith("synthetic") ? "synthetic" : "trial",
    status: "ok",
    hypothesis_id: "demo-hyp-001",
    strategy: "demo_breakout",
    root: "MNQ",
    window: ["2031-11-03", "2033-12-23"],
    params: { lookback_bars: 20, atr_mult: 1.5 },
    n,
    n_added: 1,
    net_cents: net,
    trades: trades.length,
    win_rate: wins / trades.length,
    profit_factor: 1.43,
    expectancy_cents: net / trades.length,
    sharpe: 1.69,
    sortino: 3.35,
    max_drawdown_cents: 109196,
    psr: 0.9971,
    dsr: 0.5233,
    minbtl_years: 2.4,
    cost_stress: { "1": { net_cents: 490144, sharpe: 1.42 }, "2": { net_cents: 393244, sharpe: 1.14 }, "3": { net_cents: 296344, sharpe: 0.86 } },
    baseline: { draws: 1000, mode: "cost_matched", net_percentile: 0.93, sharpe_percentile: 0.91, p_net: 0.071, p_sharpe: 0.084 },
    power: { min_edge_cents: 1450, min_edge_cents_alpha: 620, target_edge_cents: 1000, realized_min_edge_cents: 990, realized_edge_cents: 1467, passed: true },
    walk_forward: { folds: 5, sharpe_spread: 1.12, positive_folds: 4 },
    neighbourhood: { verdict: "plateau", ratio: 0.81, run_ids: [] },
    warnings: ["Win rate 46% on 400 trades: the standard error is 2.5 points.", "Event windows are on: 28 trades paid release-minute slippage."],
    artifacts: ["trades.parquet", "daily.parquet", "summary.json"],
    saved: true,
    begin: { kind: "trial", status: "ok", hypothesis_id: "demo-hyp-001", root: "MNQ", first: "2031-11-03", last: "2033-12-23", session: "RTH 08:30-15:00 CT", cost_model: "demo_cost_model_v1", fees: "demo_fees_v1", seed: 20261120, n_before: n - 1, n_after: n },
    notes: [],
    missing: [],
    errors: [],
    costs: [
      { cost: "Fees (commission)", value: "$1,201.56" },
      { cost: "Slippage", value: "$548.50" },
      { cost: "Event costs", value: "on: release-minute slippage is inside the slippage line" },
    ],
  };
}

function demoWindows(): WindowRow[] {
  const mk = (i: number, status: WindowRow["status"], reason: string | null): WindowRow => ({
    root: "MNQ",
    first: `20${29 + Math.floor(i / 2)}-${i % 2 ? "07" : "01"}-01`,
    last: `20${29 + Math.floor(i / 2)}-${i % 2 ? "12" : "06"}-28`,
    status,
    reason,
    on_disk: status === "open",
    files: status === "open" ? 6 : 0,
    era: null,
  });
  return [mk(0, "open", null), mk(1, "open", null), mk(2, "missing", null), mk(3, "closed", "sealed holdout (demo)"), mk(4, "missing", null), mk(5, "closed", "event lockout (demo)"), mk(6, "open", null)];
}

function demoSuite(net: number): SuiteParts {
  const level = (k: number): StressLevel => ({ cost_model: `demo_cost_model_v1+${k}`, net_cents: net - k * 96900, sharpe_annual: 1.69 - k * 0.28, trades: 400, slippage_cents: 54850 + k * 96900 });
  const stats = (strategy: number, mean: number, sd: number, sharpe = false) => ({ strategy, percentile: sharpe ? 0.91 : 0.93, p: sharpe ? 0.084 : 0.071, mean, sd, q05: mean - 1.64 * sd, q50: mean, q95: mean + 1.64 * sd });
  return {
    cost_stress: { "1": level(1), "2": level(2), "3": level(3) },
    baseline: {
      mode: "cost_matched",
      net_percentile: 0.93,
      p_net: 0.071,
      sharpe_percentile: 0.91,
      p_sharpe: 0.084,
      draws: 1000,
      seed: 20261120,
      uniform: { overlaps: 0, net: stats(net, 120000, 160000), sharpe: stats(1.69, 0.4, 0.7, true) },
      tod: { overlaps: 0, net: stats(net, 140000, 150000), sharpe: stats(1.69, 0.5, 0.65, true) },
      cost_matched: { overlaps: 0, net: stats(net, 100000, 170000), sharpe: stats(1.69, 0.35, 0.72, true) },
    },
    walk_forward: {
      n_folds: 5,
      n_days: 520,
      folds: [0, 1, 2, 3, 4].map((i) => ({ fold: i, first: `2031-${String(i * 2 + 1).padStart(2, "0")}-03`, last: `2031-${String(i * 2 + 2).padStart(2, "0")}-27`, days: 104, trades: 80, net_cents: i === 3 ? -42000 : 150000 + i * 9000, sharpe_annual: i === 3 ? -0.6 : 1.2 + i * 0.2 })),
      sharpe_spread: 0.74,
      sharpe_min: -0.6,
      sharpe_max: 2.0,
      positive_folds: 4,
      anchored: { pairs: [{ oos_fold: 1, is_sharpe: 1.2, oos_sharpe: 1.4 }, { oos_fold: 2, is_sharpe: 1.3, oos_sharpe: 1.6 }], n_pairs_scored: 4, same_sign_share: 0.75, mean_oos_over_is: 0.82 },
      rolling: { pairs: [{ oos_fold: 1, is_sharpe: 1.2, oos_sharpe: 1.4 }], n_pairs_scored: 4, same_sign_share: 0.75, mean_oos_over_is: 0.7 },
    },
    power: { realized_edge_cents: 1467, trades: 400, days: 520, years: 2.06, trades_per_year: 194.2, trade_sd_cents: 14800, trade_skew: 0.412, trade_kurtosis: 3.731, min_edge_cents: 1450, passed: true, detail: { n_used: 1234, t_dsr: 2.9, t_alpha: 1.64, bracket: 1.66 } },
    sizing: {
      plan: "Plan A 50K",
      drawdown_cents: 200000,
      daily_loss_cents: 110000,
      cap_contracts: 5,
      risk_source: "mae_ticks",
      approximation: "Replay on the realized trades; fills and scaling are approximated.",
      rules: {
        fixed: { net_cents: net, sharpe_annual: 1.69, max_drawdown_cents: 109196, max_contracts: 4, trades_taken: 400, share_capped: 0, floor_breached: false },
        vol_target: { net_cents: Math.round(net * 0.8), sharpe_annual: 1.55, max_drawdown_cents: 88000, max_contracts: 5, trades_taken: 392, share_capped: 0.04, floor_breached: false, target_cents: 20000 },
      },
      kelly: {
        flag: "descriptive: full Kelly is not advice",
        f_star_contracts_per_cent: 0.00021,
        half_kelly: { fraction: 0.5, replayed: true, net_cents: Math.round(net * 1.1), sharpe_annual: 1.6, max_drawdown_cents: 130000, max_contracts: 5, trades_taken: 400, share_capped: 0.1, floor_breached: false },
        full_kelly: null,
      },
    },
  };
}

function demoBaselineHist(net: number): NonNullable<SuiteDoc["baseline_hist"]> {
  const edges = Array.from({ length: 31 }, (_, i) => -300000 + i * 22000);
  const counts = Array.from({ length: 30 }, (_, i) => Math.round(90 * Math.exp(-(((i - 14) / 6) ** 2))));
  return { mode: "cost_matched", bins: edges, counts, strategy_net_cents: net };
}

function demoMatrix(plans: PlanRow[]): PropMatrix {
  const firms = ["demo_firm", "demo_firm_two"];
  const rows: MatrixRow[] = firms.flatMap((firm, f) =>
    plans.slice(0, 3).map((p) => ({ firm, plan: p.plan, size: p.size ?? null, status: f === 1 && p.plan === "Plan C 100K" ? "skipped" : "ok", reason: f === 1 && p.plan === "Plan C 100K" ? "plan file not modelled (demo)" : null, p_pass: f === 1 && p.plan === "Plan C 100K" ? null : (p.p_pass ?? 0) - f * 0.04, p_pass_se: 0.0049, days_to_pass_median: p.days_to_pass_median ?? null, ev_per_purchase_cents: f === 1 && p.plan === "Plan C 100K" ? null : (p.ev_per_purchase_cents ?? 0) - f * 900, ev_se_cents: 225 })),
  );
  const pivot = (metric: "p_pass" | "ev_per_purchase_cents") => firms.map((firm) => ({ firm, ...Object.fromEntries(rows.filter((r) => r.firm === firm).map((r) => [r.plan, (r[metric] as number | null | undefined) ?? null])) }));
  return { meta: { n_paths: 10000, seed: 20261120, generator: "block_bootstrap", mean_block: 5, stress_ticks: 0, n_plans: rows.length, n_ok: rows.filter((r) => r.status === "ok").length, n_skipped: rows.filter((r) => r.status !== "ok").length }, rows, pivot_p_pass: pivot("p_pass"), pivot_ev: pivot("ev_per_purchase_cents"), se_scope: "Every SE is given the day pool; it says nothing about how well the history represents the strategy." };
}

export interface MockOptions {
  n?: number;
  /** Polls a trial job stays "running" before it finishes (a check always finishes after 2). */
  jobPolls?: number;
  busy?: boolean;
  ledgerUnreadable?: boolean;
  barsClosed?: boolean;
  noProp?: boolean;
  /** A run with no suite and no prop matrix: every robustness part says it is off. */
  noSuite?: boolean;
}

export function createMockApi(opts: MockOptions = {}): Api {
  let n = opts.n ?? 1234;
  const jobPollsNeeded = opts.jobPolls ?? 2;
  type Entry = { job: Job; polls: number; onDone?: (job: Job) => void };
  const jobs = new Map<string, Entry>();
  const previews = new Map<string, Preview>();
  let committed = false;
  let seq = 0;
  const trades = demoTrades();
  const runRows: RunRow[] = Array.from({ length: 30 }, (_, i) => {
    const kind = ["trial", "synthetic", "engine_check"][i % 3]!;
    return { run_id: `${kind}-demo${String(30 - i).padStart(3, "0")}`, date: `2034-09-${String(8 - (i % 8)).padStart(2, "0")}`, strategy: ["demo_breakout", "demo_orb", "demo_meanrev"][i % 3]!, kind, root: ["MNQ", "MES", "M2K"][i % 3]!, net_cents: i % 7 === 1 ? null : (i % 5) * 91234 - 120000, trades: i % 7 === 1 ? null : 80 + i * 17, verdict: i % 7 === 1 ? "open" : i % 5 === 0 ? "plateau" : i % 11 === 2 ? "failed" : "completed" };
  });
  const busy = () => {
    if (opts.busy || [...jobs.values()].some((j) => j.job.state === "running")) throw new ApiError("Busy", "Another action is running: one at a time on this machine.", 423);
  };
  const startJob = (kind: Job["kind"], steps: string[], onDone?: (job: Job) => void): string => {
    busy();
    const id = `job-${++seq}`;
    const job: Job = { job_id: id, kind, state: "running", elapsed_s: 0, step: steps[0] ?? null, steps: [], run_ids: [], windows_total: kind === "trial" ? steps.length - 1 : null, window_index: kind === "trial" ? 0 : null };
    jobs.set(id, { job, polls: 0, onDone });
    return id;
  };
  const advance = (entry: Entry): Job => {
    const { job } = entry;
    if (job.state !== "running") return job;
    entry.polls += 1;
    job.elapsed_s = entry.polls * 3;
    if (job.kind === "trial") job.window_index = Math.min(job.windows_total ?? 1, entry.polls);
    job.step = job.kind === "trial" ? (entry.polls === 1 ? "register" : `trial, window ${entry.polls - 1}`) : "check";
    if (entry.polls >= (job.kind === "trial" ? jobPollsNeeded : 2)) {
      job.state = "done";
      entry.onDone?.(job);
    }
    return { ...job };
  };
  return {
    health: async () => ({ status: "ok", version: "0.0.0-demo", pid: 1, paths_config: true, catalog: true, busy: !!opts.busy || [...jobs.values()].some((j) => j.job.state === "running") }),
    registry: async () => {
      if (opts.ledgerUnreadable) throw new ApiError("LedgerUnreadable", "The ledger cannot be read: chain broken at record 12 (demo).", 409);
      return { n, n_pe: 1100, n_local: n - 1100, records: 2400, pe_in_sync: true, open_runs: ["trial-demo030", "trial-demo013"], hypotheses: ["demo-hyp-001"], dsr_bar: { bracket: 1.66, sr0_daily: 0.105, sr0_annual: 1.66, days: 2520 }, pe_note: "demo: upstream in sync" };
    },
    firms: async () => ({ rows: PLANS.map(([plan, size]) => ({ firm: "demo_firm", plan, label: plan, size, status: "sourced" })) }),
    template: async () => ({ text: 'SPEC = {"root": "MNQ", "bar_minutes": 5}\n\ndef generate(bars, params):\n    ...\n', spec_keys: ["root", "bar_minutes"], signals: ["up", "dn"], rules: ["no look-ahead"] }),
    saveStrategy: async (text) => {
      if (!text.trim()) throw new ApiError("BadRequest", "The strategy text is blank.", 422);
      return { rel_path: "strategies/uploads/demo.py", sha256: "b3c5e28832e4a9c9546b43ffd99547e84e2d385cda9561deddbb8e17dfecd10f", spec: { root: "MNQ", bar_minutes: 5, session: "RTH 08:30-15:00 CT", contracts: { min: 1, max: 4 }, params: { lookback_bars: 20, atr_mult: 1.5, target_ticks: 90, stop_ticks: 45, max_hold_bars: 24 } } };
    },
    check: async () =>
      ({
        job_id: startJob("check", ["check"], (job) => {
          const result: CheckResult = { items: [{ name: "lint", ok: true, message: "ok: 0 problems in 61 lines" }, { name: "look_ahead", ok: true, message: "ok: no signal changed under 40 bar truncations" }, { name: "synthetic_run", ok: true, message: "ok: 2400 synthetic bars, 14 trades, no error" }], passed: true, n_before: n, n_after: n, synthetic_run_id: "synthetic-demo031" };
          job.result = result;
        }),
      }),
    windows: async (root) => ({ root, rows: demoWindows() }),
    preview: async (req) => {
      const k = req.windows.length;
      const id = `preview-${++seq}`;
      const p: Preview = {
        preview_id: id,
        hypothesis_id: "demo-hyp-001",
        rel_path: "hypotheses/uploads/demo-hyp-001.toml",
        text: 'id = "demo-hyp-001"\nroot = "MNQ"\nstatement = "demo_breakout earns a positive edge per trade after costs"\ntarget_edge_cents = 1000\nplans = ["demo_firm/plan_a_50k"]\n',
        budget: 1,
        trials: k,
        n,
        n_after: n + k,
        confirm_text: `This run counts as trial N ${n} -> ${n + k}`,
        power: req.windows.map((w) => ({ first: w.first, last: w.last, n_used: 400, min_edge_cents: 1450, passed: true })),
        dry_run: { ok: !committed ? false : true, refusals: committed ? [] : [{ code: "InputNotCommitted", reason: "the hypothesis file is not committed yet", expected: true }] },
        commit: { committed: [["strategies/uploads/demo.py", committed], ["hypotheses/uploads/demo-hyp-001.toml", committed]], dirty: [], ready: committed, command: 'git commit -m "demo"', message: null },
        code_change: null,
        power_source_run_id: "synthetic-demo031",
      };
      previews.set(id, p);
      return p;
    },
    commit: async (previewId) => {
      const p = previews.get(previewId);
      if (!p) throw new ApiError("UnknownPreview", "No such preview.", 404);
      committed = true;
      p.commit = { ...p.commit, committed: p.commit.committed.map(([rel]) => [rel, true]), ready: true };
      p.dry_run = { ok: true, refusals: [] };
      return { ok: true, message: "committed 2 files", commit: "demo0001", commit_state: p.commit, dry_run: p.dry_run };
    },
    confirm: async (req) => {
      const p = previews.get(req.preview_id);
      if (!p) throw new ApiError("UnknownPreview", "No such preview.", 404);
      if (req.n_expected !== n) throw new ApiError("NChanged", `N is now ${n}, not ${req.n_expected}: preview again.`, 409);
      if (req.confirm_text !== p.confirm_text) throw new ApiError("ConfirmMismatch", "The confirm text does not match the preview.", 409);
      const steps = ["register", ...Array.from({ length: p.trials }, (_, i) => `trial, window ${i + 1}`)];
      const jobId = startJob("trial", steps, () => {
        n += p.trials;
      });
      return { job_id: jobId };
    },
    job: async (id) => {
      const entry = jobs.get(id);
      if (!entry) throw new ApiError("UnknownJob", "No such job.", 404);
      return advance(entry);
    },
    currentJob: async () => ({ job: [...jobs.values()].find((j) => j.job.state === "running")?.job ?? null }),
    cancelJob: async (id) => {
      const entry = jobs.get(id);
      if (!entry) throw new ApiError("UnknownJob", "No such job.", 404);
      if (entry.job.state === "running") entry.job.state = "cancelled";
      return { job_id: id, state: entry.job.state };
    },
    runs: async () => ({ rows: runRows, total: runRows.length }),
    run: async (id) => demoRunResult(id, n),
    equity: async () => ({ source: "daily.parquet", points: demoEquity(trades) }),
    suite: async (): Promise<SuiteDoc> => {
      const net = trades.reduce((sum, t) => sum + t.net_cents, 0);
      const rolling = Array.from({ length: 120 }, (_, i) => ({ trade_date: isoDate(START_S + (i + 252) * DAY_S), sharpe_63: 1 + Math.sin(i / 9) * 0.8, sharpe_252: 1.4 + Math.sin(i / 30) * 0.3 }));
      if (opts.noSuite) return { suite: null, breakdowns: null, neighbourhood: null, rolling_sharpe: null, baseline_hist: null };
      return {
        suite: demoSuite(net),
        breakdowns: {
          by_year: [{ bucket: "2031", days: 40, trades: 60, net_cents: 105052, sharpe_annual: 1.2 }, { bucket: "2032", days: 250, trades: 170, net_cents: 300000, sharpe_annual: 1.8 }, { bucket: "2033", days: 250, trades: 170, net_cents: 181992, sharpe_annual: 1.4 }],
          by_weekday: ["Mon", "Tue", "Wed", "Thu", "Fri"].map((b, i) => ({ bucket: b, days: 110, trades: 78, net_cents: 120426 - i * 26000, sharpe_annual: 1 })),
          by_entry_hour_ct: [8, 9, 10, 11, 12, 13, 14].map((h, i) => ({ bucket: h, trades: 60, net_cents: 83628 - i * 21000, sharpe_annual: 1 })),
          by_vol_tercile: [{ bucket: "low", days: 180, trades: 120, net_cents: 91000, sharpe_annual: 0.9 }, { bucket: "mid", days: 180, trades: 140, net_cents: 214500, sharpe_annual: 2.1 }, { bucket: "high", days: 180, trades: 140, net_cents: 281544, sharpe_annual: 1.7 }],
          best_day_cents: 53628,
          best_day_share: 0.09,
        },
        neighbourhood: {
          verdict: { verdict: "plateau", ratio: 0.81, n_neighbours: 4, centre_sharpe: 1.69, mean_neighbour_sharpe: 1.37, n_same_sign: 4, n_other_sign: 0 },
          centre: { run_id: "trial-demo001", params: { lookback_bars: 20, atr_mult: 1.5 } },
          neighbours: [{ run_id: "trial-demo002", params: { lookback_bars: 15, atr_mult: 1.5 } }, { run_id: "trial-demo003", params: { lookback_bars: 25, atr_mult: 1.5 } }, { run_id: "trial-demo004", params: { lookback_bars: 20, atr_mult: 1.0 } }, { run_id: "trial-demo005", params: { lookback_bars: 20, atr_mult: 2.0 } }],
          n_before: 1230,
          n_after: 1234,
        },
        rolling_sharpe: rolling,
        baseline_hist: demoBaselineHist(net),
      };
    },
    trades: async (_id, offset, limit) => ({ total: trades.length, rows: trades.slice(offset, offset + limit) }),
    prop: async () => {
      if (opts.noProp) return { plans: [] };
      const plans = demoPlans();
      return { plans, matrix: opts.noSuite ? null : demoMatrix(plans), warnings_by_plan: { "demo_firm/Plan C 100K": plans[2]!.warnings ?? [] } };
    },
    analysis: async (): Promise<AnalysisDoc> => ({
      streaks: { longest_win: 8, longest_loss: 8, current: -2, win_runs: [[1, 60], [2, 22], [3, 9], [4, 5], [5, 2], [8, 1]], loss_runs: [[1, 41], [2, 24], [3, 14], [4, 8], [5, 4], [6, 3], [8, 1]] },
      by_month: Array.from({ length: 26 }, (_, i) => ({ month: `${2031 + Math.floor((i + 10) / 12)}-${String(((i + 10) % 12) + 1).padStart(2, "0")}`, net_cents: 19226 + ((i * 7919) % 40000) - 14000, days: 21, trades: 15 })),
    }),
    bars: async (_id, q): Promise<BarsDoc> => {
      if (opts.barsClosed) throw new ApiError("WindowClosed", "The run's window is closed (sealed holdout): no bars are served.", 403);
      const first = q.start ? Date.parse(q.start) / 1000 : START_S;
      const last = q.end ? Date.parse(q.end) / 1000 : START_S + 3 * DAY_S;
      const { bars, minutes } = demoBars(first, last, q.max_bars ?? 1500);
      const fills: Fill[] = [];
      trades.forEach((t, i) => {
        const a = typeof t.entry_ts === "number" ? t.entry_ts : 0;
        const b = typeof t.exit_ts === "number" ? t.exit_ts : 0;
        if (a >= first && b <= last) {
          fills.push({ t: a, kind: "entry", side: t.side as "long" | "short", price_ticks: t.entry_price, trade_index: i, net_cents: null });
          fills.push({ t: b, kind: "exit", side: t.side as "long" | "short", price_ticks: t.exit_price, trade_index: i, net_cents: t.net_cents });
        }
      });
      return { root: "MNQ", tick_size: String(TICK), source_bar_minutes: 5, bar_minutes: minutes, first: isoDate(first), last: isoDate(last), bars, fills };
    },
    exportRun: async (id) => ({ saved: true, text: JSON.stringify({ schema: "pfb.result/1", run_id: id }, null, 2) }),
    shutdown: async () => ({ ok: true }),
  };
}
