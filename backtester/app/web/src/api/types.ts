// Wire types of pfb.api (src/pfb/api).
// Every field the server may leave out is optional or nullable: the screens print "not recorded", never "$0".

export interface Refusal {
  schema?: string;
  status: "refused" | "error";
  error: { code: string; reason: string };
}

export interface Health {
  status: string;
  version: string;
  pid: number;
  paths_config: boolean;
  catalog: boolean;
  busy: boolean;
}

export interface DsrBar {
  bracket: string | number | null;
  sr0_daily?: number | null;
  sr0_annual?: number | null;
  days?: number | null;
}

export interface Registry {
  n: number;
  n_pe?: number;
  n_local?: number;
  records?: number;
  pe_in_sync?: boolean | null;
  open_runs: string[] | number;
  hypotheses?: string[];
  dsr_bar?: DsrBar | null;
  pe_note?: string | null;
}

export interface FirmRow {
  firm: string;
  plan: string;
  file?: string;
  label?: string;
  status?: string;
  size?: string | number | null;
  sha256?: string;
  error?: string | null;
}
export interface FirmsDoc {
  rows?: FirmRow[];
  firms?: FirmRow[];
}

export interface SpecParam {
  default?: unknown;
  grid?: unknown[];
}
export interface Spec {
  root?: string;
  bar_minutes?: number;
  session?: string;
  contracts?: { min?: number; max?: number } | number | [number, number];
  params?: Record<string, unknown>;
  [key: string]: unknown;
}
export interface StrategySaved {
  rel_path: string;
  sha256: string;
  spec: Spec | null;
}

export interface CheckItem {
  name: string;
  ok: boolean;
  message: string;
}
export interface CheckResult {
  items: CheckItem[];
  passed: boolean;
  spec?: Spec | null;
  n_before: number;
  n_after: number;
  synthetic_run_id?: string | null;
}

export type WindowStatus = "open" | "closed" | "unreadable" | "missing";
export interface WindowRow {
  root: string;
  first: string;
  last: string | null;
  status: WindowStatus;
  reason: string | null;
  on_disk?: boolean;
  files?: number | null;
  era?: string | null;
}
export interface WindowsDoc {
  root: string;
  rows: WindowRow[];
  catalog_missing?: string | null;
}

export interface PreviewRequest {
  sha256: string;
  windows: { first: string; last: string | null }[];
  plans: string[];
  full_grid: boolean;
  statement: string;
  target_edge_cents: number;
  event_costs: "off" | "on";
  event_stance: string;
}
export interface PreviewPower {
  first: string;
  last: string | null;
  n_used: number | null;
  min_edge_cents: number | null;
  passed: boolean | null;
}
export interface DryRun {
  ok: boolean;
  message?: string | null;
  refusals: { code: string; reason: string; expected?: boolean }[];
}
export interface CommitState {
  committed: [string, boolean][];
  dirty: string[];
  ready: boolean;
  command?: string | null;
  message?: string | null;
}
export interface Preview {
  preview_id: string;
  hypothesis_id: string;
  rel_path: string;
  text: string;
  budget: number;
  trials: number;
  n: number;
  n_after: number;
  confirm_text: string;
  power: PreviewPower[];
  dry_run: DryRun;
  commit: CommitState;
  code_change: string | null;
  power_source_run_id?: string | null;
}
export interface CommitResult {
  ok: boolean;
  message: string;
  /** The live API puts the commit's text (a sha or message) here and the state under commit_state; the mock puts the state here. */
  commit: CommitState | string | null;
  commit_state?: CommitState;
  dry_run?: DryRun;
}
export interface ConfirmRequest {
  preview_id: string;
  n_expected: number;
  confirm_text: string;
  allow_code_change: boolean;
}

export type JobState = "running" | "done" | "failed" | "timeout" | "cancelled";
export interface JobStep {
  name: string;
  ok: boolean | null;
  message?: string | null;
  run_id?: string | null;
}
export interface Job {
  job_id: string;
  kind: "check" | "trial" | "engine_check";
  state: JobState;
  started_utc?: string;
  elapsed_s?: number;
  step?: string | null;
  steps?: JobStep[];
  run_ids?: string[];
  result?: unknown;
  windows_total?: number | null;
  window_index?: number | null;
}
export interface CurrentJob {
  job: Job | null;
}

export interface RunRow {
  run_id: string;
  date: string;
  strategy: string | null;
  kind: string;
  root: string | null;
  net_cents: number | null;
  trades: number | null;
  verdict: string;
  n_at_run?: number | null;
}
export interface RunsDoc {
  rows: RunRow[];
  total: number;
}

export interface CostRow {
  cost: string;
  value: string;
}
export interface RunResult {
  run_id: string;
  kind: string;
  status: string;
  hypothesis_id: string | null;
  strategy: string | null;
  root: string | null;
  window: [string, string] | null;
  params?: Record<string, unknown> | null;
  n: number;
  n_added: number | null;
  net_cents: number | null;
  trades: number | null;
  win_rate: number | null;
  profit_factor: number | null;
  expectancy_cents: number | null;
  sharpe: number | null;
  sortino: number | null;
  max_drawdown_cents: number | null;
  psr: number | null;
  dsr: number | null;
  minbtl_years?: number | null;
  cost_stress: Record<string, { net_cents: number; sharpe: number | null }> | null;
  baseline: {
    draws: number;
    mode: string;
    net_percentile: number;
    sharpe_percentile: number;
    p_net: number;
    p_sharpe: number;
  } | null;
  power: {
    min_edge_cents: number | null;
    min_edge_cents_alpha?: number | null;
    target_edge_cents: number | null;
    realized_min_edge_cents: number | null;
    realized_edge_cents: number | null;
    passed: boolean | null;
  } | null;
  walk_forward: { folds: number; sharpe_spread: number | null; positive_folds: number } | null;
  neighbourhood: { verdict: string; ratio: number | null; run_ids: string[] } | null;
  warnings: string[];
  artifacts: string[];
  artifact_sha256?: string | Record<string, string> | null;
  saved?: boolean;
  begin?: Record<string, unknown> | null;
  notes?: string[] | null;
  missing?: string[] | null;
  errors?: string[] | null;
  costs?: CostRow[] | null;
  [key: string]: unknown;
}

export interface EquityPoint {
  trade_date: string;
  equity_cents: number;
  drawdown_cents: number;
}
export interface EquityDoc {
  source: string;
  points: EquityPoint[] | null;
}

export interface BreakdownRow {
  bucket: string | number;
  days?: number;
  trades?: number;
  net_cents: number;
  sharpe_annual?: number | null;
}
export interface StressLevel {
  cost_model?: string | null;
  net_cents: number | null;
  sharpe_annual: number | null;
  trades?: number | null;
  slippage_cents?: number | null;
}
export interface BaselineStats {
  strategy?: number | null;
  percentile?: number | null;
  p?: number | null;
  mean?: number | null;
  sd?: number | null;
  q05?: number | null;
  q50?: number | null;
  q95?: number | null;
}
export interface BaselineMode {
  overlaps?: number | null;
  net?: BaselineStats;
  sharpe?: BaselineStats;
}
export interface BaselineSuite {
  mode?: string;
  headline?: string;
  net_percentile?: number | null;
  p_net?: number | null;
  sharpe_percentile?: number | null;
  p_sharpe?: number | null;
  draws?: number | null;
  seed?: number | null;
  uniform?: BaselineMode;
  tod?: BaselineMode;
  cost_matched?: BaselineMode;
  [key: string]: unknown;
}
export interface WalkFold {
  fold: number;
  first?: string | null;
  last?: string | null;
  days?: number | null;
  trades?: number | null;
  net_cents?: number | null;
  sharpe_annual?: number | null;
}
export interface WalkPairs {
  pairs?: { oos_fold: number; is_sharpe: number | null; oos_sharpe: number | null }[];
  n_pairs_scored?: number | null;
  same_sign_share?: number | null;
  mean_oos_over_is?: number | null;
}
export interface WalkForwardSuite {
  n_folds?: number | null;
  n_days?: number | null;
  folds?: WalkFold[];
  sharpe_spread?: number | null;
  sharpe_min?: number | null;
  sharpe_max?: number | null;
  positive_folds?: number | null;
  anchored?: WalkPairs;
  rolling?: WalkPairs;
}
export interface SizingRule {
  net_cents?: number | null;
  sharpe_annual?: number | null;
  max_drawdown_cents?: number | null;
  max_contracts?: number | null;
  trades_taken?: number | null;
  share_capped?: number | null;
  floor_breached?: boolean | null;
  [key: string]: unknown;
}
export interface SizingSuite {
  plan?: string | null;
  drawdown_cents?: number | null;
  daily_loss_cents?: number | null;
  cap_contracts?: number | null;
  risk_source?: string | null;
  approximation?: string | null;
  rules?: Record<string, SizingRule>;
  kelly?: Record<string, unknown> | null;
}
/** suite.json as the server passes it through; every part may be absent (a part that is off is said to be off). */
export interface SuiteParts {
  cost_stress?: Record<string, StressLevel> | null;
  baseline?: BaselineSuite | null;
  walk_forward?: WalkForwardSuite | null;
  power?: Record<string, unknown> | null;
  sizing?: SizingSuite | null;
  breakdowns?: unknown;
  [key: string]: unknown;
}
export interface NeighbourMember {
  run_id?: string | null;
  params?: Record<string, unknown> | null;
  /** The API passes neighbourhood.json through; a member carries these only when the server adds them. */
  net_cents?: number | null;
  sharpe_annual?: number | null;
}
export interface NeighbourhoodDoc {
  verdict?: { verdict?: string; ratio?: number | null; n_same_sign?: number; n_other_sign?: number; n_neighbours?: number; centre_sharpe?: number | null; mean_neighbour_sharpe?: number | null } | null;
  centre?: NeighbourMember | null;
  neighbours?: NeighbourMember[] | null;
  n_before?: number | null;
  n_after?: number | null;
}
export interface SuiteDoc {
  suite: SuiteParts | null;
  breakdowns: {
    by_year?: BreakdownRow[];
    by_weekday?: BreakdownRow[];
    by_entry_hour_ct?: BreakdownRow[];
    by_vol_tercile?: BreakdownRow[];
    best_day_cents?: number | null;
    best_day_share?: number | null;
    [key: string]: unknown;
  } | null;
  neighbourhood: NeighbourhoodDoc | null;
  rolling_sharpe: { trade_date: string; sharpe_63: number | null; sharpe_252: number | null }[] | null;
  baseline_hist: { mode?: string; bins: number[]; counts: number[]; strategy_net_cents?: number | null } | null;
}

export interface TradeRow {
  side: string;
  contracts: number;
  entry_ts: number | string;
  exit_ts: number | string;
  entry_price: number;
  exit_price: number;
  gross_cents: number;
  commission_cents: number;
  slippage_cents: number;
  net_cents: number;
  mae_ticks: number | null;
  mfe_ticks: number | null;
  entry_bar?: number | null;
  exit_bar?: number | null;
  exit_reason: string;
  trade_date: string;
}
export interface TradesDoc {
  total: number;
  rows: TradeRow[];
}

export interface EndCounts {
  [reason: string]: number;
}
export interface RuleRoomRow {
  key: string;
  label: string;
  used: number;
  limit: number;
  unit: "cents" | "pct" | "days";
  tag?: string | null;
}
export interface PlanRow {
  firm: string;
  plan: string;
  size?: string | null;
  status?: string;
  p_pass: number | null;
  p_pass_se: number | null;
  ev_per_purchase_cents: number | null;
  ev_se_cents: number | null;
  payout_count: number | null;
  eval_ends: EndCounts | null;
  funded_ends: EndCounts | null;
  paths?: number | null;
  eval_price_cents?: number | null;
  cost_per_attempt_cents?: number | null;
  days_to_pass_median?: number | null;
  days_to_pass_p90?: number | null;
  funded_ev_cents?: number | null;
  p_breach_before_first_payout?: number | null;
  payout_count_se?: number | null;
  seed?: number | null;
  stress_ticks?: number | null;
  warnings?: string[];
  rule_room?: RuleRoomRow[] | null;
  [key: string]: unknown;
}
export interface MatrixRow {
  firm: string;
  plan: string;
  size?: string | null;
  status?: string | null;
  reason?: string | null;
  p_pass?: number | null;
  p_pass_se?: number | null;
  days_to_pass_median?: number | null;
  ev_per_purchase_cents?: number | null;
  ev_se_cents?: number | null;
  [key: string]: unknown;
}
export interface PropMatrix {
  meta?: Record<string, unknown> | null;
  rows?: MatrixRow[] | null;
  pivot_p_pass?: Record<string, string | number | null>[] | null;
  pivot_ev?: Record<string, string | number | null>[] | null;
  se_scope?: string | null;
}
export interface PropDoc {
  plans: PlanRow[];
  matrix?: PropMatrix | null;
  warnings_by_plan?: Record<string, string[]>;
}

export interface Streaks {
  longest_win: number;
  longest_loss: number;
  current: number;
  win_runs: [number, number][];
  loss_runs: [number, number][];
}
export interface MonthRow {
  month: string;
  net_cents: number;
  days: number;
  trades: number | null;
}
export interface AnalysisDoc {
  streaks: Streaks | null;
  by_month: MonthRow[] | null;
}

export interface Bar {
  t: number;
  o: number;
  h: number;
  l: number;
  c: number;
}
export interface Fill {
  t: number;
  kind: "entry" | "exit";
  side: "long" | "short";
  price_ticks: number;
  trade_index: number;
  net_cents: number | null;
}
export interface BarsDoc {
  root: string;
  tick_size: string;
  source_bar_minutes: number;
  bar_minutes: number;
  first: string;
  last: string;
  bars: Bar[];
  fills: Fill[];
}
export interface BarsQuery {
  start?: string;
  end?: string;
  max_bars?: number;
}

export interface ExportDoc {
  saved: boolean;
  text: string;
}

export interface Template {
  text: string;
  spec_keys?: string[];
  signals?: string[];
  rules?: string[];
}
