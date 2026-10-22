# Stage E.28 methods brief: what the program never used, what it would take, and whether it explains the failures

Stage E.28, 2026-10-21 (PDT). Lead: Opus 5.5 (xhigh). Readers: twelve opus workers at high effort. Review:
MathReviewer-FableXHigh (Part 5). No rule was tested, nothing was registered, no market data was read for this
brief, and N stays 538. This file is assembled by reports/stage_e28_briefs/work/lead/assemble_brief.py from the
files it names, so every section can be traced to its source file.

## Contents

- Part 0. Headline
- Part 1 (C1). Gap inventory: every method the program used, and what it never used
- Part 2 (C2). Deep dives on the methods it never used
  - 2.0 All verdicts in one table
  - 2.1 Stochastic calculus and continuous-time models (Ito, jump-diffusions, Ornstein-Uhlenbeck)
  - 2.2 Point processes: Poisson and Hawkes order arrivals
  - 2.3 Limit-order-book models and the mathematics of fill probability
  - 2.4 Stochastic optimal control, HJB, market making (Avellaneda-Stoikov, Gueant) and execution (Almgren-Chriss)
  - 2.5 Filtering: Kalman, particle filters, hidden Markov regimes
  - 2.6 Random-matrix cleaning, Bayesian shrinkage, information theory
  - 2.7 Fractional differencing, meta-labeling, purged CV, wavelets and spectral methods
  - 2.8 Machine learning on order-book data I: DeepLOB and later deep models
  - 2.9 Machine learning on order-book data II: order-flow imbalance, trees, labels, latency
  - 2.10 Single-contract versus pooled multi-contract models
  - 2.11 How top firms run the research process
- Part 3 (C3). Does the missing mathematics explain the program's failures?
- Part 4 (C4). The recommended method set and a draft design for the order-book ML search under V43
- Part 5. Verification: MathReviewer's findings, the rulings and the fixes

How to read it: Part 0 and Parts 3 and 4 are the lead's synthesis (about 15 pages). Part 2's deep dives are the
evidence. Each deep dive gives, for every method, the core idea, the key equations with every term explained, the
data it needs, what it estimates or decides, a worked example, a pre-registerable hypothesis from the pilot data,
compute needs, and the honest evidence at retail scale and latency. Each ends with a verdict table and an evidence
table of verbatim quotes from fetched full text (claims not verified from full text are marked [unverified]).

## Part 0. Headline

**The program did not fail for lack of mathematics.** Every return names costs, statistical power, data
granularity, prop-firm rules or data access as the binding constraint, and none names a missing method (C1 section 3; Part 3). The program asked
1-minute bars a question they cannot answer at retail cost: the robust patterns were worth about a tenth of a tick
against a round trip of about two ticks. The methods it never used (14 of the 19 listed topics, 5 more only in
part) almost all need event-time order-book data, which it never bought.

**Those methods matter for the new direction, but as measurement, not as alpha.** Eleven independent deep dives
agree that no method here is a source of edge on its own at retail latency. The deep order-book models report
accuracy, not net profit. The control-theory market makers give inventory discipline, not an edge. Hawkes direction
forecasts lose to a naive benchmark out of sample. What the methods do give is the arithmetic of a passive order:
the value of a resting 1-lot is P(fill) x (half-spread - adverse move after the fill) - fee. Fill survival curves,
markouts, arrival intensities, queue imbalance and depth-normalized order-flow imbalance are the tools to measure
and condition that value.

**The real risk is adverse selection at the back of the queue, and fees in ticks.** Every queue model predicts that
a slow order at the back of a FIFO queue on a large-tick contract fills disproportionately on adverse paths. On MES
the fee alone eats almost all of a martingale half-spread (C2_SDE section 7.1). The pilot (Part B of the stage) is
the cheapest test of that risk. The ranking (Part A) chooses the contract and firm where fees are smallest in ticks
and the flow least toxic.

**The recommended design (Part 4)** is plain and phased. Phase 0 is the pilot measurement. Phase 1 is one
contract, with a written and hashed protocol, a five-rung model ladder from a no-model baseline to a small
network, every rung counted into N, purged and embargoed CV by trade date, one test on a research-window purchase
under a registered read, and costs from the measured fill model under both the real-market rule and the firm's
simulated fill rule. Phase 2 is a partially pooled model on two or three matched contracts, tested on an unseen
one, run only after a Phase 1 pass. Phases 0 and 1 fit the laptop. Deep models need a rented GPU or a bigger
machine.


## Part 1 (C1). Gap inventory

The inventory below is C1's file reports/stage_e28_briefs/C1_inventory.md, included verbatim (headings demoted).

### Stage E.28 C1: gap inventory of the program's methods

Worker: MethodsInventory (opus, high). Written 2026-10-21 (PDT) from the repository only. WebSearch budget 0; no page
fetched (reports/stage_e28_briefs/pages/C1/log.tsv records that). No market data read: every data statement below
comes from code docstrings, returns, progress.md or docs/DECISIONS.md. N stays 538.

How it was read: module docstrings of every package (reports/stage_e28_briefs/work/C1/C1_doclines*.txt, generated by
work/C1/C1_docline.py), `grep -n` for function definitions and method keywords, and line-range reads of the returns.
"file:line" points at the definition or the sentence quoted. Stages are named as in docs/STAGES.md.

Abbreviations: NW = Newey-West; HAC = heteroskedasticity- and autocorrelation-consistent; DSR = deflated Sharpe
ratio; PBO = probability of backtest overfitting; CSCV = combinatorially symmetric cross-validation; CPCV =
combinatorial purged cross-validation; BH = Benjamini-Hochberg; RT = round trip; D8 = the frozen Stage E per-product
cost rule; eps_X = the per-exposure economic threshold from the funnel power gate; Tier A/B = Stage E D5 screen
outcome; W_ext / W_cf = E.23 discovery / confirmation windows.

#### 1. Every method the program has used

##### 1a. Inference statistics

| # | Method | What it does | Where (file:line) | Stage(s) | Applied to | Outcome |
|---|---|---|---|---|---|---|
| S1 | Plain daily t (population sd), "Harvey-Liu-Zhu verdict" | mean / (sd / sqrt n) of daily net P&L with zeros on no-trade days; t >= 3 hurdle in D.1, t >= 1 screen in Stage E D5 | funnel/multiple_comparisons.py:116; screening/stage_e_stats.py:141 (D5 screen, `passes = mean > 0 and daily t >= 1.0`) | D.1-D.1d; E.3-E.9 screens | daily net ticks per contract, 1-min-bar rules, MES then 28 exposures / 45 contracts, research window 2025-04..2026-06 | best D.1-D.1d t 1.16; E.3-E.9 Tier A only for a few thin members, all null at confirmation (E.5, E.22) |
| S2 | Newey-West HAC standard error and t | Bartlett-kernel long-run variance of a daily or per-unit series, t with fixed lags | base_rules/stats.py:24; forward/evaluate.py:67 | E.16/E.17 (H1-H5); E.22/E.24 (forward evaluator, never run on live data) | daily risk-unit P&L, 2010-07..2024-02, 17 roots | H1-H5 all FAIL (E.17_RETURN.md:12-19) |
| S3 | HAC sandwich OLS alpha | OLS of trigger-hold returns on the same root's trend returns (E.21 T1/T2), HAC covariance with lags h | trigger_hold/stats.py:60 (hac_sandwich), :73 (alpha_ols) | E.23 | 5- and 20-day trigger-holds, ZF/ZN/ZB/NQ, W_ext 2011-07..2019-04 | alpha t 0.55 / 0.38 / 0.10 / -1.61 / -0.71, no survivor (E.23_RETURN.md:24-35) |
| S4 | Date-clustered t with Student-t p | mean of per-date means / (sd/sqrt n_dates), n_dates - 1 df | ml_route_v2/gate0.py:114, :125 | E.12 (Gate 0), E.18 (C1b), E.20 (H6 t_B via gate0._b_test, h6_rod/stats.py:125) | gross ticks at h60/h120/hF, 27 products 2019-05..2024-02; NG 2010-2019; NQ 2020-06..2024-02 | Gate 0 FAIL (best NG h60 t_B 2.51); C1b FAIL (t_B -0.83); H6 FAIL (t_B -0.53) |
| S5 | Spearman rank IC | pooled rank correlation of a normalized signal with the normalized forward target (descriptive) | ml_route_v2/gate0.py:137 | E.12 | 64 signals x 3 horizons, 27 products | descriptive only; Family A smallest p 0.015 (E.12_RETURN.md:15) |
| S6 | Moving-block bootstrap of the mean / UCB95 | resampled daily means; one-sided 95% upper bound against eps_X; "null" if UCB95 < eps and power >= 0.80 | strategy/research/_d1f_decisions.py:182, :187; screening/stage_e_verdict.py:17-19, :171 | D.1f; E.5; E.22 | MES 2020-02..2024-02 (58 tests); K4 2019-05..2024-02; five Tier A members to 2024-02 | MES classes C1-C5, C7 null; K4 null; E.22 four null, one inconclusive by design |
| S7 | Bootstrap lower bound of drift-adjusted mean | does a candidate beat its own unconditional (buy-and-hold drift) counterpart | screening/drift.py:245, :304 | D.1a onward (every D.1-stage screen) | MES 1-min, research window | introduced after D.1 found the winners were beta (progress.md:649, :676) |
| S8 | Block-bootstrap Sharpe CI | 95% CI of annualized net Sharpe by block resampling | multiday/stats.py:41 | E.21 | monthly-rebalanced trend books, 17 roots, 2010-2024, daily | T1 0.50 [-0.06, 1.05], T2 0.44 [-0.11, 0.98] (E.21_RETURN.md:11-15) |
| S9 | Block-bootstrap maximum drawdown | distribution of 1-year MDD of a daily $ series (descriptive, no p-value) | microbook/stats.py:43 | E.22 Part B | Carver micro book on 12 micros, data E.21 already read | 1-year MDD 22% median, 39% p95 at $25K (E.22_RETURN.md:21-24) |
| S10 | Variance ratio, autocorrelation of returns and of abs returns, realized-variance autocorrelation | stylized-fact statistics of a declared data-native space | strategy/research/f_data_native/_stylized_facts.py:694 (VR), :657, :728; bootstrap replicates :504 | D.1b (Family F); D.1d (Family G at 5/15/30/60 min) | MES 1-min (and resampled) research window | 57 F statistics and 28 G statistics, zero hypotheses admitted (progress.md:902-903, :1376) |

##### 1b. Multiple-comparison and overfitting controls

| # | Method | What it does | Where (file:line) | Stage(s) | Applied to | Outcome |
|---|---|---|---|---|---|---|
| M1 | Holm step-down (FWER) | ordered p-values against alpha/(m - i + 1) | strategy/research/_d1f_decisions.py:195; screening/stage_e_stats.py:288, :317 (alpha_k over clusters); ml_route_v2/gate0.py:386; base_rules/stats.py:63; h6_rod/stats.py:156; multiday/stats.py:87 (alpha 0.025); trigger_hold/stats.py:141 | D.1f, E.5, E.12, E.17, E.20, E.21, E.22, E.23 | every confirmatory family | no Holm rejection anywhere in the program (e.g. E.12: NG h60 p 0.0062 vs 0.000183, E.12_RETURN.md:10-11) |
| M2 | Benjamini-Hochberg FDR | step-up at q over a declared statistic set | strategy/research/_d1f_decisions.py:207; f_data_native/_stylized_facts.py:587 | D.1b, D.1d, D.1f (Tier B) | Family F/G statistics; D.1f 43 Tier B statistics | zero survivors (D.1d smallest p .020 vs .0036, progress.md:1376) |
| M3 | Deflated Sharpe ratio (Bailey-Lopez de Prado 2014) | Sharpe deflated by the expected maximum Sharpe of N trials given the cross-trial Sharpe variance, skew and kurtosis | funnel/multiple_comparisons.py:63, :81; screening/stage_e_verdict.py:197; ml_route_v2/cpcv.py:769; base_rules/stats.py:97; trigger_hold/stats.py:195; pattern_search/search.py:167 | D.1 onward, all confirmatory stages | daily net P&L at the cumulative N | DSR about 0 every time (D.1: 0.000 for all 23; E.20: 0.00001 at N 528) |
| M4 | PBO by CSCV (Bailey et al. 2017) | share of balanced block splits where the in-sample best config ranks below the median out of sample | funnel/multiple_comparisons.py:143; strategy/research/_d1b_accounting.py:105; ml_route_v2/cpcv.py:735 (16 blocks); trigger_hold/stats.py:182; ml_route/accounting.py:218 | D.1-D.1d, D.1f, E.5, E.20, E.23 | trial or configuration daily series | D.1: 0.943 without the unconditional longs; E.20: 0.596 (bar < 0.5) |
| M5 | Effective number of trials from average correlation (BLdP 2014 App. 3) | N_hat = rho + (1 - rho) M from the trial correlation matrix | ml_route/accounting.py:33-43 | built E.2b (ML route v1), never run on real data | v1's 36 configurations | not used (v1 superseded by v2, docs/DECISIONS.md:353-355) |
| M6 | Cumulative trial count N and append-only registry | every screened hypothesis and every searched configuration enters N, registered before computation | screening/trial_registry.py (module docstring line 1); ledger/trial_registrations.jsonl | E.14 onward (earlier stages by accounting scripts) | all trials | N = 538 (docs/STAGES.md:196) |
| M7 | Pre-registration with hash freeze and run-once markers | code, constants and inputs hashed before any outcome read; guards refuse a second run | screening/harness_freeze.py (docstring line 1); base_rules/guards.py; pattern_search/freeze_manifest.py; trigger_hold/freeze_manifest.py | D.1f onward | every confirmatory test | discipline held; one stop by its own guard (E.17 C1 at C10) |

##### 1c. Power and sample-size methods

| # | Method | What it does | Where (file:line) | Stage(s) | Applied to | Outcome |
|---|---|---|---|---|---|---|
| P1 | Funnel power gate (Monte Carlo) | which assumed (win probability, payoff ratio, trades per day) qualities beat the zero-edge Topstep funnel; gives eps | funnel/power_gate.py:132, :228; funnel/simulator.py:188; funnel/quality_generator.py | Stage B; D.1 (screen verdict); E.2a (eps per exposure, funnel/exposure_gate.py) | MES then 28 exposures | eps = 34 net ticks per micro per day for MES (docs/STAGES.md:47) |
| P2 | Zero-edge null generator with stationary bootstrap | resamples demeaned intraday segments with fair signs to build the funnel null | funnel/null_generator.py:171, :176 | Stage B, E.2a | MES research window segments | baseline for P1 |
| P3 | Bootstrap long-run variance and simulated power / days needed | Politis-Romano stationary bootstrap variance, power curves, sample sizes per class | strategy/research/_d1e_power_stats.py:61, :145; screening/stage_e_stats_power.py:112, :186, :507 | D.1e; E.3-E.9 (D4 power check) | MES classes; every Stage E member | "47 of 95 measured members resolvable below the cost bar, 48 not" (docs/STAGES.md:47) |
| P4 | Simulated and analytic t power | power of the registered t at the expected unit counts, from calendars only | base_rules/power.py:90, :98; trigger_hold/power.py:56-72 | E.16, E.23 | H1-H5 counts; trigger events | E.23 W_cf power 0.18, inconclusive by design (E.23_RETURN.md:39-40) |
| P5 | Minimum-count power rules | stop before freeze if eligible dates are below a floor | screening/stage_e14_c2.py | E.14 (C2) | GEX < 0 dates 2011-2019 | C2 STOPPED, 135 < 200 (E.14_RETURN.md:8-11) |

##### 1d. Models, features and ML pipelines

| # | Method | What it does | Where (file:line) | Stage(s) | Applied to | Outcome |
|---|---|---|---|---|---|---|
| L1 | Closed-form ridge regression | L2-penalized linear forecast of the normalized net target, lambda in {0.01, 0.1, 1.0} (x n_train) | ml_route_v2/models.py:86; constants ml_route_v2/constants.py:81 | E.12 (Gate 0 family B, lambda 0.1), E.18 (C1b M1), E.20 (search) | pooled panel of 1-min-bar features at 3 decision times, h60/h120/hF; 27 products (E.12), NG (C1b), 17 roots (E.20) | Gate 0 FAIL; C1b FAIL; E.20 all 45 configs negative OOS |
| L2 | Shallow LightGBM regression (L2 loss) | gradient-boosted trees, depth {2, 3} | ml_route_v2/models.py:68, :116; ml_route/lgbm.py:55 (v1, 8 configs x 3 horizons) | E.20 (v2); v1 built E.2b, never trained | same panel as L1 | E.20: every LGBM config negative (best -0.56 t) |
| L3 | Small pooled LSTM with product embedding | sequence model on clock-aligned 5-min bars, 4-dim product embedding | ml_route/lstm.py:60; ml_route/lstm_data.py | built and timed E.2b (3.4 s/epoch on RTX 3050), never trained on real data | v1 design | not used (v1 superseded, docs/DECISIONS.md:353-355; v2 "no LSTM or transformer", E.11_RETURN.md:288) |
| L4 | Surrogate-tree distillation to rules | fits a shallow tree to model predictions, turns leaves into rule JSON with a block-6 pre-test | ml_route/surrogate.py:52, :150, :182 | built E.2b (v1), never run | v1 | not used |
| L5 | Feature library: generic G1-G17 plus 51 K1-K9 member signals (the "64-signal" library; 67 with ports) | 30/60/120-min returns over sigma, gap, open-to-now, realized vol, range, prior-day return, vol regime ratio, log volume, clock, day-of-week, release and month-end flags, minutes to/since release, cross-cluster 60-min lead returns; every K-member's decision variable | ml_route_v2/signals/generic.py:1-22; ml_route_v2/signals/k1.py..k9.py, ports.py | E.12, E.20 (34 kept + rod_ret, rod_absratio, pattern_search/features.py:45, :74) | 1-min OHLCV only | no accepted feature carries edge (E.20_RETURN.md:19-22) |
| L6 | Causal rolling z-score | per product and feature, 250-date window | ml_route_v2/normalize.py:79; Z_WINDOW_DATES constants.py:65 | E.12, E.20 | all features | plumbing |
| L7 | Vol-normalized targets and cost-aware labels | gross h-forward move in vehicle ticks, D8 round trip subtracted, normalized by sigma_X,d | ml_route_v2/targets.py:91 (sigma_d) and module | E.12, E.20 | h60, h120, hF | labels are fixed-horizon; no barrier labels |
| L8 | c/sigma admissibility filter and cost gate k | admits (product, horizon) pairs whose cost/sigma <= tau; trades only if predicted move >= k x cost, k in {1.5, 2, 3} | ml_route_v2/cost_filter.py:62, :73; ml_route_v2/decide.py:64 | E.12, E.20 | 28 / 17 vehicles | E.20: 51 of 51 pairs admissible; trades still lost |
| L9 | Drawdown-distance sizing with a daily risk budget | contracts from distance to the trailing MLL, sigma and loss ticks | ml_route_v2/sizing.py:85 | E.20 (engine stage) | 50K XFA | plumbing |
| L10 | Kill switches KS1-KS5 | stop rules on loss streaks, P&L z, stale data | ml_route_v2/killswitch.py:41, :98 | built E.11, payout sim only | synthetic and design | not reached (no passing model) |
| L11 | Payout simulation with block bootstrap of days | XFA payout mechanics over bootstrapped paths | ml_route_v2/payout_sim.py:508, :524 | built E.11 | synthetic | not reached |
| L12 | Carver EWMAC trend forecasts, forecast scaling, cap, FDM/IDM, greedy integer optimizer with correlation shrinkage 0.5 | multi-speed EWMA crossover forecasts combined and sized to a risk target; dynamic optimization to integer micros | forward/core.py:68, :80, :89, :262; microbook/book.py:96; microbook/config_build.py:100 (shrinkage) | E.22 Part B (design study), E22-F1 registered forward record (parked, V43) | 12 micros, daily, data E.21 already read | descriptive only: net Sharpe 0.47 unrounded, 0.41 simple at $25K; greedy loses more (E.22_RETURN.md:21-24) |
| L13 | Time-series momentum and trend blend | sign of 12-month return (MOP 2012); 1/3/12-month blend (HOP 2017) sized by EWMA sigma (centre of mass 60 days) | multiday/signals.py:120; multiday/constants.py:38-49; multiday/daily.py | E.21 | 17 roots, monthly rebalance, 2010-2024 | FAIL, underpowered (T1 t 1.78, p 0.042 vs Holm 0.00625) |

##### 1e. Signal families screened (rules)

| # | Family | What it does | Where | Stage(s) | Applied to | Outcome |
|---|---|---|---|---|---|---|
| R1 | Session-clock seasonality (Family A) | European-open drift, RTH close window, weekend, ETH vs RTH | strategy/research/a_session_clock/h1..h4 | D.1 | MES 1-min, 289 train days | 0 of 23 pass; winners were drift (progress.md:649) |
| R2 | Reference-level breakouts (Family B) | opening-range breakout, prior-day stop cascade, breakout vs fade, narrow-range | strategy/research/b_reference_breakout/h1..h4 | D.1, D.1d re-tests | MES 1-min and 5-min | fail |
| R3 | Short-horizon reversal (Family C), incl. passive-fill C-H4 | magnitude-conditioned minute reversal, spike fade, close-location fade; C-H4 with resting limits | strategy/research/c_short_horizon_reversal/h1..h4 | D.1, D.1b, D.1f | MES 1-min, 31-141 round turns a day | fail; C-H4 -$3.25 per trip, worse than market fills (progress.md:936-985) |
| R4 | Volatility-state gates and inverse-vol sizing (Family D) | realized-vol regime gate, vol targeting, range-compression gate, overnight-gap fade | strategy/research/d_volatility_state/h1..h4 | D.1 | MES | fail |
| R5 | Calendar and event (Family E) | pre-announcement drift, post-release momentum, witching, turn of month | strategy/research/e_calendar_event/h1..h4 | D.1, D.1f | MES, 4-55 trades in 289 days | "underpowered, not refuted" (progress.md:627) |
| R6 | Data-native and multi-timeframe sweeps (F, G) | declared stylized-fact spaces at 1/5/15/30/60-min | strategy/research/f_data_native, g_timeframe (resample.py) | D.1b, D.1d | MES | zero hypotheses admitted |
| R7 | Daily-bar breakouts (Family H) | NR4, NR7, inside day, tercile range, prior-close location | strategy/research/h_daily_bar/h1..h6 | D.1f | MES 2020-02..2024-02 | null |
| R8 | Core ports CP1-CP3 on every cluster | intraday momentum, opening-range breakout, prior-close location | strategy/members/k1..k7/cp1..cp3.py | E.3-E.8 | 28 exposures, research window | Tier B almost everywhere |
| R9 | Scheduled-event members | Treasury auctions pre/post, FOMC drift, ISM, EIA/API, NG storage, WASDE, gold auctions and fixes, FX fixes (London, ECB, Tokyo gotobi), MBT expiry | strategy/members/k2..k7 (e.g. k2/aucpre.py, k4/ngpre.py, k3/ldnrev.py, k5/pmfix.py) | E.3-E.8 | rates, energy, metals, FX, ags, bitcoin | Tier A K4-ngpre NG, K5-fomc MGC, K3-ldnrev 6E, K6-limitcont HE: all null at confirmation |
| R10 | Cross-market lead-lag rules (K8) | S&P crash to gold, crude to CAD at one 5-min step, weekend bitcoin to Monday Nasdaq | strategy/members/k8/flight.py, oilcad.py, wkndbtc.py; G17 feature | E.9, E.22 | MGC/MES, 6C/MCL, MNQ/MBT | null / inconclusive by design |
| R11 | Overreaction reversal, VWAP stop-and-reverse, VXN band fade, crush gap, limit-close continuation, month-end | rule members | strategy/members/k4/ovr.py, k5/ovr.py, k1/vwap.py, k1/vxnband.py, k6/crushgap.py, k6/limitcont.py, k2/monthend.py | E.3-E.8 | as named | Tier B or null |
| R12 | Base-rule forced flows H1-H5 | settlement-window momentum, month-end NQ/ZN pair, Treasury auction cycle, next-day reversal, equal-risk combination | base_rules/intraday.py, h2.py, h3.py, h5.py:31 | E.16 (frozen), E.17 (run) | 17 roots, 2010-07..2024-02 | all FAIL; "H1's gross is about a quarter of its cost" (E.17_RETURN.md:36) |
| R13 | Published-effect replications | H6 rest-of-day momentum (Baltussen et al.), with GEX conditioning (SqueezeMetrics) | h6_rod/signal.py, h6_rod/gex.py | E.20 | NQ at MNQ cost, 2020-06..2024-02 | FAIL, gross 1.25 vs 4.08 ticks RT |
| R14 | Backward replication of an ML near-miss | E.12's ridge NG edge re-tested on an unseen decade | c1_replication/q_m1.py, c1b.py | E.14-E.18 | NG 2010-2019 | C1 stopped (E.17), C1b FAIL (E.18) |
| R15 | Multi-day books: TSMOM, trend blend, turn of month, combined book; trigger-holds | monthly or event rebalance, settlement entry | multiday/, trigger_hold/ | E.21, E.23 | 17 roots 2010-2024; ZF/ZN/ZB/NQ | all FAIL / null |
| R16 | Carry | discussed and sized from published series only; never coded as a signal (grep "carry" hits are position carry-over, not roll yield) | reports/E.13_RETURN.md:182-192 | E.13 (research), E.25 re-dig | literature | "carry gone since 2013" (docs/STAGES.md:134) |

##### 1f. Cost and fill models

| # | Method | What it does | Where (file:line) | Stage(s) | Applied to | Outcome / caveat |
|---|---|---|---|---|---|---|
| C1 | MES time-of-day market-order slippage by book walk | walks the visible mbp-10 book per 15-min CT bucket and order size against the mid | sim/calibrate_slippage.py:83 (_walk), :97; sim/costs.py:87, :106; sim/fill_model.py:72 | Stage A.1-D.1f | two MES mbp-10 days (2026-07-15, 2026-07-31), both inside the sealed holdout-1 | "a LOWER BOUND on real execution cost"; excludes latency, adverse selection, queue position (sim/fill_model.py:6-18) |
| C2 | D8 per-product cost rule | time-weighted quoted half-spread per 30-min CT bucket plus a depth term when top size < q_c, plus commission; event-window and fallback buckets | sim/cost_rule.py:1-23, :160, :191; sim/calibrate_costs.py:1-37; sim/product_costs.py | E.2a onward (all Stage E, E.16-E.23) | mbp-1 top of book on five fixed trade dates per contract, 45 contracts (E.1_RETURN.md:105, E.2a_RETURN.md:401) | the program's cost wall: M_X = 3 x RT from 3.4 ticks (ZB, UB) to 32.6 (MBT) (E.10_RETURN.md:124-128) |
| C3 | Passive limit fill by trade-through on 1-min OHLC | a resting limit fills at its price only if the bar trades one tick through it; no queue, no volume check, touch fills dropped | sim/fill_model.py:50-63 (caveats), :153, :164 | D.1a onward; D.1b C-H4, D.1f; E.25 triage arithmetic | MES 1-min | C-H4 refuted; E.25: passive saving at most about 0.7 MNQ ticks per side (E.25_RETURN.md:244-250) |
| C4 | Exact-cents per-fill costs, cost stress 1.5 x slippage | integer-cent commission and slippage; stress case | base_rules/costs.py; multiday/book.py:313-335 | E.16-E.23 | multi-day and base-rule books | stress cases worse everywhere |
| C5 | Settlement and price proxies from 1-min bars | settlement-window VWAP proxy instead of the statistics schema | base_rules/inputs.py:1-6; reports/E.8_RETURN.md:340-341 | E.8, E.16-E.23 | settlement marks | "the statistics schema was never bought" (E.8_RETURN.md:341) |

##### 1g. Prop-rule, account and funnel simulation

| # | Method | What it does | Where | Stage(s) | Applied to | Outcome |
|---|---|---|---|---|---|---|
| A1 | XFA rules engine | trailing MLL, DLL, flatten 15:08/15:10 CT, lot limits, price-limit proximity, session calendars per group | rules/xfa_rules.py, rules/constraints.py, rules/price_limits.py, rules/sessions.py | A.1 onward | every backtest | binding on hypothesis space only upstream (D.1c, progress.md:1151) |
| A2 | Funnel Monte Carlo (Combine -> XFA -> payouts) | daily P&L generator drives account states and payouts | funnel/simulator.py:188, :284 | Stage B | MES | baseline for eps |
| A3 | Prop economics grid with bootstrap shocks and a Brownian-bridge intraday minimum | 5-day block bootstrap of owned returns; Brownian bridge for the intraday low of a path | prop_econ/returns.py:13, :352, :371; prop_econ/vec.py | E.19 | NQ, CL, GC, ZN, 6E day sessions 2019-2024 | zero edge negative at every size; break-even net Sharpe 0 (50K) to 0.86 (150K) (E.19_RETURN.md:10-16) |

##### 1h. Validation designs and leakage controls

| # | Design | What it does | Where | Stage(s) | Outcome |
|---|---|---|---|---|---|
| V1 | Walk-forward folds with embargo and sealed holdout-1 | 8 overlapping train folds (142 days, step 21) in the research slice, roll-week embargo, holdout 2026-06-22..09-16 sealed for D.2 | data/splits.py:1-20; data/holdout.py | Stage C, D.1-D.1d | never unlocked (unlocks_logged 0) |
| V2 | Research window screen then separate confirmation window | screen on 2025-04..2026-06; confirm once on 2019/2020..2024-02 under a hashed list | screening/stage_e_runner.py; screening/stage_e_verdict.py; strategy/research/_d1f_confirmation.py | D.1f, E.3-E.9 -> E.5, E.22 | all null |
| V3 | Holdout-2 | 2024-04-01..2025-03-31 sealed on arrival | data/holdout.py; docs/HOLDOUT2_MANIFEST.json | D.1f onward | never read |
| V4 | CPCV, 6 blocks, purge, 1-date embargo (v1) | trade-date block cut and 10 splits | ml_route/blocks.py:85, :118, :136 | built E.2b | never run on real data |
| V5 | Nested CPCV with purge and embargo (v2) | 6 blocks, 2 test blocks: 15 outer splits, 5 paths; 4 inner folds inside purged outer training rows; asserted isolation | ml_route_v2/cpcv.py:175, :203, :285, :669; constants.py:128-132 | E.12 (Gate 0 OOF), E.20 | E.20 median-path t -1.33 |
| V6 | Backward test on an unseen decade | frozen model or rule evaluated once on 2010-2019 | c1_replication/; pattern_search/backward.py (E20-B1 never registered) | E.17, E.18 | C1b FAIL |
| V7 | Discovery / confirmation windows for multi-day holds | W_ext 2011-07..2019-04 read once; W_cf only if power >= 0.2 | trigger_hold/evaluate.py; trigger_hold/power.py | E.23 | discovery no survivor; W_cf not computed |
| V8 | Forward paper record registered before data exists | E22-F1, 36 months, PASS iff p <= 0.05 and Sharpe >= 0.3 | forward/ (runner, evaluate.py:67) | E.22 registered, E.24 plumbing; parked by V43 | not started |
| V9 | Planted-future leakage canaries and guard mutations | seeded future jumps inside bars must not be exploitable; 9 of 9 guard mutations break a canary | sim/leakage_canaries.py:110, :290; ml_route_v2 tests (E.11_RETURN.md:24-25) | Stage C, E.2b, E.11 | all canaries caught |
| V10 | Drift benchmark and roll blackout | candidate vs its unconditional counterpart; no trade across splices | screening/drift.py; screening/runner.py | D.1a onward | blocks beta passing as edge |

##### 1i. Data schemas and granularities owned and used (from the returns, not from the data)

| Schema (Databento GLBX.MDP3 unless noted) | Span and roots | Used for | Source |
|---|---|---|---|
| ohlcv-1m, continuous v.0 | MES 2025-04-01..2026-09-16 (research + embargo + holdout-1) | D.1-D.1d screens | data/splits.py:7-17 |
| ohlcv-1m | MES 2019-05..2025-03 (holdout-2 inside) | D.1f confirmation | docs/STAGES.md:55 |
| ohlcv-1m, monthly chunks | 45 roots 2025-04-01..2026-06-21 (step 1) | Stage E screens | data/pull_universe.py:9; E.1_RETURN.md:105, :251 |
| ohlcv-1m | 28 exposures' training windows 2019-05..2024-02 (E.12; MCL, NG, MGC, MHG from E.5) | Gate 0, E.20, E.21-E.23, E.22 confirmations | E.12_RETURN.md:17-20 |
| ohlcv-1m, ext2010h | 17 roots 2010-07..2019-04 (C1's six plus 11 extension roots; TN, RTY, HE later starts) | E.17-E.23 | E.17_RETURN.md:20-24; data/hist_store.py:39 |
| mbp-1 (top of book) | five fixed trade dates per contract, 45 contracts, 229 files, 343 million records | D8 cost calibration only | E.1_RETURN.md:105; E.2a_RETURN.md:401 |
| mbp-10 and trades (MLCryptoEngine, read in place) | MES, two days (2026-07-15, 2026-07-31), inside the sealed holdout-1 | MES slippage calibration; ohlcv cross-check | sim/fill_model.py:6-18; data/tick_crosscheck.py:1-6; progress.md:39, :669 |
| tbbo, mbo, statistics, definition, ohlcv-1s | never bought (tbbo quoted only; 181 MBO days of D.1g never bought) | none | docs/DECISIONS.md:33-53, :70-71; E.8_RETURN.md:341 |
| Free non-Databento series | VXN (Cboe), SqueezeMetrics GEX CSV, release calendars (CME, EIA, Fed, BLS, USDA pages), Treasury auction rows | K1, H6-T3, C2, event members | docs/STAGES.md:107, :142; h6_rod/gex.py |

Granularities actually used for any signal: 1-minute bars (resampled to 5/15/30/60 minutes in D.1d and 5 minutes for
the unused LSTM), daily marks and monthly rebalances. Order-book data entered only the cost model.

#### 2. Never-used list (checked against the E.28 topic list)

Check: case-insensitive `grep -rliE` over every .py file in screening, sim, rules, base_rules, ml_route,
ml_route_v2, pattern_search, multiday, funnel, microbook, trigger_hold, h6_rod, c1_replication, prop_econ, strategy,
forward, mdio, data and compute (tests excluded), then each hit read in context; plus a grep of reports/*.md for
literature mentions. "Never used" means no code computes it; "read only" means a research report cites it.

| Topic | Status | Evidence |
|---|---|---|
| Ito processes, jump-diffusions | Never used as a model. Partly: a Brownian bridge gives the intraday minimum of a simulated path in E.19's funnel | prop_econ/returns.py:13, :371 ("Minimum of a unit-variance Brownian bridge"); other "jump" hits are the continuous-series splice (screening/drift.py:35) and the leakage canary plant (sim/leakage_canaries.py:13) |
| Ornstein-Uhlenbeck estimation (half-life, mean-reversion speed) | Never used | 0 code hits for ornstein/uhlenbeck/half-life; reversal ideas were rules (Family C, K4/K5 ovr) with fixed holds; OU appears only in E.0 research notes (reports/stage_e0_research_K4.md, _K5.md) |
| Poisson and Hawkes processes, MLE of arrival intensities | Never used | 0 code hits; Hawkes cited only in E.0 K4 research/catalog notes |
| Queue-reactive and Cont-Stoikov-Talreja LOB models; fill probability | Never used | 0 code hits for queue models; the only limit-fill model is trade-through on 1-min OHLC with "queue position is NOT modelled" (sim/fill_model.py:55-56). D.1g (181 MBO days, queue-position fill model) was closed unrun (docs/DECISIONS.md:30-55). E.25's R18 reader lists Cont-Stoikov-Talreja and Huang-Lehalle-Rosenbaum as "Not fetched" (reports/stage_e25_briefs/R18_queue_fill.md:75) |
| HJB, Avellaneda-Stoikov, Gueant market making with inventory | Never used | 0 code hits; mentioned in E.0/E.25 research pages only. E.25 did not propose generic slow market making ("negative, R17", E.25_RETURN.md:268-270) |
| Almgren-Chriss optimal execution | Never used | 0 code hits; every order is one market or one limit order at q_c contracts; no schedule optimization |
| Kalman filter, particle filter | Never used | 0 code hits; Kalman named only in E.0 K8 and E.10 research notes |
| Hidden Markov regimes | Never used. Partly: deterministic regime gates (trailing realized-vol regime D-H1, VXN extremes, G9 vol ratio) | strategy/research/d_volatility_state/h1_trailing_volatility_regime_gate.py:1; strategy/members/k1/vxnband.py; ml_route_v2/signals/generic.py:16 (G9) |
| Random-matrix covariance cleaning (Marchenko-Pastur) | Never used | 0 hits; the only eigenvalue computed is a positive-definiteness check in v1's effective-N code, never run (ml_route/accounting.py:200-203) |
| Entropy and information-theory features | Never used | the one "entropy" hit is a NumPy SeedSequence argument (funnel/simulator.py:192) |
| Fractional differencing | Never used | "fractional" hits are fractional holdings or exact Fraction arithmetic (multiday/book.py, sim/cost_rule.py) |
| Meta-labeling | Never used, by rule | 0 code hits; V28: "[quote removed: 19 words]" (docs/DECISIONS.md:515-518); V43 keeps it (docs/DECISIONS.md:803-804); "no meta-labeling (V28)" (E.17_RETURN.md:37) |
| Wavelets, spectral methods | Never used | 0 code hits; wavelets appear only in E.0 research notes |
| Bayesian methods and shrinkage | Bayesian: never used. Shrinkage: partly | ridge is an L2 shrinkage estimator (ml_route_v2/models.py:86); Carver's greedy optimizer shrinks the correlation matrix by 0.5 (microbook/config_build.py:100-101, E.22 design study only). No prior/posterior model, no hierarchical pooling, no Ledoit-Wolf, no Bayesian model averaging |
| DeepLOB and later deep LOB models (CNN, RNN, transformer) | Never used | v1 had a small LSTM on 5-min bars, built and timed but never trained (ml_route/lstm.py:60; E.2b_RETURN.md:189); v2 excluded "LSTM or transformer" (E.11_RETURN.md:288). The E.1 ML review set DeepLOB aside on horizon: "No source shows LOB deep-learning predictability at minutes to hours" (reports/stage_e1_ml_research.md:324) |
| Gradient-boosted trees on order-flow-imbalance features | Partly: gradient-boosted trees were used (LightGBM, E.20) but never on OFI; no OFI feature exists | ml_route_v2/models.py:116; feature list ml_route_v2/signals/generic.py:1-22 (prices, volume, clock only); E.11 rule F13 "no tick or order-book data ... one-minute OHLCV only, in every phase" (E.11_RETURN.md:298) |
| Deep OFI (Kolm-Turiel-Westray 2023) | Never used; paper not retrieved | "Passed, not retrieved (Wiley 403, SSRN blocked ...)" (reports/stage_e1_ml_research.md:67) |
| LOB label design (mid-price change labels at event horizons, label smoothing, horizons that beat costs) | Never used. Partly: cost-aware fixed-horizon labels on 1-min bars (net of D8 RT, h60/h120/hF) | ml_route_v2/targets.py; no event-time or tick-time labels, no triple-barrier |
| Pooled multi-contract models | Partly: pooled across products on bar features, never on LOB features and never tested on an unseen contract | Gate 0 family B: "ridge ... on all features, pooled across products, one model per horizon" (ml_route_v2/gate0.py:12); E.20 pooled 17 roots; v1 LSTM had a product embedding (ml_route/lstm.py:60, never trained). Sirignano-Cont (2019) is cited in reports/stage_e1_ml_research.md:206-207, not implemented |

##### Other notable methods never used

- Multiple testing beyond Holm/BH: White's Reality Check, Hansen's SPA, Romano-Wolf stepdown (0 code hits; the
  "White" hits are calendar text). Probabilistic Sharpe ratio and minimum backtest length (0 hits).
- Volatility models: GARCH, HAR-RV, realized-kernel estimators (0 hits; only EWMA sigma, multiday/constants.py:38-40,
  and realized variance as a feature).
- Cointegration and pairs (Engle-Granger, Johansen): 0 hits; the month-end NQ/ZN pair (base_rules/h2.py) is a
  calendar rule, not a cointegration trade.
- Granger causality or VAR lead-lag estimation: 0 hits; lead-lag was coded as fixed rules (K8) and as G17 lead
  returns.
- Event-time sampling: tick, volume or dollar bars (Lopez de Prado); only clock bars were built (the one "volume bar"
  hit is a declared-empty Family F file, strategy/research/f_data_native/trials.py).
- Sample-uniqueness weights, triple-barrier labels, feature-importance analysis (MDI/MDA/SHAP): 0 hits.
- PCA or factor models of returns (PCA was suggested in E1-ML-19 but "PCA is not computed", ml_route/accounting.py:43).
- Reinforcement learning, online learning, conformal prediction: 0 hits.
- Microstructure estimators: Kyle's lambda, Roll spread, VPIN, Amihud, realized spreads and markouts of the program's
  own simulated fills (the only markout numbers are from literature, E.25 R18).
- Latency and slippage measurement on the real execution venue (TopstepX), and any live or paper fill record.

#### 3. For C3: the binding constraint each stage's own return names

Categories: COST (gross below the round trip), GRAN (data granularity: 1-minute bars, no book), POWER (sample
too small for the effect), MT (multiple testing), PROP (prop-firm rules or economics), ACCESS (data or account
access), BETA (drift mistaken for edge), NONE (the return reports the outcome without naming a cause). Quotes are
verbatim; "..." marks an omission.

| Stage | Outcome | Constraint the return names | Verbatim quote | file:line |
|---|---|---|---|---|
| D.1 | 23 trials, none passes | POWER, BETA, GRAN | "These trials are underpowered, not refuted." / "A low PBO here does not mean edge; it means beta." / "[quote removed: 30 words]" | progress.md:627; :649; :669 |
| D.1 (Family C) | high-frequency reversals fail | COST and hit rate | "[quote removed: 17 words]" | progress.md:626 |
| D.1b | C-H4 refuted; Family F admits 0 | COST, then GRAN for passive fills | "[quote removed: 17 words]" / "every pattern large enough to pay for costs is statistically indistinguishable from noise." / C-H4: "It does show that nothing in 1-minute bars can establish that it would win." | progress.md:902; :903; :974 |
| D.1c | constraint audit | not PROP: COST, BETA, adverse selection, POWER | "[quote removed: 22 words]" | progress.md:1151 |
| D.1d | 7 re-tests and 28-statistic sweep fail | COST vs POWER | "[quote removed: 21 words]" | progress.md:1376 |
| D.1e | MES null defined | POWER | "47 of 95 measured members resolvable below the cost bar, 48 not" | docs/STAGES.md:47 |
| D.1f | MES classes null | none binding: a powered null | "[quote removed: 32 words]" | progress.md:2094 |
| D.1g (closed) | not run | PROP (fill rule and queue-position ban) | "TopstepX fills a limit order only when the market trades through it" / "[quote removed: 18 words]" | docs/DECISIONS.md:36-37; :43-44 |
| E.3-E.9 (cluster screens) | 9 clusters, few Tier A | NONE named in the summaries (net-of-D8 screen fails) | E.3: "[quote removed: 16 words]" E.7: "Tier A is empty, so K1 has no Holm family and no edge candidate." | E.3_RETURN.md:11-12; E.7_RETURN.md:233 |
| E.5, E.22 (confirmations) | all Tier A null; some inconclusive | POWER / thin coverage on small products | "[quote removed: 21 words]" | E.22_RETURN.md:402-403 |
| E.10 | K9 draft only | eps threshold, not RT | "for full-session holds the round trip is not the binding constraint; eps is." | E.10_RETURN.md:129 |
| E.12 | Gate 0 FAIL | COST and MT | "[quote removed: 45 words]" | E.12_RETURN.md:683-685 |
| E.13 | research only | POWER, PROP, ACCESS | trend and carry: "Confirming the edge from its own record takes 44-100+ years." / "It fails at every drawdown size on the grid ($2,000-$7,500)." / information: "Every surprise-against-consensus source (EIA storage and WPSR, USDA, economic-surprise indices) needs proprietary consensus history." | E.13_RETURN.md:190; :192; :198-199 |
| E.14 | C2 stopped | POWER | "[quote removed: 18 words]" | E.14_RETURN.md:9-10 |
| E.15 | C1 stopped twice | ACCESS | "all 642 calls returned `403 auth_account_locked`" | E.15_RETURN.md:15 |
| E.17 | H1-H5 FAIL; C1 stopped at a guard | COST | "[quote removed: 19 words]" | E.17_RETURN.md:36 |
| E.18 | C1b FAIL | regime / data span, unresolved | "A fail cannot separate "never real" from "real only in the 2019-2024 LNG-era regime"." | E.18_RETURN.md:26-27 |
| E.19 | funnel negative at zero edge | PROP economics | "[quote removed: 25 words]" | E.19_RETURN.md:15-16 |
| E.20 | H6 FAIL; search screen FAIL | COST | "[quote removed: 30 words]" | E.20_RETURN.md:562-564 |
| E.21 | trend T1/T2 FAIL with positive estimate | POWER, ACCESS (history), PROP | "[quote removed: 16 words]" / "No new data source changes this. Databento's GLBX.MDP3 has nothing before 2010." / "no venue can hold the trend book." | E.21_RETURN.md:19-20; :650; :685 |
| E.23 | five trigger-holds null | POWER (structural) | "[quote removed: 24 words]" | E.23_RETURN.md:678-679 |
| E.24 | plumbing only | none (no test) | - | - |
| E.25 | 4 paper candidates, none confirmable | POWER, latency/GRAN, PROP, fill rule | "power is 0.11-0.22 at the published sizes" / "[quote removed: 26 words]" / "[quote removed: 17 words]" | E.25_RETURN.md:324; :329-331; :331-332 |

Reading (for the lead's C3, not a verdict): across the returns the most frequently named constraint is POWER (D.1,
D.1e, E.13, E.14, E.21, E.23, E.25: seven returns; nine rows of the full table), then COST (a gross edge below the D8
round trip, D.1b, D.1d, E.12, E.17, E.20: five returns; seven rows of the full table).
GRAN is named explicitly three times (D.1 harness facts, D.1b C-H4, E.25 order-flow latency). No return names a
missing mathematical method as the cause of a failure; where models were used (E.12, E.20) they lost money out of
sample on the same 1-minute bar features the rules used.

#### 4. What the program never had

Every signal the program tested was computed from 1-minute OHLCV bars (continuous v.0 series from Databento
GLBX.MDP3), resampled at most to 5-60 minutes or rolled up to daily marks and monthly rebalances. No trade print,
order-book update, queue position or own fill was ever used as an input to a signal, label or model: "F13 no tick or
order-book data | V2.1: one-minute OHLCV only, in every phase" (E.11_RETURN.md:298), and V22 chose "more history, not
finer data (no tick or order-book purchases" (docs/DECISIONS.md:394-395). The program owns order-book data only as
cost-calibration samples: mbp-1 top of book on five fixed dates per contract (E.1_RETURN.md:105) and two MES mbp-10
and trades days that sit inside the sealed holdout-1 (sim/fill_model.py:6-18; progress.md:669); tbbo, mbo, the
statistics schema and second-level bars were never bought, and the 181 MBO days of D.1g were not bought
(docs/DECISIONS.md:30-55). Its limit-order fills are a trade-through rule on minute bars with no queue, volume or
latency model (sim/fill_model.py:50-63), and its market-order cost is a book-walk or half-spread lower bound that
excludes latency and adverse selection (sim/fill_model.py:9-18). The program has never measured its own order
latency or any real or paper fill on TopstepX or another venue. So the mathematics for continuous-time order flow,
point processes, queue and fill-probability models, optimal market making and execution, filtering and LOB deep
learning (section 2) had no data to run on: every one of those methods needs event-time book or trade data that the
program never had.

#### Corrections after review (Stage E.28, MathReviewer G2)

- MG2-16 (C1 part only): the "Reading" sentence said COST is named more often than POWER; corrected to the counts (POWER 7 returns, COST 5 returns; 9 and 7 rows of the full table). GRAN count unchanged.


## Part 2 (C2). Deep dives on the methods the program never used

Eleven deep dives by independent readers (opus, high effort), 426 fetched sources logged with sha256 under reports/stage_e28_briefs/pages/C2_<KEY>/log.tsv. Each is included verbatim (headings demoted). Every equation and evidence claim was checked by MathReviewer-FableXHigh; see Part 5.

### 2.0 All verdicts in one table

Collected mechanically from each deep dive's verdict section (C2_Firms has no verdict table; its sections 3 and 4 carry the recommendations).

| Deep dive | Method | Verdict | Reason (abridged by the deep dive) |
|---|---|---|---|
| SDE | Ito processes and Ito's lemma | use (as language) | Needed to read every other model and the C2_Control HJB work. No testable claim of its own. |
| SDE | ABM vs GBM at tick scale | use ABM, skip GBM distinctions | At 1 to 60 s the two differ by about 0.002 tick in mean (E1). ABM in ticks is the simpler working model. Neither describes the 0.25 grid. |
| SDE | Roll bounce / uncertainty zones (eta, implicit spread, efficient-price recovery) | use (descriptive) | Cheap. Directly measures tick-scale mean reversion and how large the tick is on the pilot contract. A bounce-capture rule built on it is "maybe" at best: Safari-Schmidhuber's direct E-mini verdict is negative. |
| SDE | Merton / Kou jump-diffusion fits | skip (as models); maybe (as risk accounting) | Built for option pricing, and nothing here suggests a quoting gain. The useful part is the arithmetic of the jump tail against a $0.03 round-turn margin (section 3), which needs no fitted model. |
| SDE | Jump tests (BV, Lee-Mykland, ASJ) | maybe (descriptive, data cleaning) | Useful for labelling events and splitting markouts. Fragile: spurious detections are up to 90%, and they are an ex-post flag. As a real-time quote filter I expect a null. Use the noise-robust variants at 5 s if used. |
| SDE | OU process, exact AR(1) estimation, half-life, bias checks | use (as an estimation tool) | Gives the shelf life of signals such as imbalance against latency. The bias analysis is a guard against spurious "fast mean reversion" from short windows. Skip OU price mean reversion as a stand-alone strategy: no cost-inclusive evidence at this scale, and Avellaneda-Lee decayed post-2002. |
| SDE | RV / TSRV / uncertainty-zones RV | use (as a measurement tool) | Cheap and well founded. Gives the volatility state for conditioning fills and markouts and for touch-rate baselines. Not a strategy. Declare K, or c, and the windows in advance. |
| SDE | Diffusion touch probability vs measured fills | use (pilot diagnostic) | The gap between Brownian touch rates and observed fill rates measures the queue effect directly, with no model fitting. |
| Hawkes | Homogeneous Poisson | use, as a null only | It is the benchmark every clustering claim and every fill model must beat; it is wrong as a description (over-dispersion). |
| Hawkes | Inhomogeneous (seasonal) Poisson | use | Mandatory baseline and deseasonaliser; without it Hawkes fits read seasonality and regime shifts as self-excitation (measured: true n = 0 fitted as 0.956). |
| Hawkes | Univariate Hawkes, exponential or sum-of-exponential kernel | use | Cheap (seconds per day on the laptop), exact O(N) likelihood, and its intensity is an EWMA event count with a principled decay; the building block for H-C2-1 to H-C2-3. |
| Hawkes | Univariate Hawkes, power-law kernel | maybe (descriptive only) | Fits E-mini data better (HBB 2013) but is the main source of biased branching ratios (FS 2015); not needed for second-scale fill and markout questions. |
| Hawkes | Multivariate Hawkes, low dimension (buy/sell market orders, up/down mid moves) | use | Directly models one-sided pressure and mid reversion around a passive fill; laptop-sized; tbbo or mbp-1 suffice. |
| Hawkes | Multivariate Hawkes, high dimension (limit orders, cancels by level; Large-style resiliency) | maybe | Descriptive value (refill speed after a trade on MES), but part of the excitation is sub-millisecond (0.3 ms for the fast, localized influences, BJM 2016), below this program's reaction time; needs mbo for clean cancel and queue data. |
| Hawkes | State-dependent Hawkes and ratio models (book imbalance, spread) | maybe | The only Hawkes-family variants with documented out-of-sample predictive gains (Toke-Yoshida, Sfendourakis-Toke), but on stock trade signs, without latency or costs; better treated as features inside the ML readers' pipeline. |
| Hawkes | MLE with the O(N) recursion | use | Standard, consistent, recovers parameters on synthetic data; multi-start required. |
| Hawkes | Time-rescaling goodness of fit (KS, Ljung-Box, excess dispersion) | use, as a gate | Cheap and standard, but measured here to pass a misspecified model, so it cannot be the only check. |
| Hawkes | Nonparametric kernels (Wiener-Hopf, INAR binning) | maybe | One-off on the first pilot month to choose the kernel family and see the time scales; INAR is a VAR on counts that fits the program's tools. tick's EM learner failed here; own code needed. |
| Hawkes | Nonparametric NPHC (integrated cumulants) | skip | Built for and tested at d = 10 to 100 (MemeTracker top 100 sites); this program has D <= 8. |
| Hawkes | Branching ratio as endogeneity or crash-warning signal | skip as a signal | Contested estimates (FS 2012 vs HBB 2013 vs FS 2015), no out-of-sample warning test found, no trading result. |
| Hawkes | Hawkes intensity forecasts (H-C2-1) | use, as a gate | Shows whether the model class carries day-ahead information on this contract before any trading test. |
| Hawkes | Hawkes-driven fill-probability model (H-C2-3) | maybe, promote to use if the pilot shows the Poisson fill model is miscalibrated | Fill models decide every passive-strategy backtest; no published validation against small resting orders on CME found. |
| Hawkes | Short-horizon direction from plain Hawkes intensities (H-C2-4) | skip | Out-of-sample evidence negative: plain Hawkes loses to "same as last" on more than 90 % of stock-days (Sfendourakis-Toke 2021); 50 % global accuracy (Toke-Yoshida 2020). |
| Hawkes | Adverse-selection conditioning of passive fills (H-C2-2) | use | The one trading-relevant test; it uses the pilot's own markouts; theory (Cartea-Jaimungal-Ricci) says ignoring short-term alpha gets a passive trader adversely selected. |
| Hawkes | Hawkes-driven market-making control models | skip for now | Evidence is in-model simulation only; belongs to the control reader; revisit only if H-C2-2 finds a toxic-flow effect. |
| Hawkes | Neural temporal point processes (EasyTPP, neural Hawkes) | skip | Needs GPU work, many configurations (all count in N), benchmark saturation ("all the best to-date models make poor predictions on time of future events"), and no cost-inclusive trading evidence. |
| LOB | CST (2010) birth-death queues, Laplace probabilities | maybe | Cheap, interpretable baseline for fill-before-move (F4) and mid direction; Result A reproduces exactly, but I could not reproduce its fill-before-move Table 4, and the model has no adverse-selection channel, so it cannot say whether a fill is worth having. Use only as a benchmark inside H1. |
| LOB | Cont-de Larrard (2013) level-1 Markov model | use | Zero-parameter direction probability, phi ~ (2/pi) arctan(q_b/q_a), exact at index-future queue sizes (my check: 4 decimals at 300/100); gives the probability of the adverse (queue-depletion) path for a back-of-queue order. One configuration. |
| LOB | Queue-reactive model (HLR 2015) and extensions | maybe (later) | A good simulator for counterfactual placement policies, but it is a tool for after the pilot shows that some passive fills are worth having; each variant (Hawkes, sizes, deep) is another configuration. mbp-10 suffices for intensities; mbo removes its cancellation assumptions. |
| LOB | Queue imbalance (Gould-Bonart 2016) | use | One logistic curve; strong for large-tick books (AUC 0.75-0.81 on large-tick stocks); serves as the conditioning variable for H4b. Direction is not profit; latency erodes it (section 12). |
| LOB | Microprice (Stoikov 2018) | maybe | Better fair-value reference than the mid for markouts and a natural filter (H5), but it overlaps with imbalance, the full paper was not available to me, and every bucket choice is a configuration. |
| LOB | Queue-position value (Moallemi-Yuan; Dahlstrom et al.) | use | The decision framework for the whole direction: value = fill probability x (half-spread - adverse selection). Their own numbers turn negative at the back of the queue once the Nasdaq rebate is removed (-0.043 tick for BAC). H6 is the pilot's go/no-go. Needs mbo for positions other than the back. |
| LOB | Survival models (LMZ 2002) | use | Kaplan-Meier with censoring is the correct way to report the pilot's fill rates; a generalized-gamma AFT is a cheap covariate model. LMZ's warning on hypothetical fills shapes the pilot's fill rule. |
| LOB | Deep fill-probability (MMW 2022; Arroyo et al. 2024) | skip for now | Better AUC (0.62 to 0.72 at 1 minute in MMW) and better likelihood scores, but evaluated on implementation shortfall or likelihood, not on post-fill markouts; MMW tuned the threshold on the test month; many configurations; needs 12 months of labels to match MMW. Revisit only if H6/H10 find value somewhere. |
| LOB | FIFO vs pro-rata (CME) | use | MES is FIFO per CME; queue-position models apply. Pro-rata products (SOFR Allocation, 2-lot minimum) are a poor fit for 1-lot passive orders. |
| LOB | Bouchaud et al. (2018) / Wyart et al. markout identity | use | Gives the headline test H10: mean net markout = S/2 - adverse move - fee > 0? Wyart et al.'s "weakly profitable" result is for a participant with average queue luck, a ceiling for a slow one. |
| Control | Dynamic programming / HJB | use (as a tool) | The language for writing any passive policy as a pre-declared feedback rule; tiny ODE systems, laptop-scale. Not a source of edge. |
| Control | Ho and Stoll (1981) | skip | Historical foundation; monopolist-dealer setting does not fit a CLOB participant; original not retrieved. |
| Control | Avellaneda and Stoikov (2008) | skip as a strategy; use as background | The approximate quotes misbehave at futures horizons (section 3.5b: 6-tick skew for one contract); no edge mechanism; negative cost-inclusive test (Falces Marin 2022). |
| Control | GLFT (2013) | maybe (as the inventory cap inside another rule) | Exact bounded-inventory quotes; on a one-tick book they reduce to "touch, cap at Q" (section 4.5c). H-GLFT1 tests whether that policy alone pays; prior evidence says it will not. |
| Control | Gueant (2016 book, 2017 paper) | use as reference | Best single treatment; general intensities allow a non-parametric fill curve; no extra configurations. |
| Control | Cartea, Jaimungal, Penalva (2015) and CDJ (2018) | maybe, leaning use for the measurement | The only family with an edge mechanism (book-imbalance gating against adverse selection). The pilot's conditional markouts are its inputs (H-CJ1); a gated policy (H-CJ2) is testable, but the published gains shrink with realistic fills and assume zero latency and no fees. |
| Control | Almgren and Chriss (2000) | skip for a 1-lot trader | Nothing to schedule for one contract; relevant only if position sizes grow. |
| Control | Discrete-tick models (Guilbaud-Pham, Gao-Wang, queue-reactive, Abergel-Hure-Pham) | use Gao-Wang criterion; maybe queue-reactive as simulator; skip the high-dimensional MDPs | Gao-Wang gives a cheap, decisive go/no-go (H-GW1); queue-reactive estimation gives a fill simulator; full book-state MDPs are simulation-only in the fetched evidence. |
| Control | Fill-intensity calibration | use | Needed for every passive test; prefer queue-aware estimators (mbo exact, mbp-10 inferred) over trade-through counting. |
| Filter | Kalman filter, local level (efficient price + noise) | maybe | Cheap and exact for its assumptions, and the q/r decomposition is a useful pilot measurement. As a signal it is an EWMA with a principled span; the sub-second deviations it could detect are what co-located firms trade first. Worth one pre-registered test (H-KF1) at most. |
| Filter | Kalman filter, dynamic hedge ratio | skip | Needs a second contract the pilot does not buy, pays two round trips, and the cost-inclusive evidence found is either gross-only (Montana et al.) or implausible (He et al.). |
| Filter | Extended / unscented Kalman | skip as a separate method | An implementation detail of a nonlinear model. If a nonlinear model is used, fix the variant in advance; never choose it on results. |
| Filter | Particle filter (SV) | skip for now | Filtering is cheap, but at one-second sampling it should add little over an EWMA of squared changes; parameter estimation is the hard, expensive part, and no cost-inclusive intraday trading evidence was found. Revisit only if the pilot shows that discreteness (tick-grid noise) dominates. |
| Filter | HMM / Hamilton regime switching as a gate | maybe (one pre-registered gate; worth one test, not evidence of an intraday effect) | The only method here with a clear role for a passive strategy: deciding when not to post. Positive out-of-sample, cost-inclusive evidence exists for HMM gates at daily frequency (Bulla et al.), and the computation is minutes on the laptop. The risks (look-ahead via smoothing or Viterbi, label switching, configuration grids) are controllable by the section 6 protocol. Expect a modest effect; the regime-forecasting literature (Engel; Bessec and Bouabdallah) warns that misclassification erodes gains. |
| Filter | HMM as a return forecaster (directional) | skip | The program's directional tests failed on cost; the one intraday futures HMM study found is pre-cost dominated, one year long, and aggressive. |
| StatsRMT | Marchenko-Pastur law, eigenvalue clipping | skip for the pilot; maybe as a diagnostic on the trial matrix | One contract has no cross-section: with 40 book fields and about 2 million 1-s snapshots the noise band is 1 +- 0.009 (section 1). On the trial matrix it gives an effective-N diagnostic (R1), but the MP factor count is badly anti-conservative as N (5 against a Monte Carlo-matched 112 in the measured design) and must never stand in for N. |
| StatsRMT | Rotationally invariant estimator (Bun, Bouchaud and Potters 2017) | skip | Same reason: needs many assets. Evidence is out-of-sample portfolio risk on stock panels with N >= 100, not returns. Revisit only if a multi-contract passive-order allocation is ever built. |
| StatsRMT | Ledoit-Wolf linear shrinkage | maybe (as a default regularizer, not a hypothesis) | Useful only if the frozen pipeline fits a linear markout model on many features with a few thousand fills; there q = p/n is small (for example 64/5,000 = 0.013) and the gain is modest. Cheap and standard. Adds no hypothesis and no trials if fixed in advance. |
| StatsRMT | Ledoit-Wolf nonlinear shrinkage | skip | Built for large p/n; no cross-section here. Evidence is stock-portfolio variance. |
| StatsRMT | James-Stein | use (as the simplest form of E1) | Closed form; directly shrinks the grid's per-configuration markouts toward the grand mean. It is a theorem about total squared error, not about the selected best (Andrews et al.), so it complements the DSR rather than replacing it. |
| StatsRMT | Empirical-Bayes shrinkage of many strategies' Sharpe ratios or markouts | use | The Bayesian answer to the winner's curse that the DSR answers by deflation. The finance evidence is cross-sectional equities: shrinkage of published anomalies is small (Chen and Zimmermann), EB-selected data-mined strategies held up out of sample before 2004 and weakened after (Chen and Dim, gross of costs). Must be declared with the grid; every configuration still counts into N; the lead decides whether a DSR gate stays on top (my reading: keep both). |
| StatsRMT | Hierarchical (multilevel) models | maybe | Needs at least 3 families and several hundred fills per configuration. Jensen, Kelly and Pedersen show joint estimation increases discoveries, so it is less conservative than Holm when families are strong. Use only with the family structure and priors frozen before data. |
| StatsRMT | Bayesian model averaging | maybe, leaning skip | Relevant only if the traded model is a linear markout regression with model uncertainty. Evidence is non-finance examples and monthly stock-return predictability (Avramov), not order-book data and not cost-inclusive. Under V43 the whole averaged model space is one frozen pipeline, and counting it as 1 trial is the lead's call. |
| StatsRMT | Shannon entropy and entropy rate of discretized price changes | maybe (one pre-declared feature, I1) | Cheap and well defined. Published estimates put stock price changes within 0 to 0.10 bits of maximal entropy (Fiedor), close to estimation error. Fiedor states that predictability is not profitability. No cost-inclusive trading result was found. |
| StatsRMT | Lempel-Ziv complexity | skip | Biased in short windows; highly correlated with CTW (Fiedor); in the worked example it is biased low where the block estimator is not, so it adds nothing over I1 but a trial. Usable only as a whole-day regime variable. |
| StatsRMT | Approximate entropy (ApEn) | skip | Biased by self-matches (Delgado-Bonal and Marshak); rankings flip with the tolerance r. |
| StatsRMT | Sample entropy (SampEn) | maybe, as a variant only | Better than ApEn, but it adds a configuration per (m, r, window) and has no finance evidence. Prefer one entropy feature (I1) to several. |
| StatsRMT | Mutual information (KSG estimator) | use as a diagnostic only | Good nonlinear dependence measure, low bias (Kraskov et al.). Used to select features, every screened feature counts into N; used as a report on pre-fixed features, it adds nothing. No finance trading evidence. |
| StatsRMT | Transfer entropy (Schreiber 2000) and lead-lag tests | maybe, leaning use (I2) | The only information-theory tool tied to the latency question. Huth and Abergel find 60% accuracy for lead-lag on tick data but no profit with market orders, and leave market making open; the response time (about 1 s) is above this program's tens of milliseconds, but not by much. For Gaussian data TE equals Granger causality up to a factor of 2 (Barnett et al.), so a linear Granger test is the baseline. No cost-inclusive out-of-sample TE trading result was found. |
| AFML | Fractional differencing (FFD, minimum d by ADF) | **maybe** | Cheap and causal, but its signature evidence (passes ADF, 0.995 correlation with the level) is reproduced on pure noise with the one-lag ADF the rule uses (section 1.5), and d* moves with the sample. At most one optional feature variant, counted in N. |
| AFML | Triple-barrier labels | **use** | The natural, honest target for a post-then-exit passive order. Its value is in definition, not prediction. Declare the barriers ex ante. |
| AFML | Meta-labeling | **use (as architecture), with caution** | A fixed simple primary rule plus a learned filter keeps the side decision out of the search. Published support is thin, comes from the method's promoters and is measured in precision. For passive orders, simulate the whole post/cancel policy (selection effect, section 3.3). |
| AFML | Sample uniqueness weights / sequential bootstrap | **maybe** | Always report n_eff and HAC inference. The weights themselves are optional, and I found no independent evidence. |
| AFML | Purged k-fold + embargo | **use** | Necessary hygiene for model selection with overlapping labels. Use session-aligned folds, with gaps of H + c tau. |
| AFML | CPCV | **use (diagnostic only)** | Supplies the path matrix for PBO/CSCV and DSR. Its paths are correlated, and it is not the final test. One forward hold-out decides (V43). |
| AFML | Wavelets (Haar/Daubechies, MODWT, MRA) | **maybe** | Good for describing which scales carry markout variance, and cheap causal features. MRA and full-sample decompositions leak (section 7.5), and published forecasting gains are largely leakage. |
| AFML | Wavelet denoising | **skip** | No forecasting benefit shown, two-sided by construction, and adds a configuration for nothing. |
| AFML | Periodogram | **use (diagnostic)** | Fixes the number of harmonics for the periodicity model, and shows long memory and the daily cycle. |
| AFML | Intraday periodicity (A&B flexible Fourier form) | **use (mandatory baseline)** | Every order-book model must beat a time-of-day-only baseline. It is also the stratifier for the fill model. Not an edge by itself. |
| DeepLOB | DeepLOB | maybe | Fits the data (mbp-10) and the laptop (60k params, 8 to 34 h per configuration); worth one pre-registered test as an adverse-selection filter after simple baselines. Not as a stand-alone direction strategy: no cost-inclusive evidence anywhere, thresholds below one MES tick. |
| DeepLOB | FI-2010 | skip | Normalised, 2010, 10 days, cannot be backtested; zero weight in any decision. |
| DeepLOB | TransLOB | skip | Its headline result did not reproduce (LOBCAST: 59.4 against a claimed 87.3). |
| DeepLOB | DeepLOB-Seq2Seq / DeepLOB-Attention | skip (maybe later) | No material gain over DeepLOB on LSE (F1 68.09 vs 68.40 at k = 20), 2.8x the training cost; multi-horizon output only matters if DeepLOB passes first. |
| DeepLOB | HLOB | skip | Complex, mixed results even in-sample, extra researcher choices; keep its finding that large-tick books are more predictable as a prior for MES. |
| DeepLOB | TLOB | skip | 10^7-scale parameters; with a spread threshold its F1 falls toward chance. |
| DeepLOB | MLPLOB / MLP baseline | use (as baseline) | Matches or beats deep models in three independent studies; cheap. |
| DeepLOB | BiN-CTABL | maybe (as small baseline) | Most robust in LOBCAST, 1.1 x 10^4 params; known here only through LOBCAST [paper not fetched]. |
| DeepLOB | Deep models on MBO | skip (model); the mbo data's queue position: use if a fill model is needed | MBO-only models were about 6.6 F1 points worse than DeepLOB; ensemble +0.6. |
| DeepLOB | LOBCAST protocol (seeds, reproduce-before-trust) | use | Directly prevents the failure it documents. |
| DeepLOB | Briola et al. transaction metric pT and one-tick label | use | A transaction-level primary metric and a tick-based threshold suit a pre-registration. |
| DeepLOB | Lucchese et al. model confidence sets | maybe | Sound way to compare several models against no-skill; overlaps the program's Holm/DSR tools. |
| DeepLOB | Dixon trade information matrix (CME ES) | use | The only published framework linking a classifier's confusion matrix to P&L under fill probabilities; maps onto the pilot. |
| DeepLOB | Eurodollar uncertainty sizing | skip | Edge dies at 12% of the spread; sizing is irrelevant for a fixed 1-lot. |
| DeepLOB | Sirignano-Cont universal model | skip | Supercomputer-scale; its pooling lesson argues against judging deep models on one contract. |
| OFI | OFI, level 1 (CKS 2014) | **Use** as a feature and as a data check | Costs nothing to compute from mbp-10; its contemporaneous linearity is a sanity test of the purchased data; as a 1-s pre-fill feature it is the obvious first test of adverse selection of passive fills (H-OFI-1). Not a standalone signal: contemporaneous only. |
| OFI | Multi-level OFI (XGH 2018) | **Maybe** (fold into integrated OFI) | Better contemporaneous fit with ridge, especially for large-tick books; on its own it adds trials without a separate trading use. |
| OFI | Integrated OFI (CCZ 2023) | **Use** as the single depth-normalized flow feature | One frozen PCA weight vector replaces a choice among ten levels, which saves trials. |
| OFI | Cross-impact (CCZ 2023) | **Skip** for the one-contract pilot; maybe later | Needs a second contract's book; one-minute forecasts were negative out of sample even in the paper; ES/MES lead-lag is a microsecond-to-millisecond race (BCS, ABO). |
| OFI | Deep OFI (Kolm et al. 2023) | **Skip** for now; maybe after a positive H-OFI-1/H-QI-1 | Effective horizon about two price changes (milliseconds to half a second); no cost-inclusive result seen; the only retail-style replication failed in forward test because of processing delay; GPU training is feasible but adds architecture and horizon trials. Full text not read. |
| OFI | Queue imbalance (Gould-Bonart 2016) | **Use** | Simplest and most robust feature for the passive-order decision on a large-tick contract; the only feature with published evidence (Stoikov-Waeber) of retaining most of its value at 100 ms latency in an execution use. H-QI-0 replicates it on CME data for 1 trial. |
| OFI | Trade-flow features | **Use** as controls only | CKS: trades add little once OFI is in; free in mbp-10. |
| OFI | Gradient-boosted trees on OFI features | **Maybe** (one secondary configuration) | Program already runs LightGBM; Aït-Sahalia et al. find trees add little over LASSO at high frequency; declare the linear model primary. |
| OFI | Predictive vs contemporaneous R² discipline | **Use** (mandatory reporting) | Prevents reading 65-87% contemporaneous R² as forecastability; R²_pred = ρ²R²_c under the linear AR(1) assumptions of 7.2. |
| OFI | Labels | **Use** cost-adjusted markouts of a 1-lot passive fill (the pilot's outputs) as the label; triple barrier only for a taker test | Mid-to-mid labels are not tradable; MES taker barriers need 74-83% hit rates (8.3). |
| OFI | Latency-decay measurement (H-LAT-1) | **Use** | The single most decision-relevant measurement for a tens-of-milliseconds trader, and cheap given nanosecond timestamps. |
| OFI | Sniping share (H-SNIPE-1) | **Use** | Directly tests whether passive MES can break even (1.2% toxic-fill ceiling); a likely negative that would save trials. |
| OFI | Any taker strategy on MES driven by order-flow forecasts | **Skip** | Hurdle about 2 ticks; published predictability is a fraction of a tick and gone within tens of milliseconds. |
| OFI | ID | Test | Trials if horizons fixed in advance If all three markout horizons |
| OFI | H-QI-0 | Queue imbalance predicts next mid move on the CME contract (AUC > 0.5) | 1 1 |
| OFI | H-OFI-1 | Pre-fill signed integrated OFI predicts 10 s passive-fill markout | 1 3 |
| OFI | H-QI-1 | Own-side queue imbalance predicts passive-fill markout | 1 3 |
| OFI | H-LAT-1 | H-QI-1 still holds with the feature lagged 100 ms | 1 3 |
| OFI | H-SNIPE-1 | Toxic-fill share exceeds the 1.2% MES break-even | 1 1 |
| OFI | H-GBT-1 | LightGBM beats the linear markout model (one frozen hyperparameter set) | 1 3 |
| OFI | H-DOF-1 | deepOF R²_OS > 0 at a fixed event horizon | 1 to 6 n/a |
| OFI | H-XI-1 | ES OFI leads MES (needs second contract) | 1 per lag-horizon pair n/a |
| Pooled | Sirignano and Cont universal LSTM (full scale) | skip | Needs hundreds of instruments and years of message data; target is next-mid direction, not a fill or markout; no cost-inclusive evidence; the one transferable lesson (pool where data are thin, test on unseen instrument and unseen time) is kept in Section 7. |
| Pooled | Sirignano-Cont-style small LSTM as a direction filter on one contract (H-SC1) | maybe | Cheap on the laptop; only useful as an adverse-selection filter; must beat a tree baseline; up to 4 configurations. |
| Pooled | Sirignano (2019) hazard ("spatial") output layer for markout distributions (H-S1) | maybe | A good way to model the full markout distribution in ticks with few parameters; but it is a per-contract model and the tail needs many fills. |
| Pooled | Lucchese et al. volume representation and per-contract thresholds | use (as feature and label conventions) | Tick-indexed volumes and per-contract label thresholds are what pooling requires; no extra trials if fixed in advance. |
| Pooled | Lucchese et al. model confidence set | maybe | Sound for comparing a small model set against no-skill; overlaps the program's Holm/DSR tools; few windows in 4 months. |
| Pooled | Depth-scaled OFI (Cont, Cucuringu and Zhang) | use | Unit-free across contracts by construction; also gives lagged cross-contract features (ES/NQ flow for MES) without pooling. |
| Pooled | DeepLOB-style zero-shot transfer test | use (as a validation design) | A leave-one-contract-out, out-of-time test is cheap once a pooled model exists; pre-name the contract. |
| Pooled | Full pooling of 2 to 3 contracts (phase 2) | maybe | Only after phase 1 passes; only contracts that match on tick regime and sigma-in-ticks; effective sample gain is limited by co-movement (Section 6.4); adds to N. |
| Pooled | Partial pooling (contract indicator, shared core as in QuantNet, or random-effects shrinkage) | maybe (preferred over full pooling if phase 2 runs) | Lets each contract keep its own level while borrowing strength; shrinkage is transparent and cheap. |
| Pooled | Pooling across very different contracts (e.g. MES with MNQ, or with non-equity roots) | skip | Sigma in ticks differs by 4.2x (MES vs NQ); Lucchese et al. found universal models inconsistent even within one exchange; LOBCAST warns about fixed thresholds across instruments. |
| Pooled | Cloud GPU | skip for phases 1-2 | Not needed at this scale; revisit only for a grid the lead has already counted. |


### 2.1 Stochastic calculus and continuous-time models (Ito, jump-diffusions, OU)

Source file: reports/stage_e28_briefs/C2_SDE.md.

#### C2_SDE: stochastic calculus and continuous-time models of prices and order flow

Stage E.28, Part C2 deep dive. Worker C2_SDE (opus, xhigh), written 2026-10-21 (PDT).
Pages: reports/stage_e28_briefs/pages/C2_SDE/ (log.tsv lists every fetch, including failures).
Worked examples: reports/stage_e28_briefs/work/C2_SDE/C2_SDE_examples.py, output in
C2_SDE_examples_out.txt (sha256 27ffc12b...e680b9). The examples use synthetic numbers only. No market
data was read. Nothing here is registered, and nothing here changes N (538). Where a section proposes a
hypothesis and a number of configurations, that is a proposal for the lead. The lead decides what
counts toward N.

How to read this file. Every claim from a source has a verbatim quote in the evidence table (section 12)
and a saved file. Equations carry the paper's own equation number when the fetched text shows it.
Anything I could not check against fetched full text is marked [unverified], with the reason.
Derivations I wrote myself are marked [derived], with their assumptions.

##### 0. Setting and the numbers used throughout

- Instrument used for examples: MES. The tick is alpha = 0.25 index points, the tick value is $1.25,
  and the round-turn commission is $1.22. All three come from the repo: rules/products.py, line
  `_p("MES", "sp500", MICRO, "0.25", "1.25", "5", 122, ...)`, with the commission sourced in that file
  to the Topstep facts F3.7/F3.6. The CME spec page could not be read: the Wayback capture renders
  the table in JavaScript, so it is logged as not used.
- Illustrative volatility: an index level of P0 = 5000 and 15% annualised volatility. That gives a
  daily volatility of 0.15/sqrt(252) = 0.945%, or 47.25 points. If all of that variance falls in the
  23,400-second regular session, the per-second standard deviation is 47.25/sqrt(23400) = 0.309
  points = 1.24 ticks. Over 10 s it is 0.977 points (3.91 ticks), and over 60 s it is 2.39 points
  (9.57 ticks). These are round numbers for teaching, not estimates (C2_SDE_examples_out.txt, E1).
- The pilot (READER_RULES): one Databento schema (mbp-10, mbo or tbbo) for one CME contract over
  about 4 months. It measures fill rates, queue times and 1/10/60 s markouts of a 1-lot passive order.
  Latency from the operator's location to Aurora is tens of milliseconds, with no co-location.
- Markout convention used here: for a passive buy filled at price p_f at time t, the markout at
  horizon h is m(t+h) - p_f, where m is the mid-price. A sell takes the opposite sign. Units are ticks
  unless stated.

---

##### 1. Ito processes and Ito's lemma

**(1) Core idea.** An Ito process models a price as a drift plus a "noise integral" against Brownian
motion. Ordinary calculus breaks for such paths, because the squared increments of Brownian motion do
not vanish: they add up to elapsed time. Ito's lemma is the chain rule with that extra second-order
term. Almost everything later in this section builds on it: the GBM and OU solutions, the
quadratic-variation target that realised variance estimates, and the HJB equations behind
Avellaneda-Stoikov (which belong to C2_Control).

**(2) Key equations.**

- Ito process: dX_t = mu_t dt + sigma_t dB_t. Here B_t is a standard Brownian motion, mu_t is the
  drift (expected change per unit time), and sigma_t is the instantaneous volatility. Both are adapted:
  they may depend on the past, but not on the future.
- Quadratic variation (MIT 18.S096, Lecture 17, Theorem 2.5): over a partition of [0,T] whose mesh goes
  to 0, sum_i (B_{t_{i+1}} - B_{t_i})^2 -> T with probability 1. In shorthand, (dB_t)^2 = dt. For X,
  the quadratic variation is [X]_T = integral_0^T sigma_t^2 dt. This "integrated variance" is the target
  that realised variance estimates (section 6).
- Ito's lemma (MIT 18.S096, Lecture 18, Theorem 1.1): for a smooth f(t,x),
  df(t,X_t) = ( df/dt + mu_t df/dx + (1/2) sigma_t^2 d2f/dx2 ) dt + sigma_t (df/dx) dB_t.
  Note: the theorem line in the fetched notes prints the dB_t coefficient as df/dx alone. The proof
  line directly below it carries the sigma_t factor, which is the correct form.
- Derivation summary (from the same notes): expand f to second order,
  df = f_t dt + f_x dX + (1/2) f_xx (dX)^2. Then (dX)^2 = sigma^2 (dB)^2 + 2 mu sigma dt dB + mu^2 dt^2.
  Keep (dB)^2 = dt, and drop dt dB and dt^2, which are of higher order. Assumptions: f is once
  differentiable in t and twice in x, with continuous derivatives, and mu and sigma are adapted and
  integrable.

**(3) Data.** None by itself. It is a tool.

**(4) What it decides.** Nothing directly. It turns a model of dX into a model of any function of X:
log-prices, P&L, inventory value.

**(5) Worked example.** Take f = log S for a geometric Brownian motion dS = mu S dt + sigma S dB. Ito
gives d log S = (mu - sigma^2/2) dt + sigma dB. The term -sigma^2/2 is the "Ito correction". At MES tick
scale it is negligible. With zero log-drift, the gap between the GBM mean E[S_h] and S_0 is
S_0 (exp(sigma^2 h/2) - 1). That is 0.00057 points (0.0023 ticks) over 60 s, and 0.034 points (0.14
ticks) over one hour (E1). Over the horizons the pilot measures, the correction cannot be told apart
from zero.

**(6) Pilot hypothesis.** None of its own. The testable consequences appear in sections 2 to 7: the
martingale property behind markouts, and quadratic variation behind volatility estimates. It adds 0 to N.

**(7) Compute.** None.

**(8) Evidence.** It is mathematics, with no empirical claim to test.

---

##### 2. Arithmetic and geometric Brownian motion at tick scale, and the discreteness that replaces them

**(1) Core idea.** ABM (dS = mu dt + sigma dB) and GBM (dS = mu S dt + sigma S dB) are the two baseline
continuous price models. At 1 to 60 s on MES they are indistinguishable. The real issue at this scale is
that neither model is right. The price lives on a 0.25-point grid, the spread is at least one tick, and
the last trade price bounces between bid and ask. The useful models at this scale treat the observed
price as a latent continuous "efficient" price X_t plus a discretisation or noise. Two of them are
covered here: the Roll bid-ask bounce model, and the uncertainty-zones model of Robert and Rosenbaum for
large-tick assets.

**(2) Key equations.**

- ABM: S_t = S_0 + mu t + sigma B_t (MIT 18.S096 L18, Example 1.3(i): "Brownian motion with drift").
  GBM: S_t = S_0 exp((mu - sigma^2/2) t + sigma B_t) [derived from the L18 Example 1.3(iii)
  computation for exp(mu t + sigma B_t), by setting the drift of log S to mu - sigma^2/2].
- Roll model [unverified: Roll (1984) was not fetched; the derivation below is complete]. The trade
  price is p_t = m_t + (s/2) q_t, where m_t is a martingale efficient price, s is the spread, and
  q_t = +1 for a buyer-initiated trade, -1 for a seller-initiated one. The q_t are i.i.d. with mean 0,
  independent of m. Then dp_t = dm_t + (s/2)(q_t - q_{t-1}) and
  Cov(dp_t, dp_{t-1}) = (s^2/4) Cov(q_t - q_{t-1}, q_{t-1} - q_{t-2}) = -(s^2/4) Var(q) = -s^2/4.
  With s = 1 tick = 0.25 points, this is -0.0156 points^2. Trade-price returns are negatively
  autocorrelated even when the efficient price is a martingale. That is why markouts and volatility use
  the mid or microprice, not the last trade.
- Uncertainty zones (model: Robert and Rosenbaum 2011; estimator consistency: Robert and Rosenbaum 2012, per Dayri and Rosenbaum's ref. [35]; as summarised with equations in Dayri and Rosenbaum,
  arXiv 1207.6325, section 2):
  - An "alternation" is a one-tick move in the opposite direction to the previous move. A
    "continuation" is a one-tick move in the same direction. Let N^(a) and N^(c) be their counts over
    [0,t].
  - Estimator: eta_hat = N^(c) / (2 N^(a)), with eta in [0, 1/2].
  - Efficient price at the i-th price change: X_{t_i} = P_{t_i} - sign(P_{t_i} - P_{t_{i-1}}) (1/2 - eta) alpha,
    where alpha is the tick.
  - Realised variance on the recovered X (their eq. (3)): sigma_hat^2_[0,t] = sum_{t_i<=t} (X_hat_{t_i} - X_hat_{t_{i-1}})^2.
  - Interpretation, quoted: if eta is small, "there is a lot of mean reversion in the price" and "the
    tick size is very large". If eta is near 1/2, the price behaves like a sampled Brownian motion.
    2 eta alpha acts as an "implicit spread".

**(3) Data.** The eta estimator needs only the sequence of price changes of a single price series: last
trade, or mid. Any of mbp-10, mbo or tbbo carries it, since tbbo has trades with the BBO. Four months of
one contract gives thousands of price changes per session. The count is not known until the pilot, so
this is a guess. That is far more than needed to estimate a ratio of counts.

**(4) What it estimates.** eta measures tick-scale mean reversion, and with it how "large" the tick is
relative to how precisely traders locate the efficient price. It also gives a noise-corrected efficient
price and its realised variance.

**(5) Worked example (illustrative counts).** Suppose a session has 4,000 one-tick changes in the last
traded price: 2,800 alternations and 1,200 continuations. Then eta_hat = 1200/(2 x 2800) = 0.214. The
implicit spread is 2 eta alpha = 2 x 0.214 x 0.25 = 0.107 points (0.43 tick). Now let the trade price
tick up from 5000.00 to 5000.25. The efficient-price estimate is
5000.25 - (0.5 - 0.214) x 0.25 = 5000.25 - 0.0715 = 5000.18. That is 0.29 tick below the new trade price,
on the side the price came from. This is what "more alternations than continuations" means: the next
trade-price change is more likely to be back down. Whether a passive order can earn that bounce after
costs is worked out in section 7.

**(6) Pilot hypotheses.**

- H-SDE-ETA (descriptive). H0: eta = 1/2 on the 1-lot contract's mid-price series, against the one-sided
  alternative eta < 1/2 (eta = 1/2 is the boundary of the model's admissible range; MathReviewer MG1-07). Statistic: the daily
  eta_hat, with a day-block bootstrap confidence interval whose upper end is compared with 1/2. Sample: the pilot's full window. This is a
  description of the market, not a trading rule. I propose 0 configurations, with the lead's decision
  reserved.
- H-SDE-BOUNCE (a rule). This is the rule Safari and Schmidhuber describe and doubt: post a buy at the
  lower price just after an up-tick, and a sell at the higher price just after a down-tick. Statistic:
  the mean cost-inclusive markout per fill at the pre-declared horizon, one-sided, with day-clustered
  standard errors. Configurations: 1 (one horizon fixed in advance), or 3 if all of 1/10/60 s are tested.

**(7) Compute.** Counting and one pass per day. The laptop handles it.

**(8) Evidence.**
- Safari and Schmidhuber (arXiv 2501.16772, 2025) describe exactly this tick oscillation of S&P 500 futures with a 0.25 tick (the E-mini grid). They
  write that it [quote removed: 18 words] and that any "market maker fee" is compensation for the risk that "the price does not revert
  but runs away". This is negative evidence, and it comes from the closest source to our setting.
- Dayri and Rosenbaum give the theory, not trading results.

---

##### 3. Jump-diffusions: Merton (normal jumps) and Kou (double-exponential jumps)

**(1) Core idea.** A jump-diffusion adds a compound Poisson process to a diffusion. At random times
(rate lambda per unit time) the log-price jumps by a random amount Y. In Merton (1976), Y is normal. In
Kou (2002), Y is asymmetric double-exponential. The double-exponential version has fatter tails and a
memoryless property that makes path-dependent quantities, such as barrier hitting, tractable.

**(2) Key equations.**

- Kou (2002), eq. (1): dS_t / S_{t-} = mu dt + sigma dW_t + d( sum_{i=1}^{N_t} (V_i - 1) ).
  - N_t is a Poisson process with rate lambda.
  - V_i are i.i.d. positive jump multipliers, and Y = log V.
  - W, N and the Y's are independent.
  - The Greek letters are lost in the PDF text extraction. I restored them from the paper's prose:
    "N t is a Poisson process with rate", "Y = logV has an asymmetric double exponential
    distribution".
- Density of Y (Kou, unnumbered display after eq. (1); eq. (2) is the mixture form): f_Y(y) = p eta1 e^{-eta1 y} 1{y >= 0} + q eta2 e^{eta2 y} 1{y < 0},
  with p, q >= 0, p + q = 1, eta1 > 1 and eta2 > 0. Upward jumps are exponential with mean 1/eta1 and
  occur with probability p. Downward jumps have mean 1/eta2 and probability q. The condition eta1 > 1
  keeps E[V] finite.
- Merton (1976): the same structure with Y ~ N(m, delta^2). Kou: "In Merton's paper Y s are normally
  distributed." The Merton 1976 PDF itself could not be fetched (section 13).
- Moments [derived]. For an exponential variable with rate eta, E = 1/eta and E[.^2] = 2/eta^2. So
  E[Y] = p/eta1 - q/eta2 and E[Y^2] = 2p/eta1^2 + 2q/eta2^2.
- Solution [Kou eq. (3); re-derived, by Ito's formula for jump processes, assuming constant mu and sigma]:
  S_t = S_0 exp((mu - sigma^2/2) t + sigma W_t) prod_{i=1}^{N_t} V_i.
- Quadratic variation of log S over [0,T] [derived]: sigma^2 T + sum_{i<=N_T} Y_i^2. Its expectation is
  (sigma^2 + lambda E[Y^2]) T, so the jump share of variance is lambda E[Y^2] / (sigma^2 + lambda E[Y^2]).

**(3) Data.** Fitting lambda, eta1, eta2 and p by maximum likelihood needs many jumps. Jumps are rare at
tick resolution (section 4: about 1% of quadratic variation in tick data). Four months of one contract
might hold tens of genuine jumps, mostly at scheduled releases. That is enough to count them, but not to
pin down a tail shape. The schema does not matter for counting, since trades or BBO suffice. The full
book matters only for studying what a jump does to the queues.

**(4) What it estimates.** It estimates the jump intensity and size distribution, and with them the jump
share of variance. For option pricing, its original use, it explains volatility smiles. For a 1-lot
passive order, it describes the left tail of markouts: the order rests at a price the market jumps
through.

**(5) Worked example (E7).** Take 2232 points^2 as the continuous (diffusive) variance; a jump share s of total QV then adds s/(1-s) x 2232.
Suppose jumps are 1% of quadratic variation, which is the tick-data figure. Then jump variance is 22.5 points^2/day. If that
comes from one jump per day (lambda = 1), the RMS jump is 4.75 points (19 ticks). If it comes from five
per day, the RMS jump is 2.12 points (8.5 ticks). At 20% share, typical of older 5-minute estimates, the
RMS jump is 23.6 points (94 ticks) at lambda = 1.

Why this matters for a 1-lot quoting strategy: one adverse 19-tick jump through a resting order costs
19 x $1.25 = $23.75. Section 7 shows the margin per round turn at zero adverse selection is $0.03. So a
single such event erases the margin of about 790 round turns.

A Kou parameter set for illustration: p = 0.4, mean up-jump 0.2%, mean down-jump 0.3%. Then E[Y] = -0.10%,
E[Y^2] = 1.4e-5, and the RMS jump is 0.37%, which is 18.7 points at 5000.

**(6) Pilot hypothesis.**
- H-SDE-NEWS (a rule). Pulling quotes in a fixed window around scheduled macro releases (for example
  [-1, +5] min around 08:30 ET) raises mean cost-inclusive markout per fill. Statistic: the difference in
  mean markout, flagged fills against unflagged, with a day-clustered t. Configurations: 1 (one window
  fixed in advance).
- Needs: a release calendar, which I have not checked the repo for (section 13). Sample: about 4
  releases a week gives roughly 70 windows in 4 months. Fills inside those windows will be few, so the
  test has low power, and I would keep it descriptive. The jump-diffusion likelihood itself proposes no
  trading rule.

**(7) Compute.** A maximum-likelihood fit of a 4- or 5-parameter mixture on about 2 million 1-s returns
takes seconds to minutes on the laptop.

**(8) Evidence.**
- Christensen, Oomen and Podolskij (JFE 2014; arXiv 2602.10925) used EBS FX and CME futures tick data.
  They find that "jumps account for about 1% of total price variability (i.e., quadratic variation)",
  where lower-frequency estimates are "an order of magnitude larger". They also find that traditional
  measures "spuriously assign a burst of volatility to the jump component". Their review table lists
  jump shares of 4.4% to 15% for S&P 500 futures at 5-minute sampling in earlier work.
- I found no evidence that fitting Merton or Kou helps a passive futures strategy. Their documented use
  is option pricing (Kou: [quote removed: 20 words]

---

##### 4. Jump tests: bipower variation (Barndorff-Nielsen and Shephard), Lee-Mykland, Ait-Sahalia-Jacod

**(1) Core idea.** These tests decide from data whether a price path, or a given return, contains a jump.
- Bipower variation sums products of adjacent absolute returns. A single jump inflates only one factor
  of each product, so bipower variation still estimates the continuous part of the variance, while
  realised variance includes the jumps. The gap between the two estimates the jump part.
- Lee-Mykland standardises each return by a local bipower volatility and flags returns too large to be
  diffusive.
- Ait-Sahalia-Jacod compare fourth-power variation at two sampling scales. The ratio goes to 1 if there
  are jumps and to 2 if there are not.

**(2) Key equations.**

- Bipower variation (BNS 2006, eq. (4)-(5)): {Y}^[1,1]_t = plim sum_j |y_{j-1}||y_j| = mu1^2 integral_0^t
  sigma_s^2 ds. Here mu1 = E|u| = sqrt(2)/sqrt(pi) ~ 0.79788 for u ~ N(0,1), and y_j are the returns on a
  grid of step delta. Then RV - mu1^{-2} BV estimates sum_j c_j^2, the squared jumps.
- Ratio test (BNS eq. (11)): H_hat = delta^{-1/2} ( mu1^{-2} {Y_delta}^[1,1] / [Y_delta] - 1 ) /
  sqrt( {Y_delta}^[1,1,1,1] / ({Y_delta}^[1,1])^2 ) -> N(0, vartheta).
  - Here vartheta = pi^2/4 + pi - 5 ~ 0.6090 (eq. (6)).
  - The quadpower variation is {Y_delta}^[1,1,1,1] = delta^{-1} sum |y_{j-3}||y_{j-2}||y_{j-1}||y_j|.
  - Reject continuity if the statistic is significantly negative. Without jumps, BV/RV -> mu1^2 ~ 0.6366.
  - The adjusted version J_hat puts max(t^{-1}, .) in the denominator.
- Lee-Mykland (2008, eq. (7)-(8)): L(i) = log(S(t_i)/S(t_{i-1})) / sigma_hat(t_i), with
  sigma_hat(t_i)^2 = (1/(K-2)) sum_{j=i-K+2}^{i-1} |log S(t_j)/S(t_{j-1})| |log S(t_{j-1})/S(t_{j-2})|.
  - The window K must satisfy K = O_p(dt^alpha), -1 < alpha < -0.5. The paper says: "We suggest the
    smallest integer K that satisfies the necessary condition", which is about sqrt(252 x n_obs per day).
  - Threshold (Lemma 1, eq. (12)-(13)): (max |L(i)| - C_n)/S_n -> xi, where P(xi <= x) = exp(-e^{-x}).
    Here C_n = (2 log n)^{1/2}/c - (log pi + log log n)/(2c (2 log n)^{1/2}), S_n = 1/(c (2 log n)^{1/2}),
    and c = sqrt(2/pi) ~ 0.7979. At 1%, beta* = -log(-log 0.99) = 4.6001.
- Ait-Sahalia-Jacod (Annals of Statistics 2009, eq. (12)-(13)): S_hat(p,k,Delta_n)_t =
  B_hat(p, k Delta_n)_t / B_hat(p, Delta_n)_t, where B_hat(p, Delta) = sum |Delta-increments|^p.
  - For p > 2 and k >= 2, it converges to 1 on paths with jumps and to k^{p/2-1} on continuous paths.
    With p = 4 and k = 2, that is 2.
  - Under i.i.d. additive noise the limit is 1/2 (their section 5.4 and empirical section).

**(3) Data.** Equally spaced returns of one price series: last trade, mid or microprice. Any schema
works. Practical problems at MES tick scale:
- (a) Microstructure noise. Lee-Mykland used 15-minute data in their application so that "results are
  not greatly affected by the presence of market microstructure noise".
- (b) Zero returns [derived, my analysis]. On a 0.25 grid, many 1-s mid returns are exactly zero. In the
  synthetic rounded-price example (E5), 16% of 1-s returns were zero, and real data will likely have more
  because the mid does not change every second. A zero in either factor zeroes the bipower product. That
  biases BV down, and with it sigma_hat, which inflates L(i) and produces false jump flags.
- Noise-robust variants exist. The comparison study recommends them at 5 s when noise is the issue:
  "LM12 and ASJL - based on very high-frequency (five second) data, are the best choice". This is
  Lee-Mykland 2012 with pre-averaging, which I did not fetch.

**(4) What it decides.** Which days, or which individual returns, contain jumps. This gives the jump
share of variance and jump times and sizes for event studies.

**(5) Worked example (E6).**
- For 1-s data over one 23,400-second session: n = 23,400, C_n = 5.139, S_n = 0.2794. The 1% critical
  value is |L| > 5.139 + 4.6001 x 0.2794 = 6.42.
- For one-minute data (n = 390), the critical value is |L| > 5.47.
- For 80 sessions pooled at 1 s (n = 1.872 million), it is 7.36.
- The window K for 23,400 observations a day is about sqrt(252 x 23400) = 2428 seconds (40 minutes).
- Multiple testing: a naive 5% test applied to each of 23,400 returns would flag about 1,170 returns a
  day with no jumps at all. The Gumbel threshold exists to prevent this.
- Ait-Sahalia-Jacod with p = 4, k = 2: a value near 2 points to no jumps, near 1 to jumps, and near 1/2
  to noise.

**(6) Pilot hypothesis.**
- H-SDE-JUMPFILTER (a rule). Cancel resting quotes for X seconds after a Lee-Mykland flag (1% Gumbel
  threshold, or the Bajgrowicz-Scaillet-Treccani threshold). The claim is that mean markout of the
  remaining fills improves. Statistic: the difference in mean cost-inclusive markout, day-clustered.
  Configurations: 1 (threshold and X fixed in advance). Each extra threshold or cooldown adds 1.
- Caveat [derived]. L(i) uses the return ending at t_i, so it flags a jump only after the jump has
  traded through the book. It cannot protect the order that was hit. It helps only if jumps cluster, and
  Bajgrowicz et al. find that for their stocks jumps "do not cluster in time". I expect a null. The test
  is cheap, but the expected gain is small.
- H-SDE-JUMPSHARE (descriptive, 0 configurations proposed): the share of the pilot's adverse markout
  mass that falls within flagged windows.

**(7) Compute.** O(n) per day, which takes seconds on the laptop.

**(8) Evidence.**
- Bajgrowicz, Scaillet and Treccani (Management Science 2016) show the danger. Testing at 5% over 252
  days with no jump still flags "more than 12 days" on average. In Dow Jones stocks 2006-2008, "spurious
  detections can represent up to 90% of the jumps detected initially". Bursts of volatility are "often
  incorrectly identified as jumps when the sampling is too sparse".
- Christensen et al. reach the same conclusion from tick data (section 3).
- Ait-Sahalia and Jacod's own DJIA 2005 application found most statistics near 1, which suggests jumps,
  with "evidence of market microstructure noise in the form of density mass below 1".
- The simulation comparison by Maneesoonthorn, Martin and Forbes ranks the Ait-Sahalia-Jacod test
  "the least powerful test overall".
- Net: jump tests are good at descriptive accounting, but their detections are fragile, and none of
  these papers reports a trading gain.

---

##### 5. The Ornstein-Uhlenbeck process and its estimation

**(1) Core idea.** An Ornstein-Uhlenbeck (OU) process is pulled back toward a mean mu at speed kappa,
with Gaussian shocks. Sampled at a fixed step h, it is exactly an AR(1). So estimating it means one
OLS regression and one transform. The catch is that the regression's slope is biased toward faster
mean reversion in finite samples. The bias is set by the time span of the data, not by how finely it is
sampled. A short window can make a random walk look mean-reverting.

**(2) Key equations** (Bao, Ullah and Wang 2014, eq. (2.1)-(2.5)).
- SDE (2.1): dx(t) = kappa (mu - x(t)) dt + sigma dB(t).
- Solution (2.2): x(t) = mu + (x(0) - mu) e^{-kappa t} + sigma integral_0^t e^{kappa (s-t)} dB(s).
  Derivation summary [derived]: apply Ito's lemma to e^{kappa t} x(t). The cross terms cancel, giving
  d(e^{kappa t} x) = kappa mu e^{kappa t} dt + sigma e^{kappa t} dB. Integrate from 0 to t.
- Exact discretisation (2.4): x_{ih} = alpha + phi x_{(i-1)h} + eps_{ih}, with
  - phi = exp(-kappa h)
  - alpha = mu (1 - exp(-kappa h))
  - eps i.i.d. N(0, sigma_eps^2), sigma_eps^2 = sigma^2 (1 - exp(-2 kappa h)) / (2 kappa).
  This is exact, not an Euler approximation, because the stochastic integral in (2.2) over one step is
  Gaussian with that variance.
- Estimator (2.5): kappa_hat = -ln(phi_hat)/h, where phi_hat is the OLS slope, with the sample means
  removed when mu is unknown. Gaussian errors make OLS conditional on x_0 the conditional MLE. Then
  mu_hat = alpha_hat/(1 - phi_hat) and sigma_hat^2 = sigma_eps_hat^2 x 2 kappa_hat / (1 - phi_hat^2).
  Avellaneda and Lee (2010, eq. (21)) use the same mapping on daily data: "kappa = -log(b) * 252",
  m = a/(1-b), and an equilibrium s.d. sigma_eq = sqrt(Var(zeta)/(1 - b^2)).
- Half-life [derived]: the expected deviation decays as e^{-kappa t}, so the half-life is ln 2 / kappa.
- Stationary s.d.: sigma/sqrt(2 kappa). Avellaneda and Lee's "s-score" is s = (X(t) - m)/sigma_eq, a
  deviation measured in stationary s.d.'s (their eq. (15)).
- Finite-sample bias.
  - The Kendall (1954) / Marriott-Pope (1954) approximation for an AR(1) with unknown mean is
    E[phi_hat - phi] ~ -(1 + 3 phi)/n. [unverified: I could not fetch Yu (2012) or Tang and Chen (2009)
    in full. The formula is from my training memory. Yu's abstract, seen only in a search summary, says
    his first approximation "follows the bias formula of Marriott and Pope (1954)" and "performs poorly
    when mean reversion is slow". My Monte Carlo below checks the formula numerically.]
  - Verified from fetched text: Bao et al. write "[quote removed: 26 words]". They report that Tang and Chen (2009) showed "the bias of kappa_hat is up to
    O(T^-1) ... where T is the time span", and that Phillips and Yu (2005) found substantial MLE bias
    "regardless of data frequency".
  - Bias in kappa [derived from the AR(1) formula]: Delta kappa ~ (1 + 3 phi)/(n h phi), which is about
    4/T when phi ~ 1, with T = n h. The relative bias is therefore about 4/(kappa T) = 5.8 x
    (half-life / T). Keeping the bias in kappa under 10% needs a span of about 58 half-lives.

**(3) Data.** Any equally spaced series of the variable modelled. On the pilot, the natural candidates
for x(t) are:
- (a) the mid or microprice minus a slow reference: price mean reversion
- (b) top-of-book imbalance I = (q_bid - q_ask)/(q_bid + q_ask): order-flow persistence. Measuring it
  continuously needs the BBO sizes all the time, which means mbp-1 or mbp-10. tbbo records the BBO only
  at trades.
- (c) the spread in ticks
- (d) the microprice minus the mid.

Four months at 1 s is about 85 sessions x 23,400 = 2.0 million observations. Precision is not the
constraint, as the next sentence shows: the asymptotic s.d. of kappa_hat is about sqrt(2 kappa / T)
[unverified: a standard expanding-domain result, not checked against a fetched source]. For
kappa = 0.05/s and T = 2.0 million s, that is 0.00022/s. The constraint is non-stationarity: the mean
and the speed change across the session and across days.

**(4) What it estimates.** The mean-reversion speed and half-life, the long-run mean and the stationary
s.d. For a quoting strategy, the half-life of a signal such as imbalance is the shelf life of an edge.
It can be compared with order latency (tens of ms) and queue times.

**(5) Worked example (E4: exact formulas, then a Monte Carlo of 4,000 replications with the mean
estimated).**
- phi = 0.95 at h = 1 s: kappa = -ln 0.95 = 0.0513/s, half-life 13.5 s.
  - With a 10-minute window (n = 600), the approximate bias is -(1 + 2.85)/600 = -0.0064.
  - So E[phi_hat] ~ 0.9436, giving kappa ~ 0.0581/s (13% too fast) and a half-life of about 11.9 s.
  - Monte Carlo: mean phi_hat = 0.94381 (bias -0.00619, against the formula's -0.00642). The median
    kappa_hat is 0.0562.
- phi = 0.999 (true half-life 693 s, about 11.5 min) with the same 10-minute window:
  - The formula gives E[phi_hat] ~ 0.99234, so kappa_hat ~ 0.0077/s, 7.7 times the true value. The
    apparent half-life is 90 s.
  - Monte Carlo: bias -0.00875, larger than the formula's -0.00666, as Yu reports for slow mean reversion.
    The median kappa_hat is 0.0081, 8.1 times the true value.
  - With a full session (n = 23,400) the bias in kappa falls to 17%.
- The lesson for the pilot: an OU fit on short windows turns a slowly drifting mid into a "13-second
  mean reverter". Any OU-based signal must have its span declared in advance with T >= about 60
  half-lives. It should also be checked against a random-walk null simulated with the same n.

**(6) Pilot hypotheses.**
- H-SDE-OU-IMB (descriptive, 0 configurations proposed). The OU half-life of 1-s top-of-book imbalance
  on the pilot contract exceeds 10 times the measured order round-trip latency. Statistic: kappa_hat
  from the exact AR(1), with a day-block bootstrap confidence interval and the bias check above. It
  decides whether any imbalance signal can be acted on at retail latency. The trading rule that would
  use it belongs to C2_LOB and C2_DeepLOB, and counts there.
- H-SDE-MART (descriptive). The 1-s mid-price return is a martingale difference: the variance ratio
  VR(q) = Var(r_q)/(q Var(r_1)) = 1 for q in {10, 60}. Statistic: the variance-ratio z with a
  heteroskedasticity-robust s.e. [unverified: Lo-MacKinlay (1988) was not fetched]. 0 configurations
  as a description. If a rule fades mid moves on the basis of VR < 1, it is 1 configuration per
  horizon tested.
- If the lead registers any OU-based quoting rule, every (variable, window, entry band) triple is one
  configuration. Example: Avellaneda-Lee-style s-score bands of 1.25/0.5 on imbalance with a 30-minute
  window would be 1 configuration. A grid of 3 windows x 3 bands is 9.

**(7) Compute.** One OLS per window, trivial on the laptop. The Monte Carlo bias checks (4,000 paths x
600 steps) take seconds.

**(8) Evidence.**
- Avellaneda and Lee (2010), OU s-score statistical arbitrage on US equities residuals at daily
  horizon, with 10 bp round-trip [quote removed: 29 words]". ETF-based signals showed "a similar degradation after 2002". This is post-publication-era
  decay, and the setting is a different market and horizon from ours.
- At the MES tick scale, the only direct evidence I found is Safari and Schmidhuber's negative verdict
  on the tick oscillation (section 2).
- I found no out-of-sample, cost-inclusive result for OU-based quoting on a single futures contract at
  retail latency.

---

##### 6. Realised variance under microstructure noise: TSRV and related estimators

**(1) Core idea.** Summing squared high-frequency returns (realised variance, RV) estimates the
integrated variance integral sigma^2 dt only if prices are observed without error. With additive
noise, each return carries two noise terms. Their squares do not average out: they add up, so RV grows
with the number of observations. Two-scales realised variance (TSRV) does three things:
- it averages RV over K sparse subgrids, which keeps all the data but cuts the noise bias by a factor
  of about K
- it estimates the remaining bias from the full-grid RV, which is mostly noise
- it subtracts that bias.

**(2) Key equations** (Zhang, Mykland and Ait-Sahalia 2005; equation numbers from the NBER WP 10111
version I fetched).
- Observation model (4): Y_{t_i} = X_{t_i} + eps_{t_i}. X is the efficient Ito process. eps is noise,
  i.i.d., mean 0, independent of X.
- Bias of full-grid RV (10): E([Y,Y]_T | X) = [X,X]_T + 2n E(eps^2). Variance (11): 4n E(eps^4) + O_p(1).
  The paper: "[Y;Y]_T has a positive bias whose magnitude increases linearly with the sample size n".
- Noise variance estimator (12): E(eps^2)_hat = [Y,Y]^(all)_T / (2n).
- Subsample average (13): [Y,Y]^(avg)_T = (1/K) sum_{k=1}^K [Y,Y]^(k)_T, where grid k uses every K-th
  observation starting at offset k. Average subsample size (15): n_bar = (n - K + 1)/K.
- TSRV (32)-(33): <X,X>_hat_T = [Y,Y]^(avg)_T - 2 n_bar E(eps^2)_hat = [Y,Y]^(avg)_T -
  (n_bar/n) [Y,Y]^(all)_T.
- Rate (35)-(36): the error is O_p(n_bar^{1/2}/K^{1/2}) + O_p(n_bar^{-1/2}). The bars over n are lost in
  the text extraction, and I read them from the structure. With n_bar ~ n/K the two terms are n^{1/2}/K,
  from noise, and (K/n)^{1/2}, from discretisation. The paper: "The error is minimized by equating the
  two terms", which gives K = O(n^{2/3}) and an O_p(n^{-1/6}) error. In practice K = c n^{2/3} (36).
- Small-sample adjustment (41)-(42): multiply by (1 - n_bar/n)^{-1}. The paper: "one should take
  a(1 - n_bar/n) = 1".
- Related estimators.
  - Uncertainty-zones RV for large-tick assets (section 2, Dayri-Rosenbaum eq. (3)).
  - Realised kernels (Barndorff-Nielsen, Hansen, Lunde and Shephard 2008) [unverified: not fetched].
  - Pre-averaging (Jacod, Li, Mykland, Podolskij and Vetter 2009) [unverified: not fetched].
  - Christensen et al. use pre-averaging on tick data: their keywords include "pre-averaging".

**(3) Data.** The sequence of one price series. At a 1-s grid, any schema works. The noise term that
matters is the one in the observed price. For trade prices it is the bid-ask bounce. For the mid on a
1-tick book it is mainly rounding to the 0.125-point grid. Hansen and Lunde warn that the i.i.d.
assumption fails: "market microstructure noise is time-dependent and correlated with increments in the
efficient price" (DJIA, 2000-2002; September 2004 version). Four months of one contract is plenty for daily or 5-minute estimates.

**(4) What it estimates.** It estimates integrated variance over a window (a day, or a trailing 5 to
30 minutes), and the variance of the noise. For the pilot, it supplies:
- the volatility state variable for conditioning fill rates and markouts
- the sigma for the touch-probability model (section 7)
- the sigma input to Avellaneda-Stoikov-type quoting (C2_Control).

**(5) Worked example.** E5b: 200 synthetic sessions on a 1-s grid. The efficient price is an ABM with
the illustrative 47.25-point daily s.d., so the true IV is 2232 points^2. Each estimator is shown as
its ratio to the true IV, as mean (s.d.).

| observed price | RV 1 s | RV 60 s | RV 300 s | TSRV K=60 | TSRV K=300 | TSRV K=818 (=n^{2/3}) |
|---|---|---|---|---|---|---|
| X + i.i.d. N(0, 0.10^2) noise | 1.210 (0.011) | 0.993 (0.071) | 0.993 (0.148) | 0.978 (0.055) | 0.982 (0.126) | 0.964 (0.220) |
| X rounded to the 0.125 grid | 1.027 (0.009) | 0.990 (0.071) | 0.993 (0.149) | 0.978 (0.055) | 0.982 (0.126) | 0.964 (0.220) |

Checks and readings:
- The RV 1 s bias under i.i.d. noise matches eq. (10): 2n E(eps^2) = 2 x 23400 x 0.01 = 468, which is
  21% of 2232.
- With (41) applied, TSRV at K = 60 becomes about 0.978/(1 - 1/60) = 0.995.
- The remaining shortfall is an edge effect: each of the K subgrids misses, on average, (K-1)/n of the
  session, so E[TSRV]/IV is about 1 - (K-1)/n - n_bar/n: 0.981, 0.984 and 0.964 for K = 60, 300, 818,
  which the table reproduces. Neither (41) nor more data at the same K removes it; in the pilot, scale
  by n/(n-K+1) or anchor every subgrid to both ends of the session.
- The textbook K = n^{2/3} is far too large at n = 23,400 with this little noise. The constant c must
  be tuned, and it is a choice that should be declared in advance.
- At 1 s on MES-like volatility (1.24 ticks per second), rounding noise biases RV by only 2.7%. The
  noise problem grows when sampling in tick time, where n per session is much larger. That count is
  unknown until the pilot.
- The noise estimator (12) needs n large relative to IV/(2 E eps^2). At 1 s it overstates the noise:
  0.058 points^2 estimated against 0.010 true in the one-day E5 run.

**(6) Pilot hypothesis.**
- H-SDE-VOL (a rule or a conditioning test). Passive fills in the top tercile of the trailing 5-minute
  TSRV have worse mean cost-inclusive markout than fills in the bottom tercile. Statistic: the
  difference in means, with day-clustered s.e. and a one-sided test.
  - Configurations: 1 if the window, the split and K are fixed in advance.
  - Used as a filter ("quote only outside the top tercile"), it is the same single configuration. Each
    extra window or split adds 1.
  - Sample: needs a few thousand fills (section 7, E3).
- Volatility measurement itself is descriptive: 0 configurations proposed.

**(7) Compute.** O(n K) per window if done naively, and O(n) with cumulative sums. A session of 1-s data
takes milliseconds. Tick-time data at about 10^6 updates per session is still seconds. This is a guess
at the count. The laptop handles it.

**(8) Evidence.** As statistics these estimators are sound, with consistency and rates proven by ZMA.
- Hansen and Lunde's bias correction "can greatly reduce the mean squared error". But they reject i.i.d.
  noise in both trade and quote data.
- As trading inputs: I found no cost-inclusive evidence that a TSRV-conditioned quoting rule beats an
  unconditioned one for a slow participant. Its value for this program is as a measurement tool.

---

##### 7. What these models say about a 1-lot passive strategy on a tick-sized futures book

This section puts sections 1 to 6 together for the pilot's object: one resting 1-lot limit order at the
touch on one large-tick contract, with tens of milliseconds of latency.

**7.1 The martingale markout budget (E3).**
- Suppose the mid is a martingale and fills carry no information about future mid moves. A passive
  buy at the bid on a 1-tick book then has expected markout (mid minus fill price) of +0.5 tick at
  every horizon. A round turn of two passive fills earns 1 tick, $1.25.
- The MES round-turn commission is $1.22, or 0.488 tick per fill. The margin before any adverse
  selection is $0.03 per round turn: 0.012 tick per fill.
- Adverse selection of 0.05 tick per fill turns the round turn to -$0.095. At 0.10 tick it is -$0.22,
  and at 0.25 tick it is -$0.595.
- So the cost structure leaves almost nothing. Even a perfectly uninformed counterparty flow gives a
  margin that a 0.012-tick adverse move erases.
- The program's earlier finding fits this: E.25 found that limit orders rescue no earlier rule (as
  summarised in READER_RULES; the C3 section cites the return itself).

**7.2 What a diffusion says about a resting order [derived].**
- In a continuous martingale price model, a limit buy at level a below the price fills when the price
  first hits a, at the stopping time tau_a. By the strong Markov property (MIT L17, used in the
  reflection-principle proof), the price after tau_a is again a martingale started at a. So
  E[S_{tau_a + h} - a | filled] = 0.
- A resting order in a diffusion earns nothing against its own fill price. All of its gross edge comes
  from the discreteness of the quote grid: the half-spread between the efficient price and the bid.
- Any edge therefore has to come from one of four places:
  - (i) the tick being large relative to the efficient-price uncertainty (eta < 1/2, section 2)
  - (ii) queue position, since fills at the front of the queue are less adversely selected than fills
    at the back. That is queue mathematics, covered by C2_LOB.
  - (iii) conditioning on state: volatility (section 6), imbalance (section 5), or news and jumps
    (sections 3 and 4)
  - (iv) fee rebates, which a retail prop account does not get.

**7.3 Touch probability is not fill probability (E2).**
- By the reflection principle (MIT 18.S096 L17, Proposition 2.3), P(max_{s<=t} B(s) >= a) =
  2 - 2 Phi(a/sqrt(t)). For a price with s.d. sigma per sqrt-second, the argument is a/(sigma sqrt(t)).
  With sigma = 1.24 ticks/sqrt(s), the probability that the price touches a level within t is:

| level away | t = 1 s | t = 10 s | t = 60 s |
|---|---|---|---|
| 1 tick | 0.418 | 0.798 | 0.917 |
| 2 ticks | 0.105 | 0.609 | 0.834 |
| 4 ticks | 0.001 | 0.306 | 0.676 |

- On a real book, a touch fills an order only after the whole queue ahead of it trades. An order joining
  at the touch has touch probability 1, but its fill probability depends on queue depletion.
- The pilot can measure the gap between the diffusion touch rate (from the TSRV sigma) and the observed
  fill rate. That gap is a direct, model-light measure of how much the queue matters.
- Cont and de Larrard (2013) make the dependence of price moves on queues explicit. In their Markov
  queue model, the probability that the next price move is up, given n orders on the bid and p on the
  ask, is phi(n,p) (eq. (7)), a closed-form integral. In the balanced case (limit-order rate lambda =
  market-order rate mu + cancellation rate theta), the rescaled price s_{n log(n) t}/sqrt(n) converges to "delta sqrt(pi lambda / D(f))
  W_t" (Theorem 1; the per-unit-time sigma is their eq. (13)). Here delta is the tick, and D(f) = sum_ij i j f(i,j) (eq. (9)) is a depth measure of
  the queue sizes after a price change.
- So the diffusion's sigma is not a primitive at this scale. It is set by the tick size, order arrival
  rates and depth. Diffusion-level models are good for estimating sigma, and queue-level models (C2_LOB,
  C2_Hawkes) are needed for fills.

**7.4 Latency.**
- Baron, Brogaard, Hagstromer and Kirilenko (JFQA 2019; the WP version was fetched): "differences in
  relative latency account for large differences in HFTs' trading performance". Speed works "through
  both the short-lived information channel and the risk management channel", and it helps "market
  making".
- A retail order with tens of ms of latency is at the bottom of that ranking. Given the 0.012-tick
  margin in 7.1, an order that cannot be cancelled before faster traders act on new information is the
  textbook adversely selected order.
- Cartea, Jaimungal and Sanchez-Betancourt (2019) model latency for liquidity takers ("there is no
  guarantee that MLOs are filled"). That is a different problem, and it does not change this point.

**7.5 Sample size (E3).** Assume independent fills, which is optimistic because fills cluster. The
fills needed to detect a per-fill edge delta over cost, one-sided at 5% with 80% power, using per-fill
markout s.d. sigma sqrt(h):

| horizon | markout s.d. (ticks) | delta = 0.05 tick | delta = 0.10 tick | delta = 0.25 tick |
|---|---|---|---|---|
| 1 s | 1.24 | 3,774 | 944 | 151 |
| 10 s | 3.91 | 37,745 | 9,436 | 1,510 |
| 60 s | 9.57 | 226,467 | 56,617 | 9,059 |

- A 1-lot pilot on one contract might see something like 50 to 200 fills a session. This is a guess:
  the pilot will measure it. That is about 4,000 to 17,000 fills in 85 sessions.
- That supports a 60-s test only for edges of about 0.25 tick, which is 20 times the cost margin. The
  1-s horizon is well powered but shows mostly the half-spread before adverse selection has played out.
- Recommendation for the lead: declare one primary horizon and one effect size in advance, and report
  the others as descriptive.

**7.6 What the textbook says the strategy problem is.** Cartea, Jaimungal and Penalva (2015) treat this
problem in chapter 10, "Market Making", with sections "10.2.2 Market Making At-The-Touch", "10.4 Market
Making with Adverse Selection" and "10.4.2 Short-Term-Alpha and Adverse Selection" (front matter fetched).
Chapter 11 covers "Pairs Trading and Statistical Arbitrage Strategies" with "Co-integrated Log Prices
with Short-Term-Alpha", the OU tools of section 5. Their stochastic-calculus appendix A covers diffusion
processes, jump processes, doubly stochastic Poisson processes and Feynman-Kac. I could not fetch the
chapters themselves, so their content beyond the table of contents is [unverified]. The control
problems are C2_Control's.

---

##### 8. Compute needs (all methods in this section)

- Every method here is closed-form, an OLS, or a small likelihood. None needs a GPU.
- The binding cost is reading the raw data:
  - The Databento MBP-10 record (fields listed in the fetched docs) is ts_recv 8 + ts_event 8 + rtype 1
    + publisher_id 2 + instrument_id 4 + action 1 + side 1 + depth 1 + price 8 + size 4 + flags 1 +
    ts_in_delta 4 + sequence 4 = 47 bytes, plus 10 levels x (bid_px 8 + ask_px 8 + bid_sz 4 + ask_sz 4 +
    bid_ct 4 + ask_ct 4 = 32) = 320 bytes. That is 367 bytes of fields, about 368 bytes per record, the
    extra byte being the DBN record header's length field [unverified; the rest derived from the docs' field types].
  - At an assumed 2 to 10 million records per session (a guess; the pilot will measure it), one session
    is 0.7 to 3.7 GB raw.
  - Processed day by day, keeping only BBO, trades and derived 1-s series, the peak memory is well under
    the laptop's limits (CLAUDE.md: half of available memory per job, chunked).
  - Four months fit on disk at 60 to 300 GB raw (a guess). Store only the reduced series.
- Laptop (20 threads, 14 GB, RTX 3050 4 GB): sufficient for every method in this section, including the
  Monte Carlo bias checks.
- Bigger machine, if day-by-day streaming proves slow. A Lambda on-demand "NVIDIA A10 24 GB" instance
  with "30" vCPUs and "226 GiB" RAM is "$1.29" per GPU-hour, and a "Quadro RTX 6000" (14 vCPU, 46 GiB) is
  "$0.69" (lambda.ai/pricing, fetched 2026-10-21). Ten hours on the A10 box costs $12.90, plus tax.
  Hetzner's dedicated-vCPU "General Purpose" cloud starts at "EUR 43.49 per month, excl. VAT"
  (hetzner.com/cloud, fetched). Neither is needed for this section's methods.

---

##### 9. Verdicts (use / maybe / skip for this program)

| method | verdict | reason |
|---|---|---|
| Ito processes and Ito's lemma | use (as language) | Needed to read every other model and the C2_Control HJB work. No testable claim of its own. |
| ABM vs GBM at tick scale | use ABM, skip GBM distinctions | At 1 to 60 s the two differ by about 0.002 tick in mean (E1). ABM in ticks is the simpler working model. Neither describes the 0.25 grid. |
| Roll bounce / uncertainty zones (eta, implicit spread, efficient-price recovery) | use (descriptive) | Cheap. Directly measures tick-scale mean reversion and how large the tick is on the pilot contract. A bounce-capture rule built on it is "maybe" at best: Safari-Schmidhuber's direct E-mini verdict is negative. |
| Merton / Kou jump-diffusion fits | skip (as models); maybe (as risk accounting) | Built for option pricing, and nothing here suggests a quoting gain. The useful part is the arithmetic of the jump tail against a $0.03 round-turn margin (section 3), which needs no fitted model. |
| Jump tests (BV, Lee-Mykland, ASJ) | maybe (descriptive, data cleaning) | Useful for labelling events and splitting markouts. Fragile: spurious detections are up to 90%, and they are an ex-post flag. As a real-time quote filter I expect a null. Use the noise-robust variants at 5 s if used. |
| OU process, exact AR(1) estimation, half-life, bias checks | use (as an estimation tool) | Gives the shelf life of signals such as imbalance against latency. The bias analysis is a guard against spurious "fast mean reversion" from short windows. Skip OU price mean reversion as a stand-alone strategy: no cost-inclusive evidence at this scale, and Avellaneda-Lee decayed post-2002. |
| RV / TSRV / uncertainty-zones RV | use (as a measurement tool) | Cheap and well founded. Gives the volatility state for conditioning fills and markouts and for touch-rate baselines. Not a strategy. Declare K, or c, and the windows in advance. |
| Diffusion touch probability vs measured fills | use (pilot diagnostic) | The gap between Brownian touch rates and observed fill rates measures the queue effect directly, with no model fitting. |

##### 10. Pre-registerable hypotheses from this section, with proposed trial counts

These are proposals. The lead decides selection rules and counts. "Descriptive" means the item selects
no rule and reports an estimate. I propose that such items add 0 to N, but that is the lead's call.

| id | type | statistic | sample | proposed configurations |
|---|---|---|---|---|
| H-SDE-ETA | descriptive | daily eta_hat = N^(c)/(2 N^(a)), with day-block bootstrap CI; H0 eta = 1/2 | all pilot sessions | 0 |
| H-SDE-BOUNCE | rule | mean cost-inclusive markout per fill at one pre-declared horizon; one-sided, day-clustered t | as many fills as the pilot gives; see 7.5 for power | 1 (or 3 if all horizons are tested) |
| H-SDE-NEWS | rule | difference in mean markout, fills inside vs outside a fixed window around scheduled releases | about 70 release windows in 4 months; low power | 1 |
| H-SDE-JUMPFILTER | rule | difference in mean markout with vs without a post-flag cooldown (LM 1% Gumbel threshold, fixed cooldown X) | all fills; few flags | 1 per (threshold, cooldown) pair |
| H-SDE-JUMPSHARE | descriptive | share of adverse markout mass within flagged windows | all fills | 0 |
| H-SDE-OU-IMB | descriptive | exact-AR(1) kappa_hat of 1-s imbalance, half-life against measured latency, with bias check and random-walk null | all sessions | 0 |
| H-SDE-MART | descriptive (or rule) | variance ratio VR(q), q in {10, 60}, of 1-s mid returns | all sessions | 0 descriptive; 1 per horizon if used as a rule |
| H-SDE-VOL | rule (conditioning/filter) | difference in mean markout, top vs bottom tercile of trailing 5-min TSRV (K fixed) | a few thousand fills | 1 |
| touch vs fill gap | descriptive | observed fill rate minus Brownian touch probability at the same sigma and distance | all resting orders | 0 |

If every rule above were registered with a single configuration, the section would add 4 to N:
BOUNCE, NEWS, JUMPFILTER and VOL. With all three horizons for BOUNCE and both VR horizons used as
rules, it would add 8. All of these need the pilot's fills, so they cannot be tested on the
public-research side alone.

##### 11. References

Fetched in full (file under pages/C2_SDE/):
- Ait-Sahalia, Y. and Jacod, J. (2009). Testing for jumps in a discretely observed process. Annals of
  Statistics 37(1), 184-222. arXiv:0903.0226. [aitsahalia_jacod_2009_jumps.pdf]
- Avellaneda, M. and Lee, J.-H. (2010). Statistical arbitrage in the US equities market. Quantitative
  Finance 10(7). Author copy dated 2009-06-16. [avellaneda_lee_2010_statarb.pdf]
- Bajgrowicz, P., Scaillet, O. and Treccani, A. (2016). Jumps in high-frequency data: spurious
  detections, dynamics, and news. Management Science 62(8), 2198-2217. UNIGE submitted version.
  [bajgrowicz_scaillet_treccani.pdf]
- Bao, Y., Ullah, A. and Wang, Y. (2014). Exact distribution of the mean reversion estimator in the
  Ornstein-Uhlenbeck process. UCR working paper 201413. [bao_ullah_wang_2014_ou_estimator.pdf]
- [quote removed: 24 words] Nuffield WP version.
  [bns_2006_bipower_jumps.pdf]
- Baron, M., Brogaard, J., Hagstromer, B. and Kirilenko, A. (2019). Risk and return in high-frequency
  trading. JFQA 54(3), 993-1024. CityU GRU WP 2017-018 version. [baron_etal_hft_risk_return_wp.pdf]
- Cartea, A., Jaimungal, S. and Sanchez-Betancourt, L. (2019). Latency and liquidity risk.
  arXiv:1908.03281. [cartea_jaimungal_sb_latency.pdf]
- Christensen, K., Oomen, R. C. A. and Podolskij, M. (2014). Fact or friction: jumps at ultra high
  frequency. Journal of Financial Economics 114(3). arXiv:2602.10925 (2014 manuscript).
  [christensen_oomen_podolskij_fact_friction.pdf]
- [quote removed: 21 words] arXiv:1104.4596. [cont_delarrard_2013_markov_lob.pdf]
- [quote removed: 19 words] 1(1). arXiv:1207.6325. [dayri_rosenbaum_large_tick.pdf]
- Hansen, P. R. and Lunde, A. (2006). Realized variance and market microstructure noise. JBES 24(2).
  September 2004 version. [hansen_lunde_2006.pdf]
- Kou, S. G. (2002). A jump-diffusion model for option pricing. Management Science 48(8), 1086-1101.
  [kou_2002.pdf]
- [quote removed: 25 words] [lee_mykland_2008.pdf]
- Maneesoonthorn, W., Martin, G. M. and Forbes, C. S. (2020). High-frequency jump tests: which test
  should we use? Journal of Econometrics. arXiv:1708.09520v3. [maneesoonthorn_jump_tests_which.pdf]
- MIT OpenCourseWare 18.S096 (Fall 2013), Topics in Mathematics with Applications in Finance, lecture
  notes 5, 17 and 18 (C. Lee). CC BY-NC-SA. [mit_18s096_lec5.pdf, mit_18s096_lec17.pdf,
  mit_18s096_lec18_ito.pdf]
- Safari, S. A. [quote removed: 17 words] arXiv:2501.16772v2. [safari_schmidhuber_2025_trends_reversion.pdf]
- Zhang, L., Mykland, P. A. and Ait-Sahalia, Y. (2005). A tale of two time scales: determining
  integrated volatility with noisy high-frequency data. JASA 100, 1394-1411. NBER WP 10111 (2003)
  version. [zma_2005_tsrv_nber.pdf]

Fetched, publisher or reference pages only:
- Ait-Sahalia, Y. and Jacod, J. (2014). High-Frequency Financial Econometrics. Princeton University
  Press. Book description via Wayback. [asj_2014_princeton_wayback.html]
- Cartea, A., Jaimungal, S. and Penalva, J. (2015). Algorithmic and High-Frequency Trading. Cambridge
  University Press, ISBN 978-1-107-09114-6. Front matter and table of contents.
  [cjp_2015_frontmatter.pdf]
- Databento docs, MBP-10 schema. [databento_mbp10_docs.html]
- Lambda GPU cloud pricing [lambda_pricing.html]. Hetzner cloud pricing [hetzner_cloud.html].

Cited but not fetched [unverified beyond the stated use]:
- Shreve, S. E. (2004). Stochastic Calculus for Finance II: Continuous-Time Models. Springer. The brief's
  core text. Not fetched: the Springer page served a bot challenge and the Wayback capture was an empty
  shell. Its standard results (Ito's lemma, the reflection principle, OU) are cited here from the MIT
  notes instead.
- Merton, R. C. (1976). Option pricing when underlying stock returns are discontinuous. JFE 3, 125-144.
  Described via Kou (2002).
- [quote removed: 21 words] JFEc 9(2), 344-366. Used via Dayri-Rosenbaum. HAL served a bot check.
- [quote removed: 16 words] J.
  Econometrics 169, 114-122. Abstract seen only in a search summary.
- Tang, C. Y. and Chen, S. X. (2009). Parameter estimation and bias correction for diffusion processes.
  J. Econometrics 149, 65-81. Cited via Bao et al.
- Phillips, P. C. B. and Yu, J. (2005). Cited via Bao et al.
- Kendall, M. G. (1954) and Marriott, F. H. C. and Pope, J. A. (1954): the AR(1) bias formula, from
  memory.
- Roll, R. (1984). A simple implicit measure of the effective bid-ask spread. Journal of Finance 39.
  Derivation given in full.
- Lo, A. W. and MacKinlay, A. C. (1988). Variance-ratio test.
- Barndorff-Nielsen, O. E., Hansen, P. R., Lunde, A. and Shephard, N. (2008). Realised kernels,
  Econometrica 76.
- Jacod, J., Li, Y., Mykland, P. A., Podolskij, M. and Vetter, M. (2009). Pre-averaging, Stochastic
  Processes and their Applications 119.
- Lee, S. S. and Mykland, P. A. (2012). Jumps in equilibrium prices and market microstructure noise
  (LM12). Named in Maneesoonthorn et al.

Repo source: rules/products.py (MES tick 0.25, tick value 1.25, round-turn commission 122 cents).

Note on bibliographic details: titles, authors and years match the fetched files. Journal volume,
issue and page numbers are from memory unless the fetched file prints them (Ait-Sahalia-Jacod 2009,
Kou 2002, the Lee-Mykland page 2535, and ZMA via the search record) [unverified otherwise]. The
journal of Maneesoonthorn et al. is not printed in the arXiv copy.

##### 12. Evidence table

Quotes are verbatim from the saved text, except that math typography is approximated where
pdftotext dropped Greek letters, bars or superscripts. Such cases are noted in brackets.

| claim | source | verbatim quote | saved file |
|---|---|---|---|
| Ito's lemma statement | MIT 18.S096 L18 | [quote removed: 35 words] | mit_18s096_lec18_ito.pdf |
| Ito proof drops dt dB, dt^2 | MIT 18.S096 L18 | "We can ignore the terms dtdBt and (dt)2 ." | mit_18s096_lec18_ito.pdf |
| ABM definition | MIT 18.S096 L18 | "[quote removed: 17 words]" | mit_18s096_lec18_ito.pdf |
| Quadratic variation of BM | MIT 18.S096 L17 | "[quote removed: 18 words]" [sum and limit subscript dropped] | mit_18s096_lec17.pdf |
| Reflection principle | MIT 18.S096 L17 | "P(M (t) ≥ a) = 2P(B(t) > a) = 2 − 2Φ( a/√t )." [fraction typeset] ... "is also known as the ‘reflection principle’." | mit_18s096_lec17.pdf |
| OU SDE | Bao, Ullah, Wang 2014 | "dx(t) = κ(µ − x(t))dt + σdB(t), (2.1)" | bao_ullah_wang_2014_ou_estimator.pdf |
| Exact AR(1) discretisation | Bao, Ullah, Wang 2014 | "The exact discrete model corresponding to (2.1) is an AR(1) model" ... "where φ = exp(−κh), α = µ[1−exp(−κh)]" | bao_ullah_wang_2014_ou_estimator.pdf |
| LS/ML estimator of kappa | Bao, Ullah, Wang 2014 | [quote removed: 21 words]" [fraction typeset] | bao_ullah_wang_2014_ou_estimator.pdf |
| kappa bias serious when slow | Bao, Ullah, Wang 2014 | [quote removed: 39 words] | bao_ullah_wang_2014_ou_estimator.pdf |
| Bias O(1/T) in span | Bao et al. citing Tang-Chen | "[quote removed: 29 words] | bao_ullah_wang_2014_ou_estimator.pdf |
| Frequency does not fix bias | Bao et al. citing Phillips-Yu | "[quote removed: 30 words]" | bao_ullah_wang_2014_ou_estimator.pdf |
| OU fit mapping on daily data | Avellaneda-Lee 2010 | "κ = −log(b) ∗ 252" | avellaneda_lee_2010_statarb.pdf |
| OU stat-arb decay | Avellaneda-Lee 2010 | [quote removed: 40 words] | avellaneda_lee_2010_statarb.pdf |
| Their cost assumption | Avellaneda-Lee 2010 | [quote removed: 21 words] | avellaneda_lee_2010_statarb.pdf |
| RV bias grows with n | ZMA 2005 (NBER WP) | [quote removed: 16 words] | zma_2005_tsrv_nber.pdf |
| Additive noise model | ZMA 2005 | "Yti = Xti + ti : (4)" [epsilon dropped by extraction] | zma_2005_tsrv_nber.pdf |
| TSRV construction | ZMA 2005 | [quote removed: 25 words] [n-bar and epsilon-hat dropped] | zma_2005_tsrv_nber.pdf |
| Optimal K | ZMA 2005 | [quote removed: 31 words]" [= is the extraction of /] | zma_2005_tsrv_nber.pdf |
| Small-sample adjustment | ZMA 2005 | "Hence one can argue that one should take a(1 n=n) = 1, yielding (41)." [minus and bar dropped] | zma_2005_tsrv_nber.pdf |
| Noise not i.i.d. | Hansen-Lunde | [quote removed: 23 words] | hansen_lunde_2006.pdf |
| Bias correction helps MSE | Hansen-Lunde | "The bias correction can greatly reduce the mean squared error of the RV" | hansen_lunde_2006.pdf |
| mu1 constant | BNS 2006 | "µ1 = E |u| = √2/√π ≃ 0.79788 (5)" | bns_2006_bipower_jumps.pdf |
| BV/RV limit without jumps | BNS 2006 | "[quote removed: 16 words]" | bns_2006_bipower_jumps.pdf |
| vartheta constant | BNS 2006 | "ϑ = π 2 /4 + π − 5 ≃ 0.6090. (6)" | bns_2006_bipower_jumps.pdf |
| LM window choice | Lee-Mykland 2008 | [quote removed: 17 words] | lee_mykland_2008.pdf |
| LM 1% threshold | Lee-Mykland 2008 | "Equivalently, β∗ = − log(− log(0.99)) = 4.6001." | lee_mykland_2008.pdf |
| LM constant c | Lee-Mykland 2008 | "c = E|Ui | = 2/ π ≈ 0.7979." [square root dropped] | lee_mykland_2008.pdf |
| LM sampled sparsely to avoid noise | Lee-Mykland 2008 | [quote removed: 17 words] | lee_mykland_2008.pdf |
| ASJ statistic limits | Ait-Sahalia-Jacod 2009 | [quote removed: 32 words] | aitsahalia_jacod_2009_jumps.pdf |
| ASJ data show noise | Ait-Sahalia-Jacod 2009 | [quote removed: 27 words] | aitsahalia_jacod_2009_jumps.pdf |
| ASJ test weakest | Maneesoonthorn et al. | "The ASJ is the least powerful test overall" | maneesoonthorn_jump_tests_which.pdf |
| Noise-robust tests at 5 s | Maneesoonthorn et al. | [quote removed: 34 words] | maneesoonthorn_jump_tests_which.pdf |
| Multiple-testing false jumps | Bajgrowicz et al. | [quote removed: 41 words] | bajgrowicz_scaillet_treccani.pdf |
| Up to 90% spurious | Bajgrowicz et al. | [quote removed: 20 words] | bajgrowicz_scaillet_treccani.pdf |
| Jumps rare, no clustering | Bajgrowicz et al. | "jumps are rare events, they do not cluster in time" | bajgrowicz_scaillet_treccani.pdf |
| Jumps about 1% of QV in tick data | Christensen-Oomen-Podolskij | [quote removed: 30 words] | christensen_oomen_podolskij_fact_friction.pdf |
| Low-frequency jump measures spurious | Christensen-Oomen-Podolskij | [quote removed: 21 words] | christensen_oomen_podolskij_fact_friction.pdf |
| CME futures tick data used | Christensen-Oomen-Podolskij | [quote removed: 25 words] | christensen_oomen_podolskij_fact_friction.pdf |
| Kou model components | Kou 2002 | [quote removed: 33 words]" [lambda dropped] | kou_2002.pdf |
| Merton jumps normal | Kou 2002 | "In Merton’s paper Y s are normally distributed." | kou_2002.pdf |
| Kou: option-pricing purpose | Kou 2002 | [quote removed: 20 words] | kou_2002.pdf |
| Queue-conditional up-move probability | Cont-de Larrard | [quote removed: 30 words] | cont_delarrard_2013_markov_lob.pdf |
| Volatility from order flow | Cont-de Larrard | [quote removed: 21 words] | cont_delarrard_2013_markov_lob.pdf |
| Diffusion limit terms | Cont-de Larrard | [quote removed: 19 words] | cont_delarrard_2013_markov_lob.pdf |
| eta estimator | Dayri-Rosenbaum | [quote removed: 24 words] | dayri_rosenbaum_large_tick.pdf |
| eta small = mean reversion, large tick | Dayri-Rosenbaum | [quote removed: 27 words] | dayri_rosenbaum_large_tick.pdf |
| Implicit spread | Dayri-Rosenbaum | "the quantity 2ηα can be seen as an implicit spread" | dayri_rosenbaum_large_tick.pdf |
| Large-tick definition | Dayri-Rosenbaum | "large tick assets, for which the effective spread is almost always equal to one tick" | dayri_rosenbaum_large_tick.pdf |
| E-mini tick oscillation | Safari-Schmidhuber 2025 | [quote removed: 35 words] | safari_schmidhuber_2025_trends_reversion.pdf |
| Not a profitable strategy | Safari-Schmidhuber 2025 | [quote removed: 20 words] | safari_schmidhuber_2025_trends_reversion.pdf |
| Bounce rule and its risk | Safari-Schmidhuber 2025 | [quote removed: 42 words] | safari_schmidhuber_2025_trends_reversion.pdf |
| Relative latency drives HFT performance | Baron et al. | "differences in relative latency account for large differences in HFTs’ trading performance." | baron_etal_hft_risk_return_wp.pdf |
| Speed helps market making | Baron et al. | "speed is useful for a variety of strategies including market making and cross-market arbitrage." | baron_etal_hft_risk_return_wp.pdf |
| Latency vs fills for takers | Cartea-Jaimungal-Sanchez-Betancourt | "there is no guarantee that MLOs are filled." | cartea_jaimungal_sb_latency.pdf |
| CJP book covers at-the-touch MM and adverse selection | CJP 2015 front matter | "10.2.2 Market Making At-The-Touch" ... "10.4 Market Making with Adverse Selection" | cjp_2015_frontmatter.pdf |
| ASJ book scope | Princeton UP page (Wayback) | [quote removed: 22 words] | asj_2014_princeton_wayback.html |
| MBP-10 contents | Databento docs | [quote removed: 18 words] | databento_mbp10_docs.html |
| Cloud price, A10 box | Lambda pricing | "NVIDIA A10 24 GB 30 226 GiB 1.3 TiB SSD $1.29" | lambda_pricing.html |
| Cloud price, CPU box | Hetzner cloud | [quote removed: 19 words] | hetzner_cloud.html |
| MES tick, value, commission | repo | `_p("MES", "sp500", MICRO, "0.25", "1.25", "5", 122, admissible=False)` | rules/products.py |

##### 13. Failures, gaps and limits (for the lead)

- Core texts not read in full.
  - Shreve II: the Springer page returned a bot challenge, and the Wayback capture was an empty
    JavaScript shell. Both are deleted and logged as failed.
  - Ait-Sahalia-Jacod (2014): book description only.
  - Cartea-Jaimungal-Penalva (2015): front matter and table of contents only.
  - The equations here come from open papers and MIT OCW notes on the same material, not from the
    three books.
- Merton (1976): the NYU copy returned 404, and MIT DSpace returned 429 and then failed. It is described
  via Kou (2002).
- Yu (2012) and Tang-Chen (2009): the SMU repository returned an empty bot page, and the CUHK archive
  and CORE returned challenge pages. The AR(1) bias formula is from memory [unverified] and was checked
  only by my Monte Carlo (E4). It matches well at phi = 0.95 and understates the bias at phi = 0.999.
- Robert-Rosenbaum (2011): HAL served an "are you a bot" page. I did not try Scrapling because the
  needed content was available via Dayri-Rosenbaum.
- The CME MES spec page (Wayback) renders its table in JavaScript, so it was not used. The tick and
  commission come from rules/products.py.
- mit_18s096_lec5.pdf was fetched but not used.
- Not fetched: Roll (1984), Lo-MacKinlay (1988), realised kernels (2008), pre-averaging (2009), LM12. Each
  is marked [unverified] where named.
- Not checked: whether the repo has a macro-release calendar for H-SDE-NEWS.
- All worked examples are synthetic: an illustrative level of 5000, 15% volatility, and an assumed
  fills-per-session range. Real MES 1-s zero-return fractions, update counts per session, fill counts
  and adverse-selection sizes are unknown until the pilot. No market data was read.
- Budget: 15 of 60 WebSearch calls used. No Firecrawl, no Scrapling. No key was read.
- I found no out-of-sample, cost-inclusive evidence that any method in this section makes money for a
  slow 1-lot passive trader. The two directly relevant sources point the other way: Safari-Schmidhuber
  on the E-mini tick bounce, and Baron et al. on latency. The positive value of these methods for the
  program is measurement: eta, TSRV, OU half-lives, jump accounting, and the touch-vs-fill gap.
- Quote check: work/C2_SDE/C2_SDE_checkquotes.py tests every evidence-table quote against the saved
  text (layout and plain pdftotext). 9 of the roughly 60 quotes fail exact string matching, all because
  of PDF typography: fractions, hats, dropped Greek letters, two-column interleaving and line-break
  hyphenation. I read each one by eye in work/C2_SDE/raw/ and confirmed it.
- Written 2026-10-21 02:21 to 02:45 PDT.

##### Corrections after review (Stage E.28, MathReviewer G1)

- MG1-01: both Kou quotes (body, evidence table) replaced with the verbatim abstract sentence.
- MG1-02: "(DJIA 2004)" changed to "(DJIA, 2000-2002; September 2004 version)".
- MG1-03: added a bullet after the (41) bullet in E5b naming the (K-1)/n subgrid edge effect, with the 0.981 / 0.984 / 0.964 predictions and the pilot remedy.
- MG1-04: E7 now says 2232 points^2 is the continuous (diffusive) variance and that a jump share s adds s/(1-s) x 2232.
- MG1-05: Theorem 1 now stated for the rescaled price s_{n log(n) t}/sqrt(n), with eq. (13) cited for the per-unit-time sigma.
- MG1-06: uncertainty-zone attribution split into model (Robert-Rosenbaum 2011) and estimator consistency (Robert-Rosenbaum 2012, per Dayri-Rosenbaum ref. [35]); the verbatim quote row in the evidence table is unchanged.
- MG1-08: the 368th byte now described as the DBN record header's length field, marked [unverified].
- MG1-09: "E-mini tick oscillation" reworded to S&P 500 futures with a 0.25 tick (the E-mini grid).
- MG1-10: Kou density citation changed to the unnumbered display after eq. (1); the solution is cited as Kou eq. (3), re-derived.
- Not applied: MG1-07 (needs lead), MG1-11, MG1-12 (style), MG1-13 (review says no change). See reports/stage_e28_briefs/R_fix_G1.md.


### 2.2 Point processes: Poisson and Hawkes order arrivals

Source file: reports/stage_e28_briefs/C2_Hawkes.md.

#### E.28 methods brief, Part C2: point processes for order arrivals (Poisson, Hawkes, MLE, nonparametric kernels)

Worker: C2_Hawkes (MethodReader, opus high). Written 2026-10-21 PDT, starting 02:21. Pages:
`reports/stage_e28_briefs/pages/C2_Hawkes/` (log: `log.tsv`). Scripts and probe outputs:
`reports/stage_e28_briefs/work/C2_Hawkes/` (`C2_bench.py` with `C2_bench_results.json`, `C2_multi.py` with
`C2_multi_results.json`, `C2_examples.py` with `C2_examples.json`). Every number marked "measured" comes from those
files: synthetic data only, no market data read, nothing registered. N stays 538.

How to read this section. Section 0 sets up the one object everything else uses: the conditional intensity of a
point process and its likelihood. Sections 1 to 9 take each method in turn with the eight items the brief asks for:
(1) idea, (2) equations, (3) data, (4) what it estimates, (5) worked example, (6) pilot hypothesis, (7) compute,
(8) evidence. Section 10 covers software and measured speed, section 11 collects the candidate hypotheses in one
table, section 12 gives verdicts, then references, the evidence table and the gaps log.

Quotes are verbatim from the saved text files (pdftotext output of the saved PDFs, or the de-tagged HTML). pdftotext
mangles some mathematical symbols; where a quote contains mangled symbols I say so and restate the equation in clean
notation next to it.

---

##### 0. Foundations: counting processes, intensity, likelihood

**Objects.** A point process on [0, T] is a random set of event times 0 < t_1 < t_2 < ... < t_M <= T. Its counting
process is N(t) = number of events in (0, t]. In the multivariate case each event also has a type
k_m in {1, ..., D} (for example D = 4: buy market order, sell market order, bid-side limit order, ask-side limit
order), and N_i(t) counts type-i events.

**Conditional intensity.** With H_t the history (all event times and types before t),

    lambda_i(t) = lim_{dt -> 0} P( one type-i event in [t, t+dt) | H_t ) / dt.

In words: the instantaneous event rate of type i, given everything that has happened. Every model below is a choice
of how lambda depends on time and on the history. Bacry et al. (2013, eq. 3) write the same definition
(file `bacry_delattre_hoffmann_muzy_2013.txt`, line 240: "[quote removed: 16 words]").

**Compensator.** Lambda_i(t) = integral_0^t lambda_i(s) ds, the expected number of type-i events up to t given the
path of the intensity. N_i(t) - Lambda_i(t) is a martingale (zero-mean noise).

**Log-likelihood of any point process with an intensity.** For parameters theta,

    log L(theta) = sum_{m=1}^{M} log lambda_{k_m}(t_m | theta)  -  sum_{i=1}^{D} integral_0^T lambda_i(t | theta) dt.

Derivation sketch (assumption: at most one event at a time, intensity left-continuous and positive at events). Cut
[0, T] into small bins of width dt. In a bin with no event the probability is about 1 - lambda dt, whose log is about
-lambda dt; in a bin with a type-k event the probability is about lambda_k dt. Summing logs over bins and dropping the
constant M log dt gives the formula: the first sum rewards the model for putting high intensity where events occurred,
the integral penalises intensity where nothing occurred. Bacry, Mastromatteo and Muzy (2015) state it as their
eq. (70) (file `bacry_mastromatteo_muzy_2015.txt`, line 2106: "The log-likelihood of a non-homogeneous,
multi-dimensional Poisson defined as in Eq. (2) reads", followed by log L(µ, Φ) = − Σ_i ∫_0^T dt λ^i_t + Σ_m log
λ^{k_m}_{t_m}) and credit the MLE for Hawkes processes to Ogata.

**Ties matter for this program.** The formula assumes no two events share a timestamp. CME data have many events in
one matching-engine message (one aggressive order filling many resting orders) (background, reader's knowledge; the pilot will measure the profile). Databento timestamps are in
nanoseconds; `ts_event` is "The matching-engine-received timestamp expressed as the number of nanoseconds since the
UNIX epoch" (`databento_mbo_schema.html.txt`). Any Hawkes fit must first decide how to treat same-timestamp events
(merge one aggressive order's fills into one market-order event; drop or jitter exact ties). Filimonov and Sornette
(2015) list timestamp quality among the main sources of bias (quote in section 8).

---

##### 1. Homogeneous Poisson process

**(1) Idea.** Events arrive at a constant rate lambda, independently of the past. It is the "no memory" null model
for order arrivals and the baseline inside every queue model of fill probability (the Cont-Stoikov-Talreja style
models belong to another C2 reader; here only the point-process side).

**(2) Equations.** lambda(t) = lambda (constant). Counts in a window of length tau are Poisson:
P(N(tau) = j) = exp(-lambda tau) (lambda tau)^j / j!, with mean = variance = lambda tau. Gaps between events are
i.i.d. exponential with mean 1/lambda. Log-likelihood: log L = M log lambda - lambda T, maximised at
lambda_hat = M / T, with standard error sqrt(M) / T (from the second derivative -M / lambda^2).

**(3) Data.** Event times of one type. tbbo is enough for trade arrivals (it "provides every trade event alongside
the BBO immediately before the effect of each trade", `databento_tbbo_schema.html.txt`); mbp-10 or mbo for limit-order
and cancel arrivals. One contract for 4 to 12 months is far more than enough for a rate; the issue is that the rate
is not constant (section 2).

**(4) Estimates.** A single rate per event type; under the model, the probability that a queue of Q lots ahead of a
passive order is consumed within tau seconds.

**(5) Worked example (fill probability, measured).** Assume market sells of size 1 hit the bid at lambda = 2 per
second, 20 lots are ahead of our 1-lot bid, and nothing else changes the queue (no cancellations ahead, no level
clearing). We are filled when 21 market-sell lots have arrived: P(fill within tau) = P(N(tau) >= 21).
At tau = 10 s, lambda tau = 20 and P(Poisson(20) >= 21) = 0.441; at tau = 1 s it is 6e-15; at 60 s it is 1.000
(`C2_bench_results.json`, key `fill_prob`). Section 3 repeats this with clustered (Hawkes) arrivals of the same mean.

**(6) Pilot hypothesis.** Not a trading hypothesis on its own. Its job is to be the null in two tests: the
over-dispersion test (H-C2-0 in section 11: variance of counts equals the mean) and the fill-model comparison
(H-C2-3). It adds no configuration to N when used only as a benchmark that is fixed in advance.

**(7) Compute.** Trivial (counting).

**(8) Evidence.** Order flow is not Poisson: it clusters. Bacry, Mastromatteo and Muzy (2015) summarise the
Hardiman-Bouchaud variance estimator with "[quote removed: 16 words]" and report estimated branching ratios far from zero on E-mini data (section 8). The LOB-simulation review
of Jain et al. (2024) names "volatility clustering" as the first improvement of Hawkes over Poisson models
(`arxiv_2402_17359.txt`, line 307: [quote removed: 32 words] A counterpoint: Lokin and Yu (2026) get usable fill probabilities from queues driven by state-dependent
Poisson flows on FX spot data, while noting the model is "slightly overestimated when the best-bid queue is large"
(`lokin_yu_2026_fillprob.txt`, lines 1766-1768; quoted in section 9).

---

##### 2. Inhomogeneous (time-varying) Poisson process

**(1) Idea.** Same independence, but the rate follows a known or estimated clock: lambda(t) = mu(t). On CME index
futures the rate is high at the 06:30 PT cash open and near 13:00 PT, low over lunch and overnight, and jumps at
scheduled news (08:30 ET releases, FOMC) (background, reader's knowledge; the pilot will measure the profile). An inhomogeneous Poisson model with a fixed intraday profile is the honest
baseline that any Hawkes model must beat, because a Hawkes model fitted to data with an unmodelled profile reads the
profile as self-excitation (section 8).

**(2) Equations.** Counts in (a, b] are Poisson with mean integral_a^b mu(t) dt. Log-likelihood
log L = sum_m log mu(t_m) - integral_0^T mu(t) dt. Common estimators: (i) piecewise-constant mu on 5- or 15-minute
bins of the trading day, averaged over days (mu_hat_bin = events in that bin over all days / (days x bin length));
(ii) kernel smoothing of the pooled event times; (iii) a parametric shape (for example a sum of a constant and decaying
bumps after the open and after each scheduled release). Time change: s = Lambda(t) = integral_0^t mu turns the process
into a unit-rate Poisson process in "business time"; that is the time-rescaling idea of section 6. In the Hawkes
literature the same object is the exogenous intensity mu(t): Bacry, Mastromatteo and Muzy (2015), section 2.2.2
"Exogenous non-stationarity", lines 305-308: [quote removed: 45 words]

**(3) Data.** Event times (any schema) across many days; the profile needs many days because each bin is averaged
across days. Four months (about 84 trading days) give about 84 observations per bin, enough for a stable profile at
5-minute resolution for frequent events (thousands per bin per day); news-window profiles need more, since there are
only about 4 to 8 high-impact releases a month.

**(4) Estimates.** The intraday activity profile and the news response of each event type; the expected number of
opposite-side market orders in the next tau seconds given only the clock.

**(5) Worked example.** If the market-sell rate is 5 per second in the first second after an 08:30 ET release and
1 per second in the next, the expected count over those 2 s is 5 + 1 = 6 and the chance of no market sell at all is
exp(-6) = 0.0025; with a flat 1-per-second rate it would be exp(-2) = 0.135 (`C2_examples.json`, key `inhom`). For a
queue of 3 lots ahead, P(fill within 2 s) = P(Poisson(6) >= 4) = 1 - (1 + 6 + 18 + 36) e^-6 = 1 - 61 x 0.00248 = 0.849
under the news profile versus P(Poisson(2) >= 4) = 1 - (1 + 2 + 2 + 1.333) e^-2 = 1 - 6.333 x 0.1353 = 0.143 under
the flat rate.

**(6) Pilot hypothesis.** H-C2-0 (section 11) uses it as the null: "[quote removed: 22 words]". It also enters
as the baseline in H-C2-1 and H-C2-3. The profile itself must be frozen before any test; if its bin width or smoothing
is chosen by looking at results, each candidate counts in N.

**(7) Compute.** Seconds on the laptop.

**(8) Evidence.** Rambaldi, Pennesi and Lillo (2015) needed an explicit news-driven exogenous term for FX
(`rambaldi_pennesi_lillo_2015.txt`, abstract: [quote removed: 33 words]
Lallouache and Challet (2016) could fit a whole day with two or three exponentials but not two consecutive days; they and
BMM (2015) attribute the limit to intraday non-stationarity of the exogenous intensity (BMM summary,
`bacry_mastromatteo_muzy_2015.txt`, lines 1148-1152: [quote removed: 18 words] LC lines 922-923).

---
##### 3. Univariate Hawkes process: kernels, branching ratio, stationarity

**(1) Idea.** Each event raises the rate of future events for a while; the rise decays with a kernel phi. Market
orders beget market orders (order splitting, herding, algorithms reacting to each other). The Hawkes process is the
simplest model of this clustering, and it is linear: the intensity is a baseline plus a sum of decaying bumps, one per
past event.

**(2) Equations.**

    lambda(t) = mu + sum_{t_m < t} phi(t - t_m),        phi(s) >= 0 for s > 0, phi(s) = 0 for s <= 0.

- mu > 0: the exogenous (baseline) rate, events per second that arrive "from outside".
- phi: the excitation kernel; phi(s) is the extra rate at lag s after one event.
- n = ||phi|| = integral_0^inf phi(s) ds: the branching ratio, the expected number of direct "children" of one event.

Bacry, Mastromatteo and Muzy (2015) give the general D-dimensional definition as their eq. (2) (file
`bacry_mastromatteo_muzy_2015.txt`, lines 121-131: [quote removed: 61 words]"; layout flattened).

*Exponential kernel.* phi(s) = n beta exp(-beta s). beta (per second) sets the decay speed: an event's influence
halves every ln 2 / beta seconds; n is the integral. BMM eq. (6) uses the same parametrisation, alpha beta e^{-beta t}
(lines 214-217), and state the bivariate stability condition alpha^(s) + alpha^(c) < 1 as eq. (7). The exponential
kernel makes (N, lambda) Markov: between events lambda decays as d lambda = -beta (lambda - mu) dt and jumps by
n beta at each event (BMM Proposition 2, eq. (8), which omits the µ term: "dλt = −βλt dt + αβ dNt"). This is what
makes the O(N) likelihood (section 5) and exact simulation possible.

*Power-law kernel.* phi(s) = alpha beta / (1 + beta s)^{1 + gamma} (BMM eq. (9), "regularized power-law"). Its integral
is alpha beta x 1 / (beta gamma) = alpha / gamma, so stationarity needs alpha < gamma (BMM eq. (10), lines 270-274:
"[quote removed: 30 words] Long memory: the influence of an event decays like
s^{-(1+gamma)}, so events minutes ago still matter. Hardiman, Bercot and Bouchaud (2013) approximate a power law by a
sum of exponentials with power-law weights plus a short-lag cut-off so that the O(N) recursion still applies (their
eqs. (12)-(13); quoted in section 5).

*Stationarity and the mean rate.* If n < 1 the process has stationary increments and the mean rate is

    Lambda = mu / (1 - n).

Derivation: take expectations of the intensity equation in the stationary state:
Lambda = mu + integral phi(s) Lambda ds = mu + n Lambda. In D dimensions the condition is that the matrix of kernel
integrals ||Phi|| has spectral radius below 1 (BMM Proposition 1, lines 183-187: [quote removed: 40 words] and the mean rate
vector is Lambda = (I - ||Phi||)^{-1} mu, which equals BMM eq. (21), Λ = (I + Ψ̂(0))µ, since I + Ψ̂(0) =
(I - Φ̂(0))^{-1} by their eq. (20).

*Cluster (branching) representation.* Exogenous "immigrants" arrive as Poisson(mu); each event independently has
Poisson(n) children whose delays are drawn from phi / n; children have children, and so on. This maps onto a
Galton-Watson tree: BMM lines 992-1000: "[quote removed: 56 words] Consequences: mean cluster size 1 / (1 - n); the fraction of events that are
endogenous (have a parent) is n. BMM (lines 1190-1200) use this to read n as [quote removed: 16 words]

*Counts are over-dispersed.* For a window W much longer than the kernel's memory, Var[N(W)] / E[N(W)] -> 1 / (1 - n)^2
(Hardiman and Bouchaud 2014, their eq. (4) gives the integral of the autocovariance as Lambda / (1 - n)^2, so Var[N(W)] / E[N(W)] -> 1 / (1 - n)^2; file
`hardiman_bouchaud_2014_branching.txt`, line 114, symbols mangled). That gives the moment estimator of section 7.

**(3) Data.** Event times of one type: trades (tbbo suffices: the `side` field marks "A sk for a sell aggressor in a
trade, B id for a buy aggressor", `databento_tbbo_schema.html.txt`), mid-price changes (mbp-1 or mbp-10), or any one
book-event type (mbp-10 or mbo). A month of one liquid contract already has hundreds of thousands to millions of
events (the exact count for MES is not known to me and must be measured on the pilot; [unverified]). For a kernel
with memory of seconds, one trading day is already a large sample; the binding problem is non-stationarity across the
day, not sample size (section 6 evidence).

**(4) Estimates.** mu, n and the kernel shape (decay time 1/beta, or the power-law exponent); the predicted rate
lambda(t | history), which is a forecast of the next-seconds event rate.

**(5) Worked example (measured).** (a) Mean rate and endogeneity: mu = 0.5 per s, n = 0.8 gives Lambda =
0.5 / 0.2 = 2.5 events per s; 80 % of events are endogenous; clusters average 1 / 0.2 = 5 events. A simulation of
200,000 s with beta = 1 per s produced 502,398 events, an empirical rate of 2.512 per s against 2.5 in theory
(`C2_bench_results.json`, `hb_estimator`).

(b) Same mean, different fill risk. Re-run the section 1 fill example with Hawkes market sells of the same mean rate
2 per s (n = 0.7, beta = 1 per s, so mu = 2 x 0.3 = 0.6 per s), 20 lots ahead, starting at random times in a long
stationary simulation (797,653 events, 20,000 start times):

| window | P(fill), Poisson | P(fill), Hawkes | mean count, Hawkes | variance of count, Hawkes (Poisson: = mean) |
|---|---|---|---|---|
| 1 s | 6e-15 | 0.000 | 2.00 | 4.67 |
| 10 s | 0.441 | 0.392 | 19.97 | 156.7 |
| 60 s | 1.000 | 1.000 | 119.5 | 1265 |

With the same mean, clustering spreads the count: in 10 s the variance is 7.8 times the Poisson value. The fill
probability at 10 s drops from 0.44 to 0.39 and, more important for a passive trader, fills come in bursts: when the
queue does get eaten it is usually inside a burst of one-sided market orders, which is the adverse-selection setting
(Cartea, Jaimungal and Ricci, section 9). The theory check: for W >> 1/beta, Var/mean -> 1/(1 - 0.7)^2 = 11.1; at
60 s the measured ratio is 1265 / 119.5 = 10.6, close to the limit; at 10 s it is 7.8 because the window is only 10
kernel time constants.

**(6) Pilot hypothesis.** H-C2-0 and H-C2-1 in section 11 (over-dispersion after deseasonalising; out-of-sample
intensity forecast beats the seasonal Poisson baseline). The univariate model is the building block; trading use comes
through the bivariate buy/sell version (section 4) and markout conditioning (H-C2-2).

**(7) Compute.** One exponential-kernel likelihood evaluation over 1,000,000 events took 0.71 s in plain Python on the
laptop; a full three-parameter MLE on 100,220 events took 9.5 s (`C2_bench_results.json`, `speed_python`). A day of
MES market orders is a laptop job. No GPU.

**(8) Evidence.** Clustering is not in doubt; its size and shape are. On E-mini S&P mid-price changes, Hardiman,
Bercot and Bouchaud (2013) find a power-law kernel (`hardiman_bercot_bouchaud_2013.txt`, lines 7-10: [quote removed: 66 words] BMM's Figure 6 caption (lines 1123-1126) says the E-mini kernel and the EuroStoxx trade
kernel "is almost identical" in shape across markets and years, and they conclude (lines 1137-1139) that [quote removed: 25 words] Lallouache and Challet (2016) on FX: significance is reachable only for short
windows (section 6). None of this is a trading result.

---
##### 4. Multivariate Hawkes for order-book events (buy and sell market orders, limit orders, cancels, price moves)

**(1) Idea.** Give each event type its own intensity and let every type excite every other type through its own
kernel. The matrix of kernel integrals is a map of "who triggers whom, how strongly, how fast": a market buy that
eats the ask triggers new ask limit orders (refill, i.e. resiliency), more market buys (splitting), and an up-tick of
the mid; an up-tick triggers sell-side activity (mean reversion). This is the natural model for the events that
decide whether and when a passive 1-lot order fills and what happens to the price afterwards.

**(2) Equations.**

    lambda_i(t) = mu_i + sum_{j=1}^{D} sum_{t_m < t, k_m = j} phi_ij(t - t_m),    i = 1..D.

- phi_ij: effect of a type-j event on the type-i rate (i = target, j = source).
- ||Phi|| = matrix of n_ij = integral phi_ij; stationarity needs spectral radius(||Phi||) < 1; mean rates
  Lambda = (I - ||Phi||)^{-1} mu (section 3).
- Exponential case: phi_ij(s) = n_ij beta_ij exp(-beta_ij s). With one shared beta there are D + D^2 + 1 parameters
  (D = 4 gives 21).

*Bivariate buy/sell market orders* (D = 2, symmetric): n_ii = a_s (self), n_ij = a_c (cross). The eigenvalues of
[[a_s, a_c], [a_c, a_s]] are a_s + a_c and a_s - a_c, so stationarity is a_s + a_c < 1, BMM eq. (7) ("α(s) + α(c) < 1").

*Resiliency response (Large 2007).* BMM eq. (66) restate Large's response function: G_ij(t) dt = E[dN_i(t) | F_0,
dN_j(0) = 1] - E[dN_i(t) | F_0], the extra type-i activity at lag t caused, directly or through cascades, by one
type-j event at 0. For a Hawkes process G = Psi = Phi + Phi*Phi + Phi*Phi*Phi + ... (BMM eqs. (17)-(18), lines 410-415;
"*" is convolution). The integral of Psi_ij is the total number of type-i events, children plus all later generations,
that one type-j event causes: ||Psi|| = (I - ||Phi||)^{-1} - I.

*Price model with mutually exciting up and down moves (Bacry, Delattre, Hoffmann and Muzy 2013).* Let N_1 count
up-ticks and N_2 down-ticks of the mid, X(t) = N_1(t) - N_2(t) the price in ticks. Mean reversion is modelled by
cross-excitation only (file `bacry_delattre_hoffmann_muzy_2013.txt`, eqs. (6)-(7), lines 262-270:
"λ1 (t) = µ + ∫ ϕ(t − s)dN2 (s)", "λ2 (t) = µ + ∫ ϕ(t − s)dN1 (s)"; symbols restored: ∫), with phi(t) = a e^{-b t} and ||phi|| = a / b < 1
(their eqs. (8)-(9); note their phi has no factor b, unlike section 3). Their Proposition 2.1 gives the signature plot
(variance per unit time of price changes over horizon tau) in closed form (lines 302-312, symbols partly mangled):

    C(tau) = Lambda ( kappa^2 + (1 - kappa^2) (1 - e^{-gamma tau}) / (gamma tau) ),
    Lambda = 2 mu / (1 - ||phi||),   kappa = 1 / (1 + ||phi||),   gamma = a + b.

C(0) = Lambda (tick-level variance, all moves count) falls to C(inf) = Lambda kappa^2 (diffusive variance: part of
each move is undone). This is a direct model of the "bounce" a passive fill sees in its 1 and 10 s markouts.

*State-dependent extensions.* The pure Hawkes intensity ignores the book. Bacry, Jaisson and Muzy (2016) say so in
their conclusion (`arxiv_1412_7096.txt`, lines 1098-1101: [quote removed: 53 words]
Morariu-Patrichi and Pakkanen (2022) let the kernels depend on a state (spread, queue imbalance) that switches at
events; Muni Toke and Yoshida (2020) and Sfendourakis and Muni Toke (2021) multiply a Hawkes-type intensity by
exp(theta' X(t)) with book covariates X (imbalance, spread). The Toke-Yoshida "ratio" form, quoted with mangled layout
(`toke_yoshida_2020.txt`, lines 943-951): λ^{i,k_i}_R(t) = λ_{0,R}(t) exp(Σ_j ϑ^{i,k_i}_j X_j(t)), "with some unobserved
baseline intensity λ_{0,R}(t)"; the baseline cancels when one predicts which type comes next, so only ratios are
estimated.

**(3) Data.**
- Buy/sell market orders only: tbbo is enough (aggressor side on every trade). One aggressive order that fills
  several resting orders should be merged into one event (same ts_event and side).
- Mid-price up/down moves (Bacry et al. 2013 model): mbp-1 or mbp-10 (or tbbo if only trade-driven moves are wanted).
- Limit orders and cancels at the best levels (Large's 10-D, Bacry-Jaisson-Muzy's 8-D models): mbp-10 records each
  event with an action ("A dd, C ancel, M odify, clea R book, or T rade") and the book level `depth`
  (`databento_mbp10_schema.html.txt`), which supports a level-I event classification. Separating a cancel from a
  modify that loses queue priority, and tracking one order's queue position, needs mbo [quote removed: 16 words] `databento_mbo_schema.html.txt`).
- Sample: 4 months of one contract is ample for D = 4 to 8 with exponential kernels if fitted day by day (each day
  is already 10^5 to 10^6 events for a liquid contract; [unverified] for MES until the pilot counts it). Kernels
  depending on a state variable need enough events in each state; rare states (wide spread on MES) may have too few.

**(4) Estimates.** The excitation matrix (who triggers whom), decay times, exogenous rates, the endogeneity of each
event type, resiliency (how fast a depleted best level refills after a market order), and at every instant the
intensities of the next market buy and sell, i.e. a short-horizon forecast of one-sided pressure.

**(5) Worked example.** (a) Stationarity: a_s = 0.5, a_c = 0.2 gives eigenvalues 0.7 and 0.3 (< 1, stationary); with
mu = (0.3, 0.3) per s, Lambda = (I - A)^{-1} mu = (1.0, 1.0) per s (`C2_examples.json`, `bivariate`): each side's
observed rate is 3.3 times its exogenous rate.

(b) Signature plot (Bacry et al. 2013 formula, illustrative parameters mu = 0.2 per s, ||phi|| = 0.6, b = 2 per s,
so a = 1.2, gamma = 3.2): Lambda = 2 x 0.2 / 0.4 = 1.0 tick^2 per s, kappa = 1 / 1.6 = 0.625,
C(inf) = 1.0 x 0.625^2 = 0.391. At tau = 1 s: (1 - e^{-3.2}) / 3.2 = 0.9592 / 3.2 = 0.2998, so
C(1 s) = 0.391 + (1 - 0.391) x 0.2998 = 0.573; C(0.1 s) = 0.912, C(10 s) = 0.410, C(60 s) = 0.394
(`C2_examples.json`, `signature`). Reading: over 10 s the realised variance is only 41 % of what counting every tick
would suggest, because up-moves trigger down-moves within about 1 / gamma = 0.3 s. For a passive order filled on an
up-move against it, part of the adverse move is expected to reverse within a second.

(c) Response totals: with ||Phi|| = [[0.5, 0.2], [0.2, 0.5]], ||Psi|| = (I - ||Phi||)^{-1} - I: (I - A)^{-1} =
(1 / 0.21) [[0.5, 0.2], [0.2, 0.5]] = [[2.381, 0.952], [0.952, 2.381]], so one exogenous market buy causes on average
1.381 further buys and 0.952 sells.

**(6) Pilot hypotheses.** H-C2-2 (markouts conditioned on the bivariate buy/sell intensity at fill time) and H-C2-3
(Hawkes-driven fill model) in section 11 are the two that touch the pilot's fill and markout measurements directly.
A third, H-C2-5, uses the Bacry et al. (2013) model: "[quote removed: 36 words]", statistic: mean squared markout forecast error difference, day-level DM-type t; 2 horizons x 1 model =
2 configurations. Each needs only mbp-1-level information; queue position (H-C2-3) is better with mbo.

**(7) Compute (measured on the laptop, synthetic 4-D data).** One evaluation of a 4-D, 21-parameter exponential
log-likelihood took 0.27 s on 100,386 events and 2.95 s on 999,087 events in plain Python (`C2_multi_results.json`).
A full MLE with numerical gradients needs about 22 evaluations per gradient step; at about 100 steps that is about
2,200 evaluations, i.e. 1.8 hours per million-event fit in plain Python (extrapolation, not measured). Analytic
gradients computed in the same pass, or a compiled loop (numba, C++), cut this to minutes [unverified speed-up
factor; numba is not installed in the project]. Per-day fits (which non-stationarity requires anyway) keep each fit
at 10^5 to 10^6 events. Memory is not a constraint (16 bytes per event: 100 million events = 1.6 GB, process by day).
No GPU needed. A cloud machine is unnecessary; if wanted, Lambda's 1x A10 instance (30 vCPUs, 226 GiB RAM) lists at
$1.29 per GPU-hour (`lambda_pricing.html.txt`), so a 10-hour batch of parallel daily fits would cost about $13.

**(8) Evidence.**
- Large (2007), as summarised by BMM (lines 1588-1607; primary paper paywalled, not read): LSE Barclays data at 1 s
  resolution for January 2002, a 10-D Hawkes model, "[quote removed: 47 words]
- Muni Toke (2011): [quote removed: 38 words]"
  (`toke_2011_marketmaking.txt`, lines 163-169), verified on "equity, bond futures, index futures" (lines 20-21).
- Bacry, Jaisson and Muzy (2016), DAX and Bund futures June 2013 to June 2014, 8-D level-I model
  (`arxiv_1412_7096.txt`, lines 1081-1086): [quote removed: 38 words] (lines 1093-1095) "market orders are more exogenous than limit and cancel orders".
  The 0.3 ms figure matters here: BJM find one of the two kinds of influence (the fast, localized kind, which is how market
  orders act) concentrated at about 0.3 ms, faster than this program can react (tens of ms from the operator's location); the other kind is
  spread over a wide range of time scales.
- Lallouache and Challet (2016), FX: [quote removed: 21 words] (`lallouache_challet_2016.txt`, lines
  171-172).
- Rambaldi, Bacry and Lillo (2017), Eurex Bund and DAX futures: models that ignore order size fail [quote removed: 16 words]
  `rambaldi_bacry_lillo_2017.txt`, abstract).
- Morariu-Patrichi and Pakkanen (2022): "excitation effects in the order flow are strongly state-dependent"
  (`morariu_pakkanen_2022.txt`, abstract).
- Martins and Hendricks (2016), JSE LOB data: fit quality "improves as the number of exponentials is increased, with a
  sum-of-three-exponentials yielding the best fit" (`arxiv_1604_01824_multivar_signif.txt`, abstract).
- Lu and Abergel (2018) report inhibition effects (negative influences) that linear Hawkes cannot represent:
  [unverified, search snippet only; the HAL copy returned a bot check].
- Bacry et al. (2013) fit the price model to Euro-Bund and Euro-Bobl futures ("consistent with empirical fits on
  futures Euro-Bund and Euro-Bobl in several situations", abstract). This is a fit of the signature plot, not a
  forecast test.

---
##### 5. Maximum-likelihood estimation and the O(N) recursion for exponential kernels

**(1) Idea.** Write the probability of the observed event sequence as a function of the parameters (section 0) and
maximise it. For general kernels each intensity value needs a sum over all past events, so one likelihood evaluation
costs O(N^2). For exponential kernels the sum can be carried forward event by event, so it costs O(N), which is why
exponential and sum-of-exponential kernels dominate practice.

**(2) Equations (univariate, phi(s) = n beta e^{-beta s}, observation window [0, T]).**

Intensity at the i-th event: lambda(t_i) = mu + n beta A_i, where A_i = sum_{j < i} exp(-beta (t_i - t_j)).

Recursion: A_1 = 0, and A_i = exp(-beta (t_i - t_{i-1})) (1 + A_{i-1}). Proof: every term of A_{i-1} and the new
event at t_{i-1} (the "1") are all discounted by the same factor exp(-beta (t_i - t_{i-1})).

Compensator: integral_0^T lambda(t) dt = mu T + sum_i n (1 - exp(-beta (T - t_i))), because each event adds
integral_0^{T - t_i} n beta e^{-beta s} ds = n (1 - e^{-beta (T - t_i)}).

Log-likelihood:

    log L(mu, n, beta) = sum_{i=1}^{N} log( mu + n beta A_i )  -  mu T  -  n sum_{i=1}^{N} (1 - e^{-beta (T - t_i)}).

Martins and Hendricks (2016) write the same structure for a sum of exponentials with the recursion credited to
Ozaki (1979) (`arxiv_1604_01824_multivar_signif.txt`, lines 574-580, layout mangled: "[quote removed: 19 words]"). Lallouache and Challet (2016)
state the complexity gain (`lallouache_challet_2016.txt`, lines 163-164: [quote removed: 33 words] BMM (lines 2122-2126): [quote removed: 64 words]

Note a disagreement: Martins and Hendricks (lines 623-626) say the O(N) advantage "does not translate to the
multivariate case". BMM's O(M D) statement and the implementation in `C2_multi.py` (one D-vector of decayed counts
carried forward, D x D work per event) show that it does; with distinct decays per pair the recursion keeps D^2 accumulators and stays linear in N. I follow BMM.

*Multivariate form used in `C2_multi.py`.* With one beta: R_j(t) = sum over past type-j events of e^{-beta (t - t_m)};
lambda_k(t_m) = mu_k + beta sum_j n_kj R_j(t_m^-); log L = sum_m log lambda_{k_m}(t_m) - T sum_k mu_k -
sum_m (sum_k n_{k, k_m}) (1 - e^{-beta (T - t_m)}).

*Power laws inside the recursion.* Hardiman, Bercot and Bouchaud (2013) build a power law from exponentials
(`hardiman_bercot_bouchaud_2013.txt`, lines 177-190, layout mangled): phi(tau) = (n / Z) [ sum_{i=0}^{M-1}
xi_i^{-(1+eps)} e^{-tau / xi_i} - S e^{-tau / xi_{-1}} ], scales xi_i = tau_0 m^i, [quote removed: 30 words]". Footnote 1 of the same paper: "[quote removed: 34 words]".

*Optimiser practice.* Parameters are constrained (mu > 0, beta > 0, 0 <= n < 1); a log transform for mu and beta and
a logit for n make the problem unconstrained (as in `C2_bench.py`). The surface can be multi-modal in beta, so use
several starts: Lallouache and Challet: "[quote removed: 19 words]" (lines 169-170). Standard errors come from the inverse of the observed information
(negative Hessian of log L at the maximum); the asymptotic normality result for Hawkes MLE is due to Ogata (1978)
[unverified: not fetched; cited from memory of the literature and by BMM only as "first introduced by Ogata"].

*Alternatives.* EM using the branching structure (BMM lines 2130-2146: E-step "the probability pmm0 that ... tm is an
ancestor of tm0", M-step parameters from these probabilities; fast when few events fall within one kernel width,
slow for long-memory kernels); method of moments (BMM line 2146); penalised convex MLE with fixed decays for large D
(BMM lines 2155-2170: [quote removed: 30 words]").

**(3) Data.** Any event-time data; the recursion needs events sorted in time with ties resolved.

**(4) Estimates.** Point estimates and standard errors of mu, n (or the matrix n_ij), decay rates; the maximised
log-likelihood for model comparison (likelihood ratio between nested kernels; AIC or BIC across kernel families;
out-of-sample log-likelihood for forecast comparison, H-C2-1).

**(5) Worked example (hand, checked by code).** Four events at t = (0.5, 1.0, 1.2, 3.0) s, window T = 4 s,
mu = 0.5 per s, n = 0.6, beta = 2 per s (so n beta = 1.2).

| i | t_i | A_i (recursion) | lambda(t_i) = 0.5 + 1.2 A_i | log lambda |
|---|---|---|---|---|
| 1 | 0.5 | 0 | 0.5000 | -0.6931 |
| 2 | 1.0 | e^{-1.0} (1 + 0) = 0.3679 | 0.9415 | -0.0603 |
| 3 | 1.2 | e^{-0.4} (1 + 0.3679) = 0.6703 x 1.3679 = 0.9169 | 1.6003 | 0.4702 |
| 4 | 3.0 | e^{-3.6} (1 + 0.9169) = 0.02732 x 1.9169 = 0.0524 | 0.5629 | -0.5747 |

Sum of log lambda = -0.8579. Compensator: mu T = 2.0; kernel terms 0.6 (1 - e^{-2 x 3.5}) = 0.5995,
0.6 (1 - e^{-6}) = 0.5985, 0.6 (1 - e^{-5.6}) = 0.5978, 0.6 (1 - e^{-2}) = 0.5188; total 2.0 + 2.3146 = 4.3145.
log L = -0.8579 - 4.3145 = -5.1724. The code gives -5.172567 with both the recursion and the O(N^2) double sum
(`C2_bench_results.json`, `hand`).

**Measured recursion versus naive sum (plain Python/numpy, laptop).**

| events N | naive O(N^2) | recursion O(N) | agreement |
|---|---|---|---|
| 2,000 | 0.065 s | 0.0015 s | 4.5e-13 |
| 5,000 | 0.755 s | 0.0036 s | 0 |
| 10,000 | 2.45 s (and about 2.4 GB RAM for the N x N matrix) | 0.0072 s | 1.8e-12 |
| 100,000 | not run | 0.071 s | |
| 1,000,000 | not run | 0.71 s | |

Parameter recovery: a simulated path with (mu, n, beta) = (0.5, 0.6, 2.0) and 100,220 events was fitted to
(0.498, 0.602, 1.980) in 9.5 s with three starts (`speed_python.full_mle_python`).

**(6) Pilot hypothesis.** MLE is the estimator inside H-C2-1, H-C2-2, H-C2-3 and H-C2-5. Every free modelling choice
(kernel family, number of exponentials, fixed or fitted decays, which event types, fit window: one day, one week)
changes the fitted intensities and so is a configuration. To keep N small, pre-register one specification: for
example a bivariate buy/sell market-order model, sum of three exponentials with fixed decays 1/beta = 0.1, 1 and 10 s,
seasonal baseline from the frozen profile, refitted each day on the previous day only.

**(7) Compute.** As measured above: univariate and low-dimensional fits on a day of data take seconds to minutes on
the laptop; no GPU. The only expensive case is full numerical-gradient MLE of D >= 4 models on many millions of
events in plain Python (hours); fix it with analytic gradients or a compiled loop, not with hardware.

**(8) Evidence.** MLE is standard and consistent for a correctly specified stationary model (the control fit above
recovers the truth). The failures in the literature come from misspecification, not from the estimator:
Filimonov and Sornette (2015) report [quote removed: 20 words] and upward bias in n from regime shifts and outliers
(`filimonov_sornette_2015_apparent.txt`, abstract; section 8 here).

---
##### 6. Goodness of fit: the time-rescaling theorem and residual tests

**(1) Idea.** If the model's intensity is right, then measuring time in units of "expected number of events"
turns any point process into a plain unit-rate Poisson process. So transform the observed gaps with the fitted
compensator and test whether the transformed gaps look like i.i.d. Exponential(1). This is the standard residual
check for every model in this section.

**(2) Equations.** Theorem (Brown, Barbieri, Ventura, Kass and Frank 2002, statement in `brown_etal_2002_rescaling.txt`,
lines 219-226; the PDF's Greek letters are mangled, l = lambda and L = Lambda; symbols restored: ∈, =, ∫ and the "fi" ligature in "Define"): [quote removed: 75 words]" In clean notation:

    tau_k = Lambda(t_k) - Lambda(t_{k-1}) = integral_{t_{k-1}}^{t_k} lambda(s | H_s) ds  ~  i.i.d. Exp(1),
    z_k = 1 - exp(-tau_k)  ~  i.i.d. Uniform(0, 1).

(Brown et al. eqs. (2.16)-(2.17), lines 314-326.) Derivation sketch: the probability of no event in (t_{k-1}, t_k)
given the history is exp(-tau_k), so P(tau_k > x) = e^{-x}; the conditioning on the past at each step makes the
tau_k independent. Assumptions: the intensity is the true conditional intensity, strictly positive, and events do not
coincide.

For the exponential Hawkes kernel the increments have a closed form: with D_k = t_k - t_{k-1} and
B_{k-1} = sum_{j <= k-1} e^{-beta (t_{k-1} - t_j)} = 1 + A_{k-1},

    tau_k = mu D_k + n B_{k-1} (1 - e^{-beta D_k}).

Tests on the tau_k (Lallouache and Challet 2016, `lallouache_challet_2016.txt`, lines 176-213):
- Kolmogorov-Smirnov against Exp(1) (or the z_k against Uniform). Brown et al. give the KS-plot bands
  (lines 337-340): "[quote removed: 25 words]" (ligature restored: "confidence"). Lallouache and Challet call it "a very (even excessively) demanding test".
- Ljung-Box on the tau_k for independence: Q = N (N + 2) sum_k rho_k^2 / (N - k), chi-square under the null; they
  start at lag 2 because their data cleaning induces a lag-1 artefact.
- Engle-Russell excess dispersion: S = sqrt(N) (sigma_hat^2 - 1) / sqrt(8), asymptotically N(0, 1), where
  sigma_hat^2 is the sample variance of the tau_k.
Their key remark (lines 180-184): [quote removed: 40 words]

**(3) Data.** Same as the fitted model; ties must be resolved first (a zero gap gives tau_k close to 0 and breaks the
test). Coarse timestamps distort the KS test (Lallouache and Challet, lines 920-922: "only the KS test is affected by
introduction of limited time resolution"). Databento's nanosecond ts_event is fine in resolution; the remaining issue
is genuinely simultaneous events within one matching-engine message.

**(4) Estimates/decides.** Whether a fitted intensity is adequate on held-out data; which kernel family survives.

**(5) Worked example.** For the four-event example of section 5: tau_1 = mu t_1 = 0.25; tau_2 = 0.5 x 0.5 +
0.6 x 1 x (1 - e^{-1}) = 0.25 + 0.3793 = 0.6293; tau_3 = 0.5 x 0.2 + 0.6 x 1.3679 x (1 - e^{-0.4}) = 0.1 + 0.2706 =
0.3706; tau_4 = 0.5 x 1.8 + 0.6 x 1.9169 x (1 - e^{-3.6}) = 0.9 + 1.1187 = 2.0187. z = (0.221, 0.467, 0.310, 0.867)
(`C2_bench_results.json`, `hand`). With n = 4 the KS band is plus or minus 1.36 / 2 = 0.68: four points can never
reject anything, which is the practical lesson: GOF needs thousands of events per test window.

**Measured cautionary result.** A pure Poisson process whose rate is drawn afresh from {0.3, 3.0} per s for each 300 s segment
(true branching ratio 0; 30,335 events over 20,000 s) was fitted with an exponential Hawkes model by MLE. The fit
returned n_hat = 0.956, beta_hat = 0.102 per s, mu_hat = 0.067 per s, and it **passed** the time-rescaling KS test
(KS statistic 0.0049, p = 0.45; mean of tau 1.000, variance 1.032, lag-1 autocorrelation 0.017). A correctly
specified control (true n = 0.6, beta = 2) was fitted to n_hat = 0.593, beta_hat = 1.988, KS p = 0.68
(`C2_bench_results.json`, `spurious`). So a passing residual test does not certify that the excitation is real: slow
regime changes and true self-excitation can be indistinguishable by these tests. This reproduces in miniature the
Filimonov and Sornette (2015) point (section 8).

**(6) Pilot hypothesis.** Use GOF as a pre-registered adequacy gate rather than as a hypothesis: "[quote removed: 47 words]" (the 50 % threshold is an
example; the lead sets it). A gate fixed in advance adds no configuration; trying several gates and keeping the one
that passes would.

**(7) Compute.** One O(N) pass after the fit; negligible.

**(8) Evidence.** Lallouache and Challet (2016), EBS FX, abstract: [quote removed: 86 words] Their conclusion (lines 902-904): "they describe very
precisely a large number of events (around on average 15000)" per day, while two consecutive days fail the LB test
(lines 922-923). For a 1-lot strategy this means: refit daily, and do not expect a single kernel to hold for months.

---
##### 7. Nonparametric kernel estimation

**(1) Idea.** Do not assume the kernel's shape (exponential, power law); estimate phi_ij(t) on a grid, or only its
integral n_ij, directly from the data. Use it to decide which parametric family is defensible, and to see on what
time scales the excitation lives (which matters for a strategy with tens of ms of latency).

**(2) Methods and equations.**

*(a) Nonparametric EM.* BMM (lines 2181-2196): the E-step estimates the probability that event m is the parent of
event m'; the M-step re-estimates phi on a grid and mu from those probabilities. Two drawbacks quoted there: [quote removed: 23 words] and [quote removed: 19 words]

*(b) Least-squares contrast.* Minimise C(mu, Phi) = sum_i [ integral_0^T lambda_i(t)^2 dt - 2 integral_0^T
lambda_i(t) dN_i(t) ] over piecewise-constant kernels (BMM eqs. (72)-(74), lines 2201-2212); its expectation equals
the L2 distance between the model intensity and the true one (their eqs. (75)-(76)), and with a Lasso penalty it suits
small samples.

*(c) Wiener-Hopf (Bacry and Muzy 2016).* Define the conditional intensity g_ij(t) = E[dN_i(t) | dN_j(0) = 1] / dt -
Lambda_i for t > 0 (BMM eq. (36)). Then the kernel matrix is the unique causal L1 solution of

    g(t) = Phi(t) + (Phi * g)(t),   t > 0       (BMM Theorem 2, eq. (38), lines 631-635)

where * is convolution. Algorithm (BMM lines 2265-2280): estimate Lambda_i = N_i(T) / T; estimate g(t) by kernel
density methods from the empirical cross-event lag distribution; discretise the integral equation on quadrature
points over a chosen support; solve the linear system for Phi on those points; recover mu from Lambda = (I + Psi_hat(0))
mu (eq. (21)). BMM (lines 2290-2296) prefer it to EM when kernels are "not localized (e.g., power-law)" or may be
negative. Bacry, Jaisson and Muzy (2016) adapt it to slowly decaying kernels and recover "a power-law decreasing kernel
over at least 6 decades" in simulation (`arxiv_1412_7096.txt`, lines 22-24).

*(d) Integrated cumulants (NPHC, Achab et al. 2017).* Estimate only the matrix of integrals ||Phi|| by matching the
second- and third-order integrated cumulants of the counts, no kernel shape at all (`achab_etal_2017_nphc.txt`,
abstract: [quote removed: 39 words] Cumulant estimation costs O(nd), O(nd^2), O(nd^3) for orders 1, 2, 3 (lines 339-340).

*(e) Binning and INAR (Kirchner 2017).* Count events in bins of width Delta; the bin counts approximately follow an
integer-valued autoregression INAR(p), estimated as an ordinary VAR(p) by conditional least squares; rescaled
coefficients estimate the kernel on the grid (`kirchner_2017.txt`, abstract: [quote removed: 52 words]"). This is the closest bridge to the program's existing
regression toolkit: it is a VAR on event counts, with Newey-West-style inference available.

*(f) Moment estimator of the branching ratio (Hardiman and Bouchaud 2014).* For a window W much longer than the
kernel memory, n ≈ 1 - sqrt( E[N_W] / Var[N_W] ) (BMM eq. (64), lines 1229-1233, from Hardiman and Bouchaud 2014,
whose abstract says it [quote removed: 17 words] BMM (lines 1240-1242) add: [quote removed: 17 words]

**(3) Data.** As for MLE. The nonparametric methods want more events than parametric ones, because each grid point
of g(t) is a density estimate; months of one contract are enough for D up to about 8 on a log-spaced grid from about
1 ms to 100 s, if fitted on stationary-enough subsamples (or with a seasonal baseline).

**(4) Estimates.** Kernel shapes, their integrals (endogeneity per pair), the time scales of excitation.

**(5) Worked example (measured, method (f)).** On the simulated path of section 3 (n = 0.8, 1/beta = 1 s, 502,398
events) the moment estimator gives:

| window W | mean count | variance | n_hat = 1 - sqrt(mean/var) |
|---|---|---|---|
| 10 s | 25.12 | 380.9 | 0.743 |
| 100 s | 251.2 | 6481 | 1 - sqrt(0.03876) = 1 - 0.1969 = 0.803 |
| 1000 s | 2512 | 59,795 | 0.795 |

With W = 10 kernel time constants the estimate is biased down (0.743); with W >= 100 it is within 0.01 of the truth (exact finite-window values 0.795 and 0.800). On real data
W must exceed the longest memory in the kernel, which for power-law kernels may be hours, so seasonality then
contaminates the variance: the estimator can only be as good as the deseasonalisation.

**(6) Pilot hypothesis.** Use one nonparametric fit (Wiener-Hopf or INAR on log-spaced lags) on the pilot's first
month only, to fix the parametric kernel family and the three fixed decays for H-C2-1 to H-C2-3, before any test
data are touched. That selection step is part of the frozen pipeline; if more than one family is carried forward to
a test, each counts in N. A useful descriptive output for the program: the fraction of buy-to-buy and
trade-to-refill excitation mass at lags below 50 ms (unreachable at retail latency) versus above.

**(7) Compute.** g(t) estimation is O(N x number of lags within the support) with sorted arrays; the Wiener-Hopf
solve is a dense linear system of size (D x grid points), e.g. 8 x 100 = 800 unknowns: trivial. Measured: tick's
nonparametric EM learner (HawkesEM) failed at construction on this machine with tick 0.8.0.2 ("'History' object has no
settable attribute '_minimum_col_width'", `C2_bench_results.json`, `speed_tick`), so an own numpy implementation of
(c) or (e) would be needed; both are a few hundred lines. Laptop is enough.

**(8) Evidence.** The Wiener-Hopf and NPHC methods are validated in their papers on simulations and applied
descriptively to Bund and DAX futures (BJM 2016) and to "financial order book data" (NPHC abstract). Rambaldi, Bacry
and Lillo (2017) apply Wiener-Hopf to Eurex futures with order sizes (section 4). All of this is descriptive
structure; none of these papers reports a forecast or trading test.

---

##### 8. The branching ratio as an endogeneity measure, and the criticality debate

**(1) Idea.** n is the fraction of events caused by earlier events. Filimonov and Sornette (2012) proposed it as a
measure of "reflexivity" and a warning signal for flash crashes; Hardiman, Bercot and Bouchaud (2013) argued that
markets sit at n close to 1 at all times; Filimonov and Sornette (2015) replied that the near-1 values are artefacts.
For this program the debate matters less for what n is than for the warnings it produced about fitting Hawkes models
to futures data.

**(2) Equations.** Endogenous fraction = n (one dimension), from Lambda = mu / (1 - n), so mu / Lambda = 1 - n (BMM,
lines 1194-1197). The FS 2012 estimator: exponential-kernel MLE on short windows; HBB 2013: power-law kernel MLE
(section 5); HB 2014: moment estimator (section 7 (f)).

**(3) Data.** E-mini S&P 500 mid-price changes in all three; this is the parent of MES, so the setting is directly
comparable. One contract of tbbo or mbp-1 is enough to reproduce the estimates.

**(4) Estimates.** A time series of n (for example per 30-minute window).

**(5) Worked example.** With mu = 0.5 and n = 0.8 the observed rate is 2.5 per s and only 0.5 of it (20 %) is
exogenous; at n = 0.95 the same mu gives 10 per s and 5 % exogenous. Near 1, small errors in n mean large changes in
implied exogeneity, which is why the bias sources below matter. The measured spurious fit in section 6 (true n = 0,
fitted 0.956) is the cautionary example.

**(6) Pilot hypothesis.** None recommended as a trading test (no published trading result; see (8)). If the lead
wants a diagnostic: "[quote removed: 22 words]"; 1 configuration; low prior.

**(7) Compute.** Small (hundreds of 30-minute univariate fits: minutes).

**(8) Evidence.**
- Filimonov and Sornette (2012), E-mini 1998-2010 (`filimonov_sornette_2012.txt`, abstract): [quote removed: 35 words]
- Hardiman, Bercot and Bouchaud (2013) (abstract, lines 10-16): [quote removed: 52 words]
- Filimonov and Sornette (2015) (`filimonov_sornette_2015_apparent.txt`, abstract): [quote removed: 123 words] The same abstract stresses "[quote removed: 27 words] and
  [quote removed: 23 words]
- Hardiman and Bouchaud (2014) (abstract): their moment estimator supports the view [quote removed: 22 words]
- Lallouache and Challet (2016), FX: n "high but sub-critical at about 0.8", and "[quote removed: 24 words]" (lines 917-921).
- BMM (lines 1244-1249) credit FS 2012 with showing the [quote removed: 18 words] and say the results "may be helpful to devise warning tools". I found no
  out-of-sample test of such a warning tool in the sources read [gap, not a finding of absence].

---
##### 9. Uses: order-arrival intensity forecasts, fill probability, short-horizon prediction, market making

This section treats the three uses the brief names as methods in their own right, with the evidence on whether each
works.

###### 9a. Forecasting order-arrival intensity

**(1) Idea.** At any instant, the fitted lambda_i(t) is a forecast of the rate of type-i events over the next
fraction of a second to a few seconds. For a passive bid, the relevant forecasts are the market-sell rate (fills) and
the market-buy and up-tick rates (the price moving away).

**(2) Equations.** Forecast over horizon h: E[N_i(t, t + h] | H_t] = integral_t^{t+h} E[lambda_i(s) | H_t] ds. For the
exponential kernel with shared beta the conditional mean intensity relaxes to its stationary mean:
E[lambda(t + s) | H_t] = Lambda + (lambda(t) - Lambda) e^{-(1 - n) beta s} in one dimension (derivation: take
expectations of d lambda = -beta (lambda - mu) dt + n beta dN, with E[dN] = lambda ds, giving a linear ODE with rate
beta (1 - n)). In D dimensions the decay matrix is beta (I - ||Phi||). Note the close link to features the program
already knows: with beta fixed, lambda(t) - mu = n beta x (exponentially weighted count of past events with decay
beta). The Hawkes fit mainly chooses the weights and decay; the feature itself is an EWMA of event counts.

**(3) Data.** tbbo for trade intensities; mbp-10 for book events.

**(4) Decides.** Expected next-h-second fills and one-sided pressure; inputs to quoting (skip, widen, cancel).

**(5) Worked example.** n = 0.6, beta = 2 per s, mu = 0.5 per s, so Lambda = 1.25 per s. Right after a burst,
lambda(t) = 4 per s. The excess 2.75 per s decays at rate (1 - 0.6) x 2 = 0.8 per s: after 1 s the expected rate is
1.25 + 2.75 e^{-0.8} = 1.25 + 1.236 = 2.49 per s; after 5 s, 1.25 + 2.75 e^{-4} = 1.30. Expected events in the next
1 s: 1.25 + 2.75 (1 - e^{-0.8}) / 0.8 = 1.25 + 2.75 x 0.6883 = 3.14, versus 1.25 under Poisson.

**(6) Pilot hypothesis.** H-C2-1 (section 11).

**(7) Compute.** Online update is O(D^2) per event (microseconds); fits as in sections 4-5.

**(8) Evidence.** On synthetic data where the model is true, the 4-D model beats a Poisson model with the right rates
by 0.118 nats of log-likelihood per event (`C2_multi_results.json`; this only illustrates the metric). On real data,
I found no published out-of-sample likelihood comparison on CME futures in the sources read; Lallouache and Challet's
failure of multi-day stationarity (section 6) predicts that day-ahead parameters will lose some of the in-sample gain.
[Gap, not a finding.]

###### 9b. Fill probability and queue depletion

**(1) Idea.** A resting 1-lot order fills when the volume ahead of it is consumed (by market orders and by
cancellations ahead) before the price moves away. Model each of those flows as point processes; the fill time is a
first-passage time. With Poisson flows there are closed forms (another C2 reader covers the Cont-Stoikov-Talreja
mathematics); with Hawkes flows one simulates from the fitted model conditional on the current history.

**(2) Equations.** Fill by time h if sum over market orders hitting the level in (t, t + h] of their sizes, plus
cancellations ahead, reaches Q_ahead + 1 before the level is cleared or the opposite quote moves. Monte Carlo:
simulate the fitted Hawkes model forward from the current intensities (Ogata thinning, as in `C2_bench.py`) R times;
P_hat(fill by h) = share of paths that reach the threshold. Sizes need a mark distribution (Rambaldi, Bacry and Lillo
2017: size and timing are not independent).

**(3) Data.** Queue position needs mbo (order IDs and fills); mbp-10 gives queue size by level but not one order's
place in it (the pilot can approximate it: back of the queue at placement, moved up by cancels in proportion).

**(4) Decides.** Expected fill probability and time for a passive order at each level; the fill model used in any
later backtest of a passive strategy.

**(5) Worked example (measured).** Section 3 (5b): with the same mean of 2 market sells per s and 20 lots ahead,
P(fill within 10 s) is 0.441 under Poisson and 0.392 under Hawkes (n = 0.7); the Hawkes count variance is 7.8 times
the Poisson one. A Poisson fill model therefore overstates fills in quiet periods and understates how concentrated
fills are in bursts.

**(6) Pilot hypothesis.** H-C2-3 (section 11): the Hawkes-driven fill model beats the seasonal-Poisson fill model on
out-of-sample Brier score of the pilot's 10 s fill indicator.

**(7) Compute.** R = 1,000 forward paths of 10 s at a few events per second is about 10^4 to 10^5 simulated events per
evaluated order; for 10^5 pilot orders that is 10^9 to 10^10 simulated events: hours to days in plain Python, minutes
to hours compiled, or use a variance-reduced analytic approximation. This is the one place a bigger CPU machine would
help; Lambda's 1x A10 instance (30 vCPUs) is listed at $1.29 per hour, and 30 vCPUs for 24 h would cost about $31
(`lambda_pricing.html.txt`). Sub-sampling the orders (for example 10,000) keeps it on the laptop.

**(8) Evidence.** Lokin and Yu (2026), FX spot, state-dependent (Cox/Poisson-type, not Hawkes) queue model
(`lokin_yu_2026_fillprob.txt`, lines 1766-1768): "[quote removed: 21 words]" (line wrap; the
bracket is mine). Arroyo, Cartea, Moreno-Pino and Zohren (2023) estimate fill times directly with a deep survival
model and report that "Our method significantly outperforms those typically used in survival analysis literature"
(`arroyo_etal_2023_fillsurv.txt`, abstract); they do not compare against a Hawkes model (0 mentions of "Hawkes" in the
text). A Hawkes-based dark-pool fill-time analysis exists (arXiv 1710.01452) [unverified, search snippet only]. I found
no paper that validates a Hawkes-driven fill model against realised fills of a small resting order on CME data.

###### 9c. Short-horizon prediction (next event type, sign, aggressiveness)

**(1) Idea.** Predict the type of the next event as the type with the largest intensity at t-.

**(2) Equations.** Predicted type at t- = argmax_i lambda_i(t-) (Sfendourakis and Muni Toke 2021, section 3.6). For
the ratio models, P(next is type i | an event occurs at t) = lambda_i / sum_j lambda_j, in which the unknown baseline
cancels.

**(3) Data.** tbbo for trade signs; mbp-10 for book-state covariates.

**(4) Decides.** Sign of the next trade or mid move; a direction signal.

**(5) Example of the benchmark trap.** Sfendourakis and Muni Toke (2021, lines 925-928) note that even full knowledge
of a two-type Poisson model with rates 1 and 2 only gives 2/3 accuracy, by always predicting the more frequent type;
accuracy must be judged against simple benchmarks such as "same as last".

**(6) Pilot hypothesis.** H-C2-4 (section 11), with a stated low prior; only worth running as part of a feature set
for the ML readers' models, not as a stand-alone rule.

**(7) Compute.** Small.

**(8) Evidence (negative for plain Hawkes).**
- Sfendourakis and Muni Toke (2021), 36 Paris stocks, 2015, parameters from the previous day (out-of-sample)
  (`sfendourakis_toke_2021.txt`, lines 940-945): "[quote removed: 45 words] Only the state-dependent
  model with imbalance helps: [quote removed: 22 words] (lines 950-951).
- Muni Toke and Yoshida (2020), next-day out-of-sample (`toke_yoshida_2020.txt`, lines 967-969): [quote removed: 28 words] Their Table 2: global accuracy 0.503 (Hawkes) versus 0.667 for the best marked ratio
  model with book covariates. They call the exercise "theoretical in the sense that we assume that these computations
  are instantaneous" (lines 895-896): no latency, no costs.
- Neural point processes: EasyTPP (Xue et al., ICLR 2024; `arxiv_2307_08097.txt`, lines 603-606): [quote removed: 27 words] Shi and Cartlidge (KDD 2022) report a neural Hawkes model beating
  stochastic and deep baselines on LOB event prediction [unverified, search snippet only].
- None of these is a cost-inclusive trading result.

###### 9d. Market making with Hawkes order flow (control models)

**(1) Idea.** Let market-order arrivals be mutually exciting and let them shift the short-term drift of the mid; solve
for optimal quotes (the HJB machinery belongs to the stochastic-control reader).

**(8) Evidence (simulation, not historical).** Cartea, Jaimungal and Ricci (2014/2018), abstract
(`cartea_jaimungal_ricci_2018_ora.txt`): [quote removed: 41 words] Their P&L comes from model simulation (lines
930-944): [quote removed: 34 words]". Lalor and Swishchuk (2025) use a neural
Hawkes LOB simulator as the environment for a market-making agent (`lalor_swishchuk_2025.txt`, abstract): again a
simulation study. The relevant lesson for a 1-lot passive order at retail latency is the adverse-selection one, which
H-C2-2 tests directly on pilot data.

---
##### 10. Open-source software and measured speed

| library | what it does | status (PyPI JSON fetched 2026-10-21) | measured here |
|---|---|---|---|
| tick (X-DataInitiative) | Hawkes simulation; parametric MLE / least squares for exponential and sum-of-exponential kernels; nonparametric EM, Wiener-Hopf, NPHC, ADM4, sum of Gaussians (`bacry_etal_2017_tick.txt`, Table 2) | 0.8.0.2, uploaded 2026-05-04, wheels cp311 to cp314 incl. manylinux x86_64; requires numpy >= 2.0. Release gap: 0.7.0.1 (2020-05-24, cp36-cp38 only) to 0.8.0.0 (2026-04-18) (`pypi_tick.json`) | Simulation works: 1,001,878 events of a 4-D exponential Hawkes in 0.46 s. Every learner failed at construction: `HawkesExpKern`, `HawkesSumExpKern` ("object has no settable attribute 'events'") and `HawkesEM` ("'History' object has no settable attribute '_minimum_col_width'") under Python 3.11 and 3.12 with 0.8.0.2 (logged); also seen under 3.13 and with 0.8.0.1 [unverified: not logged]; 0.8.0.0 has no Linux wheel (`C2_bench_results.json`, `work/C2_Hawkes/C2_tick_tb.py`). I did not debug further. |
| hawkeslib | univariate exponential Hawkes MLE/EM, Bayesian | 0.2.2, 2019-06-18, cp36 wheel only (`pypi_hawkeslib.json`) | not tried (stale) |
| hawkes (omitakahiro) | parametric Hawkes estimation | 1.0.0, 2021-04-01, source only (`pypi_hawkes.json`) | not tried |
| EasyTPP (Ant Group) | neural temporal point processes (PyTorch/TensorFlow), benchmark harness | 0.3.0, 2026-07-13 (`pypi_easy-tpp.json`) | not tried (GPU; see 9c evidence) |
| pyhawkes, hawkes R, PtPack | Bayesian (pyhawkes), R, C++ MLE | named by the tick paper (lines 74-82: "[quote removed: 28 words]") | not tried |
| own numpy code (`C2_bench.py`, `C2_multi.py`) | exact O(N) exponential-kernel log-likelihood (1-D and D-D), Ogata thinning simulation, time-rescaling residuals, multi-start MLE | written for this brief | 1-D: 0.71 s per likelihood evaluation on 10^6 events; full 3-parameter MLE on 100,220 events in 9.5 s. 4-D: 2.95 s per evaluation on 999,087 events. |

tick's published benchmark (lines 139-145): fits [quote removed: 49 words] I could
not reproduce any tick fit on this machine, so its speed claims stay [unverified here].

Practical conclusion: for this program's sizes (one contract, D <= 8, fits per day), an own compiled or vectorised
exponential-kernel likelihood with analytic gradients is the safest route; tick's simulator is usable for synthetic
checks. Reproducibility note: any library used must be pinned and its environment fingerprinted, since the tick
learner failure shows these packages can break silently between releases.

###### Compute summary (all methods)

| task | laptop (20 CPUs, 14 GB, RTX 3050 4 GB) | bigger machine or cloud | cost estimate |
|---|---|---|---|
| Poisson, seasonal profiles, moment estimators | seconds | not needed | 0 |
| 1-D / 2-D exponential Hawkes MLE, per day, 4-12 months | minutes in total (measured 9.5 s per 10^5-event fit) | not needed | 0 |
| 4-D to 8-D MLE per day | plain Python with numerical gradients: about 1.8 h per 10^6-event fit (extrapolated); with analytic gradients or compiled loop: minutes [unverified factor] | optional, parallel days | Lambda 1x A10 instance (30 vCPUs, 226 GiB) $1.29/h: 10 h = $12.90 |
| Nonparametric Wiener-Hopf / INAR | minutes | not needed | 0 |
| Monte Carlo Hawkes fill model on 10^5 orders | hours to days in Python; subsample to 10^4 orders | 30 vCPUs for 24 h | about $31 at $1.29/h |
| Neural TPP (EasyTPP, neural Hawkes) | the 3050's 4 GB VRAM limits batch size; feasible for small models [unverified] | single GPU | A10 24 GB at $1.29/h or Quadro RTX 6000 24 GB at $0.69/h; 20 GPU-hours = $14 to $26 |

Prices: `lambda_pricing.html.txt` (Lambda instances table, 1x plans: "NVIDIA A10 24 GB 30 226 GiB 1.3 TiB SSD $1.29",
[quote removed: 17 words] fetched 2026-10-21
09:31:40 UTC (02:31 PDT). The Hetzner page fetched alongside renders CPU prices with JavaScript, so no CPU-only price was extracted.

---

##### 11. Candidate pre-registerable hypotheses from the pilot (for the lead to choose from)

These are proposals, not declarations. Common design for all: the pilot's simulated 1-lot passive orders on one
contract (fill indicator within 1/10/60 s, queue time, markouts at 1/10/60 s in ticks); models fitted on day d-1 and
applied to day d (walk-forward, no information from day d); the seasonal profile and any kernel choice frozen on the
first pilot month, which is then excluded from testing; inference across days (day-clustered standard errors or
Newey-West on daily statistics); success threshold t > 3.0 as in the program. Sample-size arithmetic: for a two-group
difference in mean markout with sd = 1 tick, detectable difference 0.1 tick, power 0.8, the per-group n is
2 (z + 0.8416)^2 / 0.1^2: 1,570 at z = 1.96 and 2,952 at z = 3.0 (`C2_examples.json`); a markout sd of 2 ticks
quadruples it; within-day correlation inflates it further. The MES markout sd and the number of pilot fills per day
are not known yet [to be measured in Part B].

| ID | hypothesis (H1) | test statistic | sample needed | data | configs added to N |
|---|---|---|---|---|---|
| H-C2-0 | After removing the frozen intraday profile, market-order counts in 10 s windows are over-dispersed (Var/mean > 1), i.e. arrivals are not seasonal Poisson | daily Hardiman-Bouchaud n_hat (W = 100 s) and Var/mean of 10 s counts; one-sided t across days | 20+ days | tbbo | 0 if declared a diagnostic that selects nothing (lead decides) |
| H-C2-1 | A bivariate buy/sell exponential-sum Hawkes model (decays 0.1, 1, 10 s fixed; seasonal baseline) fitted on day d-1 gives higher log-likelihood per event on day d than the seasonal inhomogeneous Poisson | mean daily out-of-sample log-likelihood ratio per event; t across days (Newey-West, 5 lags) | 60+ evaluation days | tbbo | 1 |
| H-C2-2 | Passive fills are more adverse when the model's same-direction aggressive intensity at fill time is high: mean markout of fills in the top tercile of lambda_hat(t_fill-) is worse than in the bottom tercile, beyond a fixed EWMA-count benchmark | difference in mean markout (ticks) top minus bottom tercile, day-clustered SE; or regression of markout on standardised log lambda_hat plus the benchmark count, clustered by day | about 3,000 fills per tercile at sd = 1 tick (about 9,000 fills); more if sd is larger | tbbo or mbp-1 for trades and mid; pilot fills | 3 (horizons 1, 10, 60 s), 6 if two kernel families are kept |
| H-C2-3 | A Hawkes-driven queue-depletion fill model predicts the pilot's 10 s fill indicator better than the seasonal-Poisson queue model | out-of-sample Brier score difference, daily means, DM-type t across days | 10,000+ evaluated orders over 60+ days | mbo preferred (queue position); mbp-10 with approximation | 1 (3 if 1/10/60 s fill horizons are all tested) |
| H-C2-4 | The sign of the next trade is predicted by argmax lambda_hat better than "same as last trade" | accuracy difference per day, t across days | 20+ days | tbbo | 1 per target; low prior (section 9c evidence) |
| H-C2-5 | The mutually exciting up/down mid model (Bacry et al. 2013) fitted on day d-1 forecasts the mean 1 s and 10 s reversion of the mid after a passive fill better than zero reversion | mean squared forecast error difference, DM-type t across days | 60+ days, thousands of fills | mbp-1 / mbp-10 | 2 |

What each would decide: H-C2-1 and H-C2-0 only show that the model class carries information (a gate). H-C2-2 is
the one that could change trading: a quoting filter ("do not rest, or cancel, when the toxic-flow intensity is high")
would be a later, separately registered rule. H-C2-3 decides which fill model the program's passive-order backtests
should use; that is a simulator choice, so its configurations should be counted and frozen before any strategy is
tested on that simulator. If all six are run: 8 to 13 configurations added to N; without H-C2-4 (skip, section 12): 7 to 12; plus 1 for the kernel-family
choice made on the first month.

---
##### 12. Verdicts per method (use / maybe / skip for this program)

| method | verdict | reason |
|---|---|---|
| Homogeneous Poisson | use, as a null only | It is the benchmark every clustering claim and every fill model must beat; it is wrong as a description (over-dispersion). |
| Inhomogeneous (seasonal) Poisson | use | Mandatory baseline and deseasonaliser; without it Hawkes fits read seasonality and regime shifts as self-excitation (measured: true n = 0 fitted as 0.956). |
| Univariate Hawkes, exponential or sum-of-exponential kernel | use | Cheap (seconds per day on the laptop), exact O(N) likelihood, and its intensity is an EWMA event count with a principled decay; the building block for H-C2-1 to H-C2-3. |
| Univariate Hawkes, power-law kernel | maybe (descriptive only) | Fits E-mini data better (HBB 2013) but is the main source of biased branching ratios (FS 2015); not needed for second-scale fill and markout questions. |
| Multivariate Hawkes, low dimension (buy/sell market orders, up/down mid moves) | use | Directly models one-sided pressure and mid reversion around a passive fill; laptop-sized; tbbo or mbp-1 suffice. |
| Multivariate Hawkes, high dimension (limit orders, cancels by level; Large-style resiliency) | maybe | Descriptive value (refill speed after a trade on MES), but part of the excitation is sub-millisecond (0.3 ms for the fast, localized influences, BJM 2016), below this program's reaction time; needs mbo for clean cancel and queue data. |
| State-dependent Hawkes and ratio models (book imbalance, spread) | maybe | The only Hawkes-family variants with documented out-of-sample predictive gains (Toke-Yoshida, Sfendourakis-Toke), but on stock trade signs, without latency or costs; better treated as features inside the ML readers' pipeline. |
| MLE with the O(N) recursion | use | Standard, consistent, recovers parameters on synthetic data; multi-start required. |
| Time-rescaling goodness of fit (KS, Ljung-Box, excess dispersion) | use, as a gate | Cheap and standard, but measured here to pass a misspecified model, so it cannot be the only check. |
| Nonparametric kernels (Wiener-Hopf, INAR binning) | maybe | One-off on the first pilot month to choose the kernel family and see the time scales; INAR is a VAR on counts that fits the program's tools. tick's EM learner failed here; own code needed. |
| Nonparametric NPHC (integrated cumulants) | skip | Built for and tested at d = 10 to 100 (MemeTracker top 100 sites); this program has D <= 8. |
| Branching ratio as endogeneity or crash-warning signal | skip as a signal | Contested estimates (FS 2012 vs HBB 2013 vs FS 2015), no out-of-sample warning test found, no trading result. |
| Hawkes intensity forecasts (H-C2-1) | use, as a gate | Shows whether the model class carries day-ahead information on this contract before any trading test. |
| Hawkes-driven fill-probability model (H-C2-3) | maybe, promote to use if the pilot shows the Poisson fill model is miscalibrated | Fill models decide every passive-strategy backtest; no published validation against small resting orders on CME found. |
| Short-horizon direction from plain Hawkes intensities (H-C2-4) | skip | Out-of-sample evidence negative: plain Hawkes loses to "same as last" on more than 90 % of stock-days (Sfendourakis-Toke 2021); 50 % global accuracy (Toke-Yoshida 2020). |
| Adverse-selection conditioning of passive fills (H-C2-2) | use | The one trading-relevant test; it uses the pilot's own markouts; theory (Cartea-Jaimungal-Ricci) says ignoring short-term alpha gets a passive trader adversely selected. |
| Hawkes-driven market-making control models | skip for now | Evidence is in-model simulation only; belongs to the control reader; revisit only if H-C2-2 finds a toxic-flow effect. |
| Neural temporal point processes (EasyTPP, neural Hawkes) | skip | Needs GPU work, many configurations (all count in N), benchmark saturation ("all the best to-date models make poor predictions on time of future events"), and no cost-inclusive trading evidence. |

Overall: point processes are worth using here as measurement and simulation tools (fill model, toxic-flow
conditioning, honest baselines), not as a stand-alone source of alpha. I found no out-of-sample, cost-inclusive,
post-publication trading result for any Hawkes-based strategy in the sources read; the one direct predictive test
family (next-trade sign) is negative for plain Hawkes. That absence is a gap in what I found (10 of 60 searches used),
not proof that none exists.

---

##### References

- Arroyo, A., Cartea, A., Moreno-Pino, F., Zohren, S. (2023). Deep attentive survival analysis in limit order books:
  estimating fill probabilities with convolutional-transformers. arXiv:2306.05479. File `arroyo_etal_2023_fillsurv.pdf`.
- Achab, M., Bacry, E., Gaïffas, S., Mastromatteo, I., Muzy, J.-F. (2017). Uncovering causality from multivariate
  Hawkes integrated cumulants. ICML; arXiv:1607.06333. File `achab_etal_2017_nphc.pdf`.
- Abergel, F., Jedidi, A. (2013). A mathematical approach to order book modeling. arXiv:1010.5136. File
  `abergel_jedidi_2013.pdf` (fetched by mistake for a Toke paper; not used as evidence).
- Bacry, E., Bompaire, M., Gaïffas, S., Poulsen, S. (2017). Tick: a Python library for statistical learning, with a
  particular emphasis on time-dependent modelling. arXiv:1707.03003. File `bacry_etal_2017_tick.pdf`.
- Bacry, E., Delattre, S., Hoffmann, M., Muzy, J.-F. (2013). Modelling microstructure noise with mutually exciting
  point processes. Quantitative Finance 13(1); arXiv:1101.3422. File `bacry_delattre_hoffmann_muzy_2013.pdf`.
- Bacry, E., Jaisson, T., Muzy, J.-F. (2016). Estimation of slowly decreasing Hawkes kernels: application to high
  frequency order book modelling. Quantitative Finance; arXiv:1412.7096. File `arxiv_1412_7096.pdf`.
- Bacry, E., Mastromatteo, I., Muzy, J.-F. (2015). Hawkes processes in finance. Market Microstructure and Liquidity
  1(1); arXiv:1502.04592. File `bacry_mastromatteo_muzy_2015.pdf`.
- Bacry, E., Muzy, J.-F. (2016). First- and second-order statistics characterization of Hawkes processes and
  non-parametric estimation. IEEE Trans. Information Theory; arXiv:1401.0903. File `bacry_muzy_2016_nonparam.pdf`.
- Brown, E. N., Barbieri, R., Ventura, V., Kass, R. E., Frank, L. M. (2002). The time-rescaling theorem and its
  application to neural spike train data analysis. Neural Computation 14(2). File `brown_etal_2002_rescaling.pdf`
  (CMU copy).
- Cartea, A., Jaimungal, S., Ricci, J. (2014/2018). Buy low, sell high: a high frequency trading perspective (SIAM J.
  Financial Math. 2014); SIGEST reprint "Algorithmic trading, stochastic control, and mutually exciting processes",
  SIAM Review 60(3), 2018. File `cartea_jaimungal_ricci_2018_ora.pdf` (Oxford ORA copy; DOI printed in it
  10.1137/130911196).
- Databento documentation: MBO, MBP-10 and TBBO schema pages (fetched 2026-10-21). Files `databento_*_schema.html`.
- [quote removed: 20 words] arXiv:1201.3572. File `filimonov_sornette_2012.pdf`.
- Filimonov, V., Sornette, D. [quote removed: 18 words] Quantitative Finance 15(8); arXiv:1308.6756. File
  `filimonov_sornette_2015_apparent.pdf`.
- Hardiman, S. J., Bercot, N., Bouchaud, J.-P. (2013). Critical reflexivity in financial markets: a Hawkes process
  analysis. European Physical Journal B 86; arXiv:1302.1405. File `hardiman_bercot_bouchaud_2013.pdf`.
- Hardiman, S. J., Bouchaud, J.-P. (2014). Branching-ratio approximation for the self-exciting Hawkes process.
  Physical Review E 90; arXiv:1403.5227. File `hardiman_bouchaud_2014_branching.pdf`.
- Jain, K., Firoozye, N., Kochems, J., Treleaven, P. (2024). Limit order book simulations: a review. arXiv:2402.17359.
  File `arxiv_2402_17359.pdf`.
- Kirchner, M. (2017). An estimation procedure for the Hawkes process. Quantitative Finance; arXiv:1509.02017. File
  `kirchner_2017.pdf`.
- Lalor, L., Swishchuk, A. (2025). Event-based limit order book simulation under a neural Hawkes process: application
  in market-making. arXiv:2502.17417. File `lalor_swishchuk_2025.pdf`.
- [quote removed: 20 words] arXiv:1406.3967. File `lallouache_challet_2016.pdf`.
- [quote removed: 18 words] Not read (paywalled); cited through BMM (2015).
- Lokin, F., Yu, F. (2026, v2). Fill probabilities in a limit order book with state-dependent stochastic order flows.
  arXiv:2403.02572v2. File `lokin_yu_2026_fillprob.pdf` (authors Felix Lokin and Fenghui Yu per the PDF title page).
- Lu, X., Abergel, F. (2018). High-dimensional Hawkes processes for limit order books. Quantitative Finance 18(2),
  249-264. Not read (HAL bot check); [unverified].
- Martins, R., Hendricks, D. (2016). The statistical significance of multivariate Hawkes processes fitted to limit
  order book data. arXiv:1604.01824. File `arxiv_1604_01824_multivar_signif.pdf`.
- Morariu-Patrichi, M., Pakkanen, M. S. (2022). State-dependent Hawkes processes and their application to limit order
  book modelling. Quantitative Finance; arXiv:1809.08060. File `morariu_pakkanen_2022.pdf`.
- [quote removed: 23 words] arXiv:1003.3796. File `toke_2011_marketmaking.pdf`.
- Muni Toke, I., Yoshida, N. (2020). Marked point processes and intensity ratios for limit order book modeling.
  arXiv:2001.08442. File `toke_yoshida_2020.pdf`.
- [quote removed: 22 words] Not fetched [unverified].
- [quote removed: 19 words] Not fetched; recursion quoted via Martins-Hendricks and Lallouache-Challet.
- Rambaldi, M., Bacry, E., [quote removed: 19 words] arXiv:1602.07663. File `rambaldi_bacry_lillo_2017.pdf`.
- Rambaldi, M., Pennesi, P., Lillo, F. (2015). Modeling foreign exchange market activity around macroeconomic news: a
  Hawkes process approach. Physical Review E 91; arXiv:1405.6047. File `rambaldi_pennesi_lillo_2015.pdf`.
- Sfendourakis, E., Muni Toke, I. (2021). LOB modeling using Hawkes processes with a state-dependent factor.
  arXiv:2107.12872. File `sfendourakis_toke_2021.pdf`.
- Swishchuk, A. (2017). General compound Hawkes processes in limit order books. arXiv:1706.07459. File
  `arxiv_1706_07459.pdf` (fetched from a search hit; not used as evidence).
- Xue, S., et al. (2024). EasyTPP: towards open benchmarking temporal point processes. ICLR 2024; arXiv:2307.08097.
  File `arxiv_2307_08097.pdf`.
- Lambda, GPU cloud pricing page, https://lambda.ai/pricing, fetched 2026-10-21 09:31 UTC. File `lambda_pricing.html`.
- PyPI JSON metadata for tick, hawkeslib, hawkes, easy-tpp, fetched 2026-10-21. Files `pypi_*.json`.

---

##### Evidence table

All files under `reports/stage_e28_briefs/pages/C2_Hawkes/` (".txt" is the pdftotext or de-tagged text of the saved
PDF or HTML; quotes are from it, with pdftotext line breaks joined).

| claim | source | verbatim quote | saved file |
|---|---|---|---|
| Hawkes definition | BMM 2015, Def. 1 | [quote removed: 16 words] | bacry_mastromatteo_muzy_2015.pdf |
| Stationarity condition | BMM 2015, Prop. 1 | "(H) The matrix ||Φ|| = {||φij ||} [D, i,j=1] has spectral radius smaller than 1." | bacry_mastromatteo_muzy_2015.pdf |
| Power-law kernel stationarity | BMM 2015, eq. [quote removed: 24 words] | bacry_mastromatteo_muzy_2015.pdf |
| Exponential kernel gives Markov property | BMM 2015, Prop. 2 | "Then the couple (Nt , λt ) is a Markov process." | bacry_mastromatteo_muzy_2015.pdf |
| Galton-Watson mapping | BMM 2015, sec. 2.3.7 | "[quote removed: 25 words]" | bacry_mastromatteo_muzy_2015.pdf |
| n = endogenous fraction | BMM 2015, sec. 3.2 | [quote removed: 18 words] | bacry_mastromatteo_muzy_2015.pdf |
| Point-process log-likelihood | BMM 2015, App. C.1 | "The log-likelihood of a non-homogeneous, multi-dimensional Poisson defined as in Eq. (2) reads" | bacry_mastromatteo_muzy_2015.pdf |
| O(N) for exponential kernels | BMM 2015, App. C.1 | [quote removed: 32 words] | bacry_mastromatteo_muzy_2015.pdf |
| Ozaki recursion | Lallouache-Challet 2016 | [quote removed: 25 words] | lallouache_challet_2016.pdf |
| Multivariate O(N) disputed | Martins-Hendricks 2016 | "this advantage does not translate to the multivariate case" | arxiv_1604_01824_multivar_signif.pdf |
| EM weakness for slow kernels | BMM 2015, App. C.2 | [quote removed: 23 words] | bacry_mastromatteo_muzy_2015.pdf |
| Wiener-Hopf characterisation | BMM 2015, Thm. 2 | "Then the matrix function χ(t) = Φ(t) is the unique solution of the Wiener-Hopf system" | bacry_mastromatteo_muzy_2015.pdf |
| Moment estimator only 1-D | BMM 2015, sec. 3.2 | [quote removed: 17 words] | bacry_mastromatteo_muzy_2015.pdf |
| Large (2007) resiliency result | BMM 2015 summary of Large | [quote removed: 32 words] | bacry_mastromatteo_muzy_2015.pdf |
| Seasonality limits one kernel to about a day (BMM's reading: 'a whole day'; LC's own abstract: full days fit, longer periods do not) | BMM 2015 summary of Lallouache-Challet | [quote removed: 18 words] | bacry_mastromatteo_muzy_2015.pdf |
| Power-law kernel is a solid fact | BMM 2015, sec. 3.1 | [quote removed: 25 words] | bacry_mastromatteo_muzy_2015.pdf |
| E-mini kernel power law | Hardiman-Bercot-Bouchaud 2013 | [quote removed: 18 words] | hardiman_bercot_bouchaud_2013.pdf |
| E-mini critical | Hardiman-Bercot-Bouchaud 2013 | [quote removed: 18 words] | hardiman_bercot_bouchaud_2013.pdf |
| Power law via sums of exponentials | Hardiman-Bercot-Bouchaud 2013, fn. 1 | "[quote removed: 34 words]" (footnote; two-column layout interleaves it in the -layout .txt; verified with plain pdftotext, which reads "advan- tage") | hardiman_bercot_bouchaud_2013.pdf |
| Endogeneity rose 1998-2010 | Filimonov-Sornette 2012 | [quote removed: 21 words] | filimonov_sornette_2012.pdf |
| Spurious criticality from regime shifts | Filimonov-Sornette 2015 | [quote removed: 39 words] | filimonov_sornette_2015_apparent.pdf |
| Timestamp quality matters | Filimonov-Sornette 2015 | [quote removed: 23 words] | filimonov_sornette_2015_apparent.pdf |
| Moment estimator of n | Hardiman-Bouchaud 2014 | [quote removed: 19 words] | hardiman_bouchaud_2014_branching.pdf |
| Most fits not significant | Lallouache-Challet 2016 | [quote removed: 19 words] | lallouache_challet_2016.pdf |
| FX endogeneity about 0.8 | Lallouache-Challet 2016 | "endogeneity factor is high but sub-critical at about 0.8" | lallouache_challet_2016.pdf |
| Buy/sell cross terms null (FX) | Lallouache-Challet 2016 | [quote removed: 21 words] | lallouache_challet_2016.pdf |
| MLE fixes marginals not independence | Lallouache-Challet 2016 | [quote removed: 18 words] | lallouache_challet_2016.pdf |
| Time-rescaling theorem | Brown et al. 2002 | "Then the L ( u k ) ’s are a Poisson process with unit rate." (L = Lambda, mangled glyph; symbols restored: ’s, ∈, =, ∫, "fi" ligature) | brown_etal_2002_rescaling.pdf |
| KS bands | Brown et al. 2002 | "[quote removed: 20 words]" (the text file renders ± as §) | brown_etal_2002_rescaling.pdf |
| Signature-plot price model | Bacry et al. 2013 | [quote removed: 23 words] | bacry_delattre_hoffmann_muzy_2013.pdf |
| Excitation at 0.3 ms | Bacry-Jaisson-Muzy 2016 | [quote removed: 19 words] | arxiv_1412_7096.pdf |
| Market orders more exogenous | Bacry-Jaisson-Muzy 2016 | "market orders are more exogenous than limit and cancel orders" | arxiv_1412_7096.pdf |
| Pure Hawkes ignores book state | Bacry-Jaisson-Muzy 2016 | [quote removed: 21 words] | arxiv_1412_7096.pdf |
| Refill after market orders | Muni Toke 2011 | [quote removed: 23 words] | toke_2011_marketmaking.pdf |
| Volume and timing not independent | Rambaldi-Bacry-Lillo 2017 | [quote removed: 16 words] | rambaldi_bacry_lillo_2017.pdf |
| News-driven exogenous term | Rambaldi-Pennesi-Lillo 2015 | "the model is able to capture the increase of trading activity after the news" | rambaldi_pennesi_lillo_2015.pdf |
| State-dependent excitation | Morariu-Patrichi-Pakkanen 2022 | "excitation effects in the order flow are strongly state-dependent" | morariu_pakkanen_2022.pdf |
| More exponentials fit better | Martins-Hendricks 2016 | "a sum-of-three-exponentials yielding the best fit to the given set of coupled point processes" | arxiv_1604_01824_multivar_signif.pdf |
| Plain Hawkes loses to 'Last' | Sfendourakis-Muni Toke 2021 | [quote removed: 17 words] | sfendourakis_toke_2021.pdf |
| Hawkes sign+aggressiveness accuracy 50 % | Muni Toke-Yoshida 2020 | "an accuracy in the range [40%, 60%] for all stocks, with a 50% average" | toke_yoshida_2020.pdf |
| Prediction exercise ignores latency | Muni Toke-Yoshida 2020 | "The exercise is theoretical in the sense that we assume that these computations are instantaneous" | toke_yoshida_2020.pdf |
| Neural TPP benchmark saturating | EasyTPP 2024 | "all the best to-date models make poor predictions on time of future events" | arxiv_2307_08097.pdf |
| Adverse selection without short-term alpha | Cartea-Jaimungal-Ricci 2018 | [quote removed: 27 words] | cartea_jaimungal_ricci_2018_ora.pdf |
| Their P&L is simulated | Cartea-Jaimungal-Ricci 2018 | [quote removed: 19 words] | cartea_jaimungal_ricci_2018_ora.pdf |
| Fill-model bias for large queues | Lokin-Yu 2026 | "fill probabilities are slightly overestimated when the best-bid queue is large" (line break after "best-" in the text file) | lokin_yu_2026_fillprob.pdf |
| Deep survival fill model | Arroyo et al. 2023 | "Our method significantly outperforms those typically used in survival analysis literature." | arroyo_etal_2023_fillsurv.pdf |
| Hawkes beats Poisson on clustering | Jain et al. 2024 | "volatility clustering effect is observed in Hawkes Models" | arxiv_2402_17359.pdf |
| tick speed claim | Bacry et al. 2017 (tick) | [quote removed: 17 words] | bacry_etal_2017_tick.pdf |
| tick current release | PyPI | version 0.8.0.2, upload_time 2026-05-04T15:02:27, requires_python ">=3.11" (JSON fields) | pypi_tick.json |
| MBO keyed by order ID, queue position | Databento docs | [quote removed: 25 words] | databento_mbo_schema.html |
| MBP-10 event actions and depth | Databento docs | [quote removed: 17 words] | databento_mbp10_schema.html |
| TBBO trade aggressor side | Databento docs | "provides every trade event alongside the BBO immediately before the effect of each trade" | databento_tbbo_schema.html |
| Nanosecond event timestamp | Databento docs | "The matching-engine-received timestamp expressed as the number of nanoseconds since the UNIX epoch." | databento_mbo_schema.html |
| Cloud price, 1x A10 | Lambda pricing | "NVIDIA A10 24 GB 30 226 GiB 1.3 TiB SSD $1.29" | lambda_pricing.html |

Measured results (synthetic, this brief): `work/C2_Hawkes/C2_bench_results.json` (keys `hand`, `hb_estimator`,
`fill_prob`, `spurious`, `speed_python`, `speed_tick`, `speed_tick_py312_errors`), `C2_multi_results.json`,
`C2_examples.json`; logs `C2_bench.log`, `C2_bench_py311.log`.

---

##### Gaps, failures and route log

- arXiv API (export.arxiv.org/api) returned HTTP 429 after 7 queries at about 02:23 PDT (shared with other readers);
  switched to WebSearch for discovery. arxiv.org/pdf downloads kept working.
- HAL (hal.science) returned a bot-check page for Lu and Abergel (2018); file deleted, paper not read; claims from it
  are marked [unverified].
- epubs.siam.org returned 403 for Cartea-Jaimungal-Ricci; Scrapling not used on SIAM (publisher site, terms not
  checked); the Oxford ORA copy was used instead.
- Large (2007) is paywalled; no author copy found in two searches; its content is cited only through BMM (2015).
- Ogata (1978) and Ozaki (1979) not fetched; the recursion is quoted from secondary sources.
- tick 0.8.x learners fail on this machine (details in section 10). Not debugged; any use of tick needs a fix or an
  older Python with an old tick build, which is not available as Linux wheels.
- numba is not installed in the project environment; compiled-loop speed-ups are [unverified].
- MES event counts per day, markout standard deviations and pilot fills per day are unknown until Part B; all sample
  sizes above are conditional on assumed values.
- No out-of-sample, cost-inclusive trading result with a Hawkes model was found in 10 searches; this is a gap in the
  search, not evidence of absence.
- WebSearch calls used: 10 of 60. No budget notice was received.
- One fetch mislabelled at first (arXiv 1010.5136 is Abergel-Jedidi, not Muni Toke); renamed and logged.

##### Corrections after review (Stage E.28, MathReviewer G2)

- MG2-01: Lallouache-Challet attribution rewritten (a whole day fits with two or three exponentials, not two consecutive days; limit attributed to intraday non-stationarity); evidence-table label changed to match.
- MG2-02: Hardiman-Bouchaud eq. (4) now stated as Lambda / (1 - n)^2 with the Fano limit following after dividing by Lambda.
- MG2-03: BJM 0.3 ms restated as the fast, localized kind of influence, no share claimed (section 3 text and the verdict-table row).
- MG2-04: configuration count corrected to 8 to 13 if all six run, 7 to 12 without H-C2-4.
- MG2-05: Python 3.13 and tick 0.8.0.1 failures marked [unverified: not logged]; only 3.11 and 3.12 with 0.8.0.2 stated as logged.
- MG2-06: index range [D, i,j=1] bracketed in both Proposition 1 quotes.
- MG2-07: declared symbol and ligature restorations added at the BDHM eqs. (6)-(7), Brown theorem, KS-band and time-rescaling table quotes.
- MG2-08: BMM eq. (8) described as omitting the mu term instead of "written with mu = 0".
- MG2-09: multivariate-recursion qualifier replaced (distinct decays keep D^2 accumulators, still linear in N).
- MG2-10: simulation description corrected (rate drawn afresh from {0.3, 3.0} per 300 s segment).
- MG2-11: intraday-profile and many-events-per-message claims marked as background, reader's knowledge.
- MG2-12: "right (0.80)" replaced by "within 0.01 of the truth (exact finite-window values 0.795 and 0.800)".
- MG2-13: NPHC reason corrected to tested at d = 10 to 100; verdict "skip" unchanged.
- MG2-14: Toke-Yoshida line reference changed to 943-951.


### 2.3 Limit-order-book models and the mathematics of fill probability

Source file: reports/stage_e28_briefs/C2_LOB.md.

#### E.28 methods brief, deep dive C2: limit-order-book models and the mathematics of fill probability

Worker: C2_LOB (Opus 5.5, Stage E.28 reader). Started 2026-10-21 02:21 PDT. Written section by section.
Pages: reports/stage_e28_briefs/pages/C2_LOB/ (log.tsv lists URL, UTC and PDT fetch time, method, sha256).
Scripts: reports/stage_e28_briefs/work/C2_LOB/ (C2_LOB_cst_cdl.py and the other C2_LOB_*.py files compute
every worked example below; run them with the project venv python, `-I`).

No market data was read. No rule is tested here. Trial-count figures are what each hypothesis WOULD add to N if the
lead chose to register it; whether a descriptive calibration test counts toward N is the lead's decision, not this
brief's.

##### 0. Notation and the pilot quantities used throughout

- Tick size delta. For MES the tick is 0.25 index points and one point is $5, so one tick is $1.25 per contract
  (contract specification; not re-fetched for this brief, other workers hold the CME pages).
- Best bid price B, best ask price A, spread S = (A - B)/delta in ticks, mid M = (A + B)/2.
- q_b, q_a: displayed size (contracts) at the best bid and ask. With mbo data, the queue is a list of individual
  orders in time priority; with mbp-10 it is only the aggregate size at each of 10 levels.
- A "1-lot passive order" in the pilot is a virtual buy at B (or sell at A), joined at the back of the queue at
  time t0. Its outcomes: filled or not within horizon H; time to fill tau; markout after fill at h = 1, 10, 60 s,
  defined for a buy as m_h = M(t_fill + h) - B (in ticks; a sell is the mirror image). A negative mean markout is
  adverse selection.
- Back-of-queue position: Q_ahead(t) = number of contracts ahead of the virtual order. FIFO fill condition
  (CME FIFO products, section 9): the order fills when Q_ahead reaches 0 and a further aggressive sell trades at B.
- Poisson rate notation follows each paper. "Event" means a limit-order arrival, a cancellation or a market order.

The single most important data fact for every method below: models that need the queue AHEAD of a specific order
(fill probability, queue value, survival models) need either mbo data (order-by-order, so cancellations ahead of us
are observed) or an assumption about where cancellations happen inside an aggregated mbp-10 level. Section 11
lists the formulas and which schema identifies each.

---

##### 1. Cont, Stoikov and Talreja (2010): birth-death queue model and Laplace-transform probabilities

Source: [quote removed: 16 words] 58(3), 549-563. Full text: author preprint saved as `cst_2010_try1.pdf` / `.txt` (21 pages).

###### 1.1 Core idea
Treat each price level of the book as a queue. Limit orders arrive as Poisson processes (births), market orders and
cancellations remove orders (deaths). Because all events are independent Poisson streams, the best-bid and best-ask
queues evolve, until the mid-price first moves, as two independent birth-death processes. Questions such as "will
the next mid move be up?" and "will my order at the bid fill before the mid moves?" become first-passage problems
for birth-death processes, which have closed-form Laplace transforms (continued fractions). Numerical inversion of
those transforms gives the probabilities without simulation.

###### 1.2 Equations (with every term)
Assumptions (paper section 2, quoted in the evidence table): unit order size (the size unit is the average limit
order size S_l); for i >= 1 ticks from the opposite best quote,
- limit buy (sell) orders arrive at rate lambda(i);
- market buy (sell) orders arrive at rate mu;
- each resting order at distance i is cancelled at rate theta(i), so a level holding x orders loses orders to
  cancellation at total rate theta(i) * x;
- all these streams are mutually independent.
The paper suggests lambda(i) = k / i^alpha (power law). The book state X(t) is then a continuous-time Markov chain
(Proposition 1: ergodic, has a stationary distribution).

Estimators (paper section 3.2), sample length T in minutes:
- lambda_hat(i) = N_l(i) / T, where N_l(i) is the count of size increases at distance i (i <= 5), then fit
  k, alpha by least squares: min over (k, alpha) of sum_{i=1..5} (lambda_hat(i) - k / i^alpha)^2.
- mu_hat = N_m * S_m / (T * S_l), N_m = number of market orders, S_m their average size.
- theta_hat(i) = N_c(i) * S_c / (T * Q_i * S_l) for i <= 5 (theta_hat(i) = theta_hat(5) beyond), where N_c(i) is
  the count of size decreases at distance i not caused by trades, S_c the average cancel size, and Q_i the average
  queue size at distance i in units of S_l.
For Sky Perfect Communications (Tokyo SE) Table 2 gives lambda_hat(1..5) = 1.85, 1.51, 1.09, 0.88, 0.77;
theta_hat(1..5) = 0.71, 0.81, 0.68, 0.56, 0.47; mu_hat = 0.94; k = 1.92; alpha = 0.52 (per minute, sizes in units
of S_l).

First-passage machinery (paper section 4.1):
- Two-sided Laplace transform of a random variable X: f_hat(s) = E[exp(-s X)]. For independent X, Y,
  f_hat_{X+Y}(s) = f_hat_X(s) * f_hat_Y(s) (paper eq. 3).
- For a birth-death process with birth rate lambda and death rate mu_i in state i, let sigma_b be the first-passage
  time from state b to 0. It is a sum of independent one-step-down passage times,
  sigma_b = sigma_{b,b-1} + ... + sigma_{1,0}, so f_hat_b(s) = prod_{i=1..b} f_hat_{i,i-1}(s) (eq. 5), with
  f_hat_{i,i-1}(s) = -(1/lambda) * Phi_{k=i..inf} [ -lambda*mu_k / (lambda + mu_k + s) ] (eq. 6, from Abate and
  Whitt 1999 eq. 4.9). Phi denotes a continued fraction: Phi_{n} a_n/b_n = a_1/(b_1 + a_2/(b_2 + ...)).
- In the book model at spread S, the queues have birth rate lambda(S) and death rate mu + i*theta(S) in state i
  (Lemma 2), giving f_hat_{j,S}(s) in eq. (9).

Result A, probability that the next mid move is UP (Proposition 3). With a orders at the ask, b at the bid, spread
S, and Lambda_S = sum_{i=1..S-1} lambda(i) (the rate at which some order arrives inside the spread),
P[mid up first] is the inverse Laplace transform evaluated at 0 of eq. (10); for S = 1 it reduces to
  F_hat_{a,b,1}(s) = (1/s) * f_hat_{a,1}(s) * f_hat_{b,1}(-s)            (eq. 11)
Derivation summary: for S = 1, the mid moves when either queue first hits 0, so the probability is
P[sigma_A < sigma_B] = P[sigma_A - sigma_B < 0]; the transform of sigma_A - sigma_B is f_hat_a(s) f_hat_b(-s) by
independence, and dividing by s turns a density transform into a CDF transform, evaluated at 0.

Result B, probability that an order placed at the bid fills before the mid moves (Proposition 5, "given the order is
not cancelled"). The order's own waiting time zeta_B is the time for the b orders counted at the bid (the last of
which is ours, and never cancels) to be removed; it is a sum of independent exponentials with rates
mu + theta(S)(i-1), i = 1..b, so
  g_hat_{b,S}(s) = prod_{i=1..b} (mu + theta(S)(i-1)) / (mu + theta(S)(i-1) + s)      (eq. 14)
and, for S = 1,
  F_hat_{a,b,1}(s) = (1/s) * g_hat_{b,1}(s) * f_hat_{a,1}(-s)            (eq. 16)
inverted at 0 gives P[zeta_B < sigma_A].

Result C, "making the spread" (Proposition 6): probability that a bid and an ask order both fill before the mid
moves, h_{a,b} + h_{b,a}, eq. (18)-(21), involving Poisson probabilities and a matrix exponential. Table 5 shows it
is not monotone in b for fixed a.

###### 1.3 Data needed; is one CME contract's Databento data for 4-12 months enough?
- Estimation needs, per level, counts of size increases, decreases not caused by trades, and trades: mbp-10 is
  enough (the paper itself used 5-level Tokyo data, and it says it could NOT validate Result B empirically because
  "our data set does not allow us to track specific orders").
- Validating Result B (fill before move) needs order tracking: mbo, or a virtual order on mbp-10 under an assumed
  cancellation-position rule. tbbo (top of book at each trade) is not enough for cancellations.
- Volume: the parameters are a handful of rates; even one week of a liquid future gives many thousands of events per
  level. 4 months is ample for estimation; 4-12 months matters only for regime splits.

###### 1.4 What it estimates or decides
Conditional probabilities of the next mid move, of fill before move, and of round-trip capture, as functions of
(q_a, q_b, S). It can decide: join the queue or not; choose bid versus ask; it does NOT model adverse selection
after the fill (the model has no information content in order flow; every move is mechanical depletion).

###### 1.5 Worked example (computed; script C2_LOB_cst_cdl.py, C2_LOB_cst_big.py)
I solved the S = 1 problems exactly as absorbing Markov chains (queues truncated at 80-120 units) instead of
inverting Laplace transforms, using the paper's Table 2 rates lambda(1) = 1.85, mu = 0.94, theta(1) = 0.71.
- Mid-up probability, (bid b, ask a): (b=2, a=1) 0.665 vs the paper's Laplace value 0.664; (3,1) 0.741 vs 0.741;
  (5,1) 0.812 vs 0.812; (1,2) 0.335 vs 0.336; (1,5) 0.188 vs 0.188. Result A reproduces to three decimals.
- Fill-before-move (Result B): my exact solve under the stated assumptions gives (b=1, a=1) 0.503 vs the paper's
  0.497; (1,5) 0.882 vs 0.776; (3,1) 0.291 vs 0.206; (5,5) 0.607 vs 0.393. I could NOT reproduce Table 4. I tried
  three readings (our order behind b others; no cancellations ahead; our own cancellation counted as failure); none
  matches (script C2_LOB_cst_variants*.py). Either Table 4 used other parameters or the model differs from the text
  in a way I could not find. Consequence for a pilot: re-derive Result B from the model and validate it on the
  pilot's own fills; do not copy Table 4.
- Illustration of queue length (my exact solve, same rates; rows b = units at the bid including ours, columns
  a = 1, 5, 10, 20 at the ask): b = 1: 0.50, 0.88, 0.95, 0.98; b = 5: 0.22, 0.61, 0.77, 0.89; b = 20: 0.11, 0.34,
  0.49, 0.65. Joining the back of a long queue opposite a short one gives a low chance of filling before the price
  moves.
- Arithmetic of the bad case. Suppose the order fills only because the bid queue is exhausted by sell market
  orders. Before: bid B, ask B + 1 tick, mid B + 0.5. After depletion the bid is B - 1 tick and (one-tick spread) the
  ask is B, mid B - 0.5. A buy filled at B shows an immediate markout of (B - 0.5) - B = -0.5 tick = -$0.625 on one
  MES contract, before fees. In the CST model this is the "fill then move" path; Result B counts only fills that
  happen before the move.

###### 1.6 Testable, pre-registerable hypothesis from the pilot
- H1 (calibration): "[quote removed: 31 words]"
- Statistic: Brier score difference D = mean((y - p_CST)^2) - mean((y - p_bar)^2), y = 1 if filled before the mid
  moves; one-sided test of D < 0 with a block bootstrap by day; plus a calibration slope (logistic regression of y on
  logit p_CST; slope 1, intercept 0 is perfect).
- Sample: to estimate a probability near 0.3 within +/-0.02 at 95%, n = 1.96^2 * 0.3 * 0.7 / 0.02^2 = 2,017
  roughly independent placements; placing one virtual order every 5 minutes for 23 hours on 80 trading days gives
  80 * 276 = 22,080 placements, enough even after heavy dependence (effective n / 10).
- Configurations added to N: 1 (one fixed model, one fixed rate-estimation window). Adding the S > 1 variants or
  re-estimation frequencies multiplies it.

###### 1.7 Compute
Rate estimation is counting; Laplace inversion or the absorbing-chain solve takes well under a second per state on
the laptop (one 6,400-state sparse solve took 0.68 s wall time including Python start-up, in Python/SciPy). No GPU, no cloud.

###### 1.8 Evidence on retail scale and latency
- The paper is in-sample on one Tokyo stock and validates only Result A against empirical frequencies (Table 3); it
  states that fill-before-move probabilities "are not obtainable" from its data. No cost-inclusive or
  out-of-sample trading result.
- Its own discussion of making the spread is a probability, not a P&L; the model has no adverse-selection channel,
  so it cannot say whether a fill is profitable. Lehalle and Mounjid (section 12) show why that omission matters.
- No evidence found on futures or at retail latency.

---

##### 2. Cont and de Larrard (2013): Markovian limit order market (level-1 queue model)

Source: Cont, R., [quote removed: 19 words] Full text: arXiv 1104.4596, saved as `cont_delarrard_2013_markovian.pdf/.txt`.

###### 2.1 Core idea
Keep only the best bid and best ask queues (level 1), assume a one-tick spread, and let each queue be a
birth-death process (limit orders at rate lambda, market orders plus cancellations at rate mu + theta). When one
queue empties, the price moves one tick and both queues restart from a random draw (from distribution f after an
up-move, f~ after a down-move), which stands for the depth that was sitting behind. The price becomes a
semi-Markov process whose jump direction and timing depend on queue sizes. Volatility at coarse scales follows from
order-flow rates and depth.

###### 2.2 Equations
- Duration until the next price change, starting from ask a and bid b (Proposition 1, eq. 3-4):
  P[tau > t | q_a = a, q_b = b] = ((mu + theta)/lambda)^((a+b)/2) * psi_{a}(t) * psi_{b}(t),
  psi_n(t) = integral from t to infinity of (n/u) * I_n(2 u sqrt(lambda (theta + mu))) * exp(-u (lambda + theta + mu)) du,
  where I_n is the modified Bessel function of the first kind. Derivation: each queue is a birth-death walk; the
  Laplace transform of its hitting time of 0 from x is L(s, x) = [((lambda+mu+theta+s) - sqrt((lambda+mu+theta+s)^2
  - 4 lambda (mu+theta))) / (2 lambda)]^x (root below 1 of the quadratic from the one-step recursion); the two queues
  are independent until tau, so the survival functions multiply.
- Tail: if lambda < mu + theta, P[tau > t] ~ x y (lambda + mu + theta)^2 / (lambda^2 (mu + theta - lambda)^2 4 t^2)
  (eq. 5) (as printed; eq. (5) is not consistent with (3)-(4): for lambda < mu + theta the tail is exponential with
  rate (sqrt(mu+theta) - sqrt(lambda))^2, only 0.02 per unit time for the paper's 12 vs 13 example, which is why
  Figure 3 looks like a power law over its plotted range; the mean duration is finite. Not used by any pilot
  quantity); if balanced, lambda = mu + theta, P[tau > t] ~ x y / (pi lambda t) (eq. 6), infinite mean duration.
- Probability the next move is UP, balanced case (Proposition 2, eq. 7), bid n, ask p:
  phi(n, p) = (1/pi) integral_0^pi (2 - cos t - sqrt((2 - cos t)^2 - 1))^p * sin(n t) cos(t/2) / sin(t/2) dt.
  Derivation: in the balanced case the pair (q_b, q_a) is a symmetric simple random walk on the quadrant observed at
  Poisson times; phi is the discrete harmonic function with phi(0, p) = 0 and phi(n, 0) = 1 (discrete Dirichlet
  problem, eq. 8, solved via Lawler and Limic). It does not depend on the rates at all.
- Continuum approximation (my derivation, not in the paper): for large queues the walk is close to a planar
  Brownian motion with independent equal-variance coordinates; the harmonic function on the quadrant that is 1 on
  the q_a = 0 axis and 0 on the q_b = 0 axis is linear in the polar angle, giving
  phi(n, p) ~ (2/pi) * arctan(n / p).
- Volatility (Theorem 1, eq. 13): at time scales much longer than tau_0 = 1/lambda, the price diffuses with
  sigma = delta * sqrt(n * pi * lambda / D(f)), where n solves n ln n * tau_0 = tau_2 (the number of events over
  the horizon tau_2) and D(f) is a depth measure of the queues after a price change (paper eq. 9).

###### 2.3 Data; enough?
Level-1 queue sizes and event counts: tbbo is not enough for cancellations, mbp-1 or mbp-10 is enough (mbp-10
also gives the depth behind the best quote, which the paper's f distribution needs). 4 months of one contract is
ample for lambda, mu + theta and f. Order tracking (mbo) is not needed for the price-move results.

###### 2.4 What it estimates or decides
Next-move direction and the waiting time to the next move from (q_b, q_a); a volatility estimate from order-flow
rates. For a passive order it gives the hazard of the queue being depleted, which is the adverse-selection event of
section 1.5.

###### 2.5 Worked example (computed; C2_LOB_cst_cdl.py)
- eq. 7 versus the arctan approximation: phi(2, 1) = 0.6977 vs 0.7048; phi(5, 2) = 0.7560 vs 0.7578;
  phi(3, 10) = 0.1860 vs 0.1855; phi(300, 100) = 0.7952 vs 0.7952; phi(50, 450) = 0.0704 vs 0.0704.
  The arctan form is exact to 4 decimals at the queue sizes an index future shows, so a pilot can use it directly.
- Hypothetical MES-like case (illustrative numbers, NOT measured; the pilot will measure them): bid 300 lots,
  ask 100 lots, in units of one lot. phi(300, 100) = (2/pi) arctan(3) = 0.6366 * 1.2490 = 0.795. The chance that
  the bid side is depleted first is 0.205. A buy joined at the back of that 300-lot bid fills for sure on that path
  and then, by the arithmetic of 1.5, marks out at about -0.5 tick = -$0.625 immediately after.
- Paper's own numerical example: lambda = 12, mu + theta = 13 (the source gives no time unit), q_a = 4, q_b = 5,
  Pareto tail of the duration decaying as t^-2 as printed in eq. (5) (Figure 3; see the flag after eq. 5 in 2.2).

###### 2.6 Testable hypothesis
- H2 (direction): "[quote removed: 29 words]"
- Statistic: Brier score and its block-bootstrap CI by day; calibration regression. Sample: every mid change is an
  observation; a liquid index future gives far more than 10,000 per month, so power is not a problem; dependence is
  handled by the day blocks.
- N: 1 (no free parameter). This is a descriptive check of a necessary condition (queue imbalance is informative),
  not a trading rule; the lead decides whether it counts.

###### 2.7 Compute
Quadrature of eq. 7 or arctan per event; trivial on the laptop.

###### 2.8 Evidence at retail scale
- Empirical support in the paper is a visual comparison for Citigroup on one day (26 June 2008); the paper reports
  lambda slightly below mu + theta for Citigroup, GE and GM ("the difference is small"). In-sample, equities, no
  costs, no trading test.
- The model's prediction is about price moves, not about profit: knowing that the price moves up with probability
  0.8 is worth nothing to a passive trader who cannot get filled ahead of the queue (section 6) and nothing to an
  aggressive trader who pays the spread (section 4.8).

---

##### 3. Huang, Lehalle and Rosenbaum (2015): the queue-reactive (QR) model, and later extensions

Source: Huang, W., Lehalle, C.-A., [quote removed: 20 words] Full text: arXiv
1312.0563v2, saved as `huang_lehalle_rosenbaum_2015_qr.pdf/.txt`.

###### 3.1 Core idea
Same queueing view as CST, but the arrival intensities are no longer constants or simple power laws: each event
type's intensity at queue i is an arbitrary function of that queue's current size ("queue-reactive"). The functions
are estimated non-parametrically from data, one value per queue size. The model runs inside periods where a
reference price p_ref is constant; when p_ref moves, queues shift and, with probability theta_reinit, the whole
book is redrawn from its stationary distribution (exogenous information). The result is a realistic market
simulator for large-tick assets, used for execution-probability and transaction-cost analysis.

###### 3.2 Equations
- State: q = (q_{-K}, ..., q_{-1}, q_1, ..., q_K), queue sizes at K levels each side of p_ref (K = 3 in the paper),
  measured in units of AES_i, the average event size at level i (paper section 2).
- Model I (independent queues, paper section 2.3.1): at queue i with size n, limit orders arrive at intensity
  lambda^L_i(n), cancellations at lambda^C_i(n), market orders at lambda^M_i(n); births f_i(q) = lambda^L_i(q_i),
  deaths g_i(q) = lambda^C_i(q_i) + lambda^M_i(q_i). Each queue is a birth-death process with state-dependent rates.
- Estimator (paper section 2.3.2, maximum likelihood for a piecewise-constant intensity): for every event omega at
  queue i, record the waiting time Delta t_i(omega) since the previous event at that queue, its type T_i(omega) in
  {E+ insertion, E- cancellation, E^t trade} and the queue size q_i(omega) before it. Then
  Lambda_hat_i(n) = [ mean(Delta t_i(omega) | q_i(omega) = n) ]^(-1)        (total event rate at size n)
  lambda_hat^L_i(n) = Lambda_hat_i(n) * #{T_i = E+, q_i = n} / #{q_i = n}
  lambda_hat^C_i(n) = Lambda_hat_i(n) * #{T_i = E-, q_i = n} / #{q_i = n}
  lambda_hat^M_i(n) = Lambda_hat_i(n) * #{T_i = E^t, q_i = n} / #{q_i = n}.
  Derivation summary: with exponential waiting times at a constant total rate Lambda in state n, the MLE of Lambda
  is 1 / mean waiting time, and the MLE of each type's share is its empirical frequency.
- Models IIa/IIb: intensities at level 2 also depend on whether level 1 is empty; bid-ask dependence.
- Model III (QR proper, section 3.1): p_ref moves by one tick with probability theta when the mid moves and the
  best queue is empty; with probability theta_reinit the book is redrawn from its invariant distribution.
  theta and theta_reinit are calibrated to the 10-minute volatility and the mean-reversion ratio
  eta = N_c / (2 N_a) (continuations over twice alternations). France Telecom values used later: theta = 0.7,
  theta_reinit = 0.85.
- Fill probability (section 2.5): a buy order of size n0 joined at Q_{-1} fills only after all orders placed before
  it are executed or cancelled. Because the aggregate data do not identify which order cancels, the paper adds
  Assumption 3 (every resting order other than ours is equally likely to be the one cancelled) and Assumption 4
  (the cancellation intensity hitting the others is lambda^C_1(q_{-1}) * (q_{-1} - n0)/q_{-1}), then computes the
  fill-before-move probability by Monte Carlo.

###### 3.3 Data; enough?
- Intensity estimation needs every change of each queue with its type: mbp-10 identifies size increases, decreases
  and trades per level (trades flagged by the trade messages), so mbp-10 is enough for Model I/II/III. mbo is better
  because it also tells which order cancelled, removing the need for Assumptions 3-4 (the paper says this directly:
  [quote removed: 18 words]
- Volume: one value per (level, queue size in AES, event type); with queues in the hundreds of AES units on an index
  future, many queue-size bins will be sparse at the tails; 4 months of one contract gives plenty of events near the
  modal queue sizes. Extensions calibrate on comparable samples: Bodor and Carlier (2025) used Bund futures over
  three months (March to June 2022).

###### 3.4 What it estimates or decides
A simulator, not a forecast. It estimates the fill probability and time-to-fill of a hypothetical order at any queue
position, the distribution of the mechanical price path, and pre-trade cost of a placement policy. It decides
placement (join, wait, cancel) only through simulation.

###### 3.5 Worked example (estimator arithmetic; hypothetical counts, C2_LOB_examples2.py)
Suppose at the best bid, among events that occurred when the queue held n = 5 AES, there were 2,000 events with
mean waiting time 0.25 s, of which 900 insertions, 700 cancellations and 400 trades. Then
Lambda_hat(5) = 1/0.25 = 4.00 per s; lambda^L = 4 * 900/2000 = 1.80; lambda^C = 4 * 700/2000 = 1.40;
lambda^M = 4 * 400/2000 = 0.80 per s. If our 1-unit order sits in a queue of 10 units, Assumption 4 applies the
cancellation intensity 1.40 * (10 - 1)/10 = 1.26 per s to the 9 others. The paper notes that orders with lower
priority are in fact more likely to be cancelled (Gareche et al. 2013), so this uniform assumption overstates the
cancellations ahead of us and "execution probabilities might be slightly overestimated".

###### 3.6 Testable hypothesis
- H3 (simulator fidelity for fills): "[quote removed: 43 words]"
- Statistic: for each queue-size bucket, the difference between simulated and observed fill rates; a chi-square
  goodness-of-fit over buckets, plus the Brier score of the simulated probability per placement versus the Poisson
  model. HLR's own Figure 9 says the Poisson model "clearly overestimates" execution probabilities; the pilot can
  test whether that holds on a CME future.
- Sample: same placements as H1 (about 22,000 over 80 days); simulation draws per placement (for example 1,000) are
  cheap.
- N: 1 per frozen model variant (Model I only). Each extension (Hawkes term, order sizes, deep QR) adds 1.

###### 3.7 Compute
Model I estimation is counting (seconds on the laptop for months of data once the events are extracted). Monte
Carlo of fill probabilities: about 10^3 paths per placement times 2 x 10^4 placements is 2 x 10^7 short paths;
vectorized NumPy on the laptop, minutes to an hour. The deep extension (MDQR, Bodor and Carlier 2025) trains a
neural network with early stopping ("Training termination after 10 consecutive epochs without improvement"); a
network of that kind on 3 months of one futures contract fits on the RTX 3050 (4 GB) in my judgment, but the paper
does not report hardware or training time, so this is [unverified].

###### 3.8 Extensions (each read in full text, abstracts quoted in the evidence table)
- Wu, Rambaldi, Muzy and Bacry (2019), queue-reactive Hawkes models (arXiv 1901.08938): add self-exciting Hawkes
  terms to QR intensities; on Eurex Bund and DAX level-1 data "the Hawkes term dramatically improves the pure
  Queue-Reactive model" for inter-event times and queue distributions. Relevant because CME futures order flow is
  bursty; a QR fitted on MES without Hawkes terms will likely misstate short-horizon fill probabilities.
- Bodor and Carlier (2024), order sizes (arXiv 2405.18594): intensities and order SIZES both depend on book state;
  on German bond futures the extended model "significantly improves the description of order flow properties".
- Bodor and Carlier (2025), Multidimensional Deep QR (arXiv 2501.08822): neural intensities with cross-queue
  dependence; Bund futures, 3 months.
- Sfendourakis (2025), multi-dimensional QR with a hidden efficient price (arXiv 2506.11843): MLE procedure and a
  liquidation backtest.

###### 3.9 Evidence on retail scale
- All QR papers are simulators judged on stylized facts (queue distributions, volatility, inter-event times), not on
  trading P&L. HLR report a "maximal mechanical volatility" of 5 bps against 14 bps empirical for France Telecom:
  the pure order-book model cannot generate the observed volatility without exogenous resets.
- No paper found that shows a QR-derived passive strategy profitable after costs out of sample, at any latency.
- The models are aimed at execution cost analysis for a broker (Kepler Cheuvreux, CFM and BNP Paribas
  affiliations), which is a different use from a retail prop account seeking positive expected value.

---

##### 4. Queue imbalance as a one-tick-ahead predictor (Gould and Bonart 2016)

Source: Gould, M. D., Bonart, J. (2016), [quote removed: 16 words] 2(2), 1650006. Full text: arXiv 1512.03492, saved as
`gould_bonart_2016_qi.pdf/.txt`.

###### 4.1 Core idea
The relative size of the best bid and best ask queues predicts the direction of the next mid-price move. Fit a
logistic regression of "next move is up" on the imbalance. It works far better for large-tick stocks (thick queues,
one-tick spread), which is the regime of MES and most CME index futures.

###### 4.2 Equations
- Queue imbalance (eq. 7): I(t) = (n_b(t) - n_a(t)) / (n_b(t) + n_a(t)), in [-1, 1]; n_b, n_a are the volumes at
  the best bid and ask.
- Target: y_i = 1 if the i-th mid change is up, 0 if down (eq. 9); I_i is I sampled at a uniformly random time
  between the (i-1)-th and i-th mid change (eq. 10).
- Model: y_hat(I) = P(y = 1 | I) = 1 / (1 + exp(-(x0 + x1 I))), fit by maximum likelihood (section 5.3).
- Evaluation: area under the ROC curve (AUC) for binary prediction, and mean squared residual for probabilistic
  prediction, against a null model y_hat = 0.5 whose mean squared residual "is exactly 1/4".
- Link to sections 1-2: in the Cont-de Larrard balanced model P(up) = phi(n_b, n_a) ~ (2/pi) arctan(n_b/n_a), which
  is a deterministic function of I because n_b/n_a = (1 + I)/(1 - I). The logistic fit is a flexible empirical
  version of the same curve.

###### 4.3 Data; enough?
Best-level sizes at every mid change: tbbo gives the BBO at trades only (not between trades), so it misses
quote-driven mid changes; mbp-1 or mbp-10 is enough; mbo is more than needed. The paper used 252 days x 100 random
mid changes per day = 25,200 points per stock (80/20 split). One CME index future has far more mid changes per day,
so 4 months is plenty.

###### 4.4 What it estimates or decides
The probability that the next mid move is up. For a passive 1-lot it decides WHEN to quote: post a bid only when the
imbalance favours the bid (the price is likely to move away up, which also means the bid is less likely to fill),
or avoid posting a bid when the imbalance is strongly negative (the bid queue is about to be depleted, i.e. the
adverse-selection path of section 1.5).

###### 4.5 Worked example (C2_LOB_examples2.py), using the paper's Table 2 estimates
- MSFT (large tick): x0 = 0.01, x1 = 2.49. At I = 0.5: p = 1/(1 + e^-(0.01 + 1.245)) = 1/(1 + e^-1.255) = 0.778;
  at I = 0.9: 0.905; at I = 0: 0.502.
- GOOG (small tick): x0 = 0.03, x1 = 0.54. At I = 0.5: 0.574; at I = 0.9: 0.626.
- Out-of-sample AUC (Table 4): 0.75 to 0.81 for the five large-tick stocks, 0.58 to 0.64 for small-tick stocks.
- Power: under the null (AUC = 0.5) with n1 = n2 = 5,000 up and down moves, the standard error of AUC is about
  sqrt((n1 + n2 + 1)/(12 n1 n2)) = 0.0058, so an AUC of 0.52 is already 3.4 standard errors from 0.5.

###### 4.6 Testable hypothesis
- H4 (necessary condition, not a strategy): "[quote removed: 21 words]", AND the trading-relevant version:
  H4b: "[quote removed: 33 words]" Statistic: difference of mean markouts (ticks),
  Newey-West t across days (the program's usual t > 3.0 bar). Sample: markouts exist only for filled orders; at
  a guessed 30% fill rate, 22,000 placements give about 6,600 fills split across the two arms.
- N: H4 adds 1 (no free parameter after the logistic fit); H4b adds 1 per threshold c (pre-register one value).

###### 4.7 Compute
Logistic regression on 10^5 to 10^6 points: seconds on the laptop.

###### 4.8 Evidence on retail scale
- Out-of-sample in the paper means a random 80/20 split of pooled points from the same 252 days, not a
  chronological hold-out, so it does not test stability through time.
- The paper predicts direction, not profit, and has no costs. Its own caveat: performance is an unconditional
  average and "would improve considerably" if one considered only |I| near 1.
- The economic problem for a retail trader: a strong imbalance is public and seen by every faster participant;
  a passive order placed at the favoured side joins a queue that others reached earlier (section 6), and an
  aggressive order pays the spread (one tick on MES, or 2 x 0.5 tick round trip) against a predicted move of one
  tick that happens with probability about 0.8. Expected gross gain of buying at the ask when p_up = 0.8 and the
  next move is +/-1 tick: (0.8 - 0.2) * 1 tick = 0.6 tick per move, measured against the mid; relative to the ask
  paid, the gain is 0.6 - 0.5 = 0.1 tick before fees and before latency (the queue state is stale by the
  time a tens-of-milliseconds order arrives). Lehalle and Mounjid (section 12) quantify the latency loss.

---

##### 5. The microprice (Stoikov 2018)

Source: Stoikov, S. (2018), "The micro-price: a high-frequency estimator of future prices", Quantitative Finance
18(12), 1959-1966. The journal full text is closed access (OpenAlex: "closed"), the SSRN copy is blocked to this
machine. Evidence used: the author's talk slides ("Gatheral60" conference, Imperial College host,
`stoikov_gatheral60_slides.pdf/.txt`) and the author's public code repository (README and notebook,
`stoikov_microprice_github_readme.md`, `stoikov_microprice_notebook.ipynb`). Claims not on the slides are marked
[unverified].

###### 5.1 Core idea
The mid-price ignores queue sizes, and the size-weighted mid is noisy and can move the wrong way after a
cancellation (slides' example). The microprice is defined as the limit of expected future mid-prices at the times
the mid changes, given the current imbalance and spread; under a Markov assumption it is the mid plus an adjustment
that depends only on (imbalance, spread), computable from a transition matrix estimated on data. It is a martingale
by construction, so it is a fair-value estimate a passive order can be priced against.

###### 5.2 Equations (from the slides)
- Information: F_t = (M_t, I_t, S_t), M = (P^b + P^a)/2, S the spread, I_t = Q^b/(Q^b + Q^a) (note: in [0, 1],
  not Gould-Bonart's [-1, 1]).
- Definition: P^micro_t = lim_{i -> inf} P^i_t, with P^i_t = E[M_{tau_i} | F_t] and tau_1, tau_2, ... the
  successive times the mid changes.
- Assumption 2: the dynamics do not depend on the level M_t, so E[M_{tau_1} - M_t | M_t, I_t, S_t] = g^1(I_t, S_t).
- Main result: P^i_t = M_t + sum_{k=1..i} g^k(I_t, S_t), with g^1(I, S) = E[M_{tau_1} - M_t | I, S] and
  g^{i+1}(I, S) = E[g^i(I_{tau_1}, S_{tau_1}) | I, S].
- Discrete Markov implementation: discretize X_t = (I_t, S_t) into n imbalance buckets x m spread values; estimate
  Q_{ij} = P(M_{t+1} - M_t = 0 and X_{t+1} = j | X_t = i) (no mid change), R^1_{ik} = P(M_{t+1} - M_t = k | X_t = i)
  and R^2_{ik} = P(M_{t+1} - M_t != 0 and X_{t+1} = k | X_t = i). Then
  g^1 = (1 - Q)^(-1) R^1 K (K the vector of mid-change sizes) and g^{i+1} = B g^i with B = (1 - Q)^(-1) R^2.
  Convergence holds if B has strictly positive entries, B^k -> W (stationary) and W g^1 = 0; the data are
  symmetrized to guarantee W g^1 = 0. Closed form: P^micro = M + sum_{i>=2} (eigen-terms of B) g^1, written on the
  slides as a spectral decomposition.
- Toy results: (i) if mid moves are independent of I, P^micro = M; (ii) if I is a Brownian motion on [0, 1] and the
  mid jumps or bounces with probability 1/2 at the boundaries, P^micro = M + (I - 1/2) (one-tick spread), which is
  the weighted mid.
- The author's notebook uses n_imb = 10 (and 4) imbalance buckets, n_spread = 2 (and 4), dt = 1.

###### 5.3 Data; enough?
BBO prices and sizes sampled on a clock or at events: mbp-1/mbp-10 is enough; tbbo is enough only if one samples at
trades. The slides fit the transition matrices on the first trading day of March 2011 (BAC and CVX) and compare G* with 1, 5
and 10 minute mid changes averaged over the whole month (and on three consecutive days); the calibration day is
inside the validation month.
For one CME index future, 4 months is ample; the state space is 10 x 2 = 20 states.

###### 5.4 What it estimates or decides
A fair price inside the spread. For passive orders: where the fair value sits relative to the bid you would join.
A bid at B with microprice P has an expected edge of P - B per fill BEFORE adverse selection from the fill itself;
the slides' summary claims "Micro-price is a good predictor of future mid prices" and "seems to live between the bid
and the ask".

###### 5.5 Worked example (C2_LOB_examples2.py)
Under the Cont-de Larrard balanced model with a symmetric reset after each move (so g^2 = g^3 = ... = 0), the
microprice adjustment is g^1 = delta (2 phi - 1), phi = (2/pi) arctan(Q^b/Q^a):
- Q^b = 300, Q^a = 100: phi = 0.795, adjustment +0.590 tick. The weighted mid gives (I - 1/2) = 0.75 - 0.5 = +0.25
  tick. The CdL toy puts the microprice ABOVE the ask (0.59 > 0.5 tick), which the real estimator should not do
  (Stoikov reports it lives between bid and ask). The gap shows that the toy omits the order flow that refills the
  thin side; an estimate on real data is needed.
- Q^b = 60, Q^a = 240: phi = 0.156, adjustment -0.688 tick under CdL versus -0.30 tick for the weighted mid.
- Edge arithmetic for a passive buy: with the microprice 0.2 tick above the mid, a bid at B = mid - 0.5 tick has an
  expected edge of 0.7 tick = $0.875 per MES contract before the fill's own adverse selection and fees; the pilot's
  markouts conditional on fill measure the adverse selection that eats this.

###### 5.6 Testable hypothesis
- H5: "[quote removed: 41 words]"
- Statistic: Jonckheere-type trend test across buckets, or a regression of markout on (P_micro - B) with day-clustered
  standard errors; the decision-relevant statistic is the top-bucket mean net markout with a Newey-West t.
- Sample: about 6,600 fills (section 4.6 assumption) across, say, 5 buckets, about 1,300 per bucket.
- N: 1 per frozen (n_imb, n_spread) choice; the author's notebook already shows two choices (10 and 4 buckets),
  so pre-register one.

###### 5.7 Compute
A 20-state matrix inverse; trivial on the laptop.

###### 5.8 Evidence on retail scale
- The slides' validation is a visual comparison of G*, fitted on the first trading day of March 2011, against 1, 5
  and 10 minute mid changes averaged over the whole month (and on three consecutive days; the calibration day is
  inside the validation month) for two stocks; no costs, no trading test.
- [unverified, from the search snippet only] the published abstract says the microprice is "empirically a better
  predictor of short-term prices than the mid-price or the weighted mid-price".
- No source found showing a microprice-based passive strategy that is profitable after costs at retail latency.

---

##### 6. Value of queue position (Moallemi and Yuan 2017; Dahlstrom, Hagstromer and Norden 2023)

Sources: Moallemi, C. C., Yuan, K. (2017 revision), "A model for queue position valuation in a limit order book",
Columbia Business School working paper (author server copy, `moallemi_yuan_2017_queuevalue.pdf/.txt`).
Dahlstrom, P., Hagstromer, B., Norden, L. L. (2023), "The determinants of limit order cancellations", Financial
Review 59(1), 181-201 (online August 2023; DOI 10.1111/fire.12363), open access, saved as `dhn_2023_full_scrapling_fetch.md`. Note: I found no
Dahlstrom-Hagstromer-Norden paper titled on queue VALUE; their paper on cancellations is the one that measures how
queue position matters, so it is used here.

###### 6.1 Core idea
Under FIFO, an order's position in the queue is worth money. Value = fill probability x (spread earned - adverse
selection). Both terms worsen as the order moves back: it fills less often, and when it does fill, it is more often
because a large aggressive order or a price jump swept the whole queue, which is exactly when the price is about to
move against it. An order at the back of a long queue on a large-tick asset can have negative value even though
it "earns" the half-spread.

###### 6.2 Equations (Moallemi-Yuan)
- Accounting identity (eq. 1): V_t = alpha_t (delta_t - AS_t), with alpha_t = P(FILL | F_t) the fill probability,
  delta_t = P_A - P_t the liquidity premium (order price minus the latent efficient price P_t; a half-spread if P_t
  is the mid), AS_t = E[P_{tau*} - P_t | F_t, FILL] the adverse selection (shown for a sell order at the ask).
  Derivation: V_t = E[(P_A - P) 1{FILL} | F_t]; P_t = E[P | F_t] is a martingale; optional stopping at the fill or
  cancel time tau* splits the expectation into the two terms.
- Price dynamics (eq. 2): P_t = P_0 + lambda sum_{trades} u_i + sum_{jumps} J_k: linear permanent impact lambda per
  signed trade size u_i, trades Poisson at rate mu, jumps Poisson at rate gamma with mean-zero sizes J_k.
- Queue dynamics: a trade of size u >= q (queue ahead) fills the order; 0 <= u < q advances it; a positive jump
  fills it (all orders at the ask are lifted), a negative jump cancels it; a cancellation event shrinks the queue
  ahead proportionally, q -> l q (uniform proportional cancellations).
- Theorem 1: V(q, delta) = alpha(q) delta - beta(q), with alpha and beta solving Volterra integral equations
  (eq. 6-7); Theorem 2: alpha(q) = fill probability, AS = beta(q)/alpha(q) > 0, alpha non-increasing in q, and with
  no cancellations alpha(inf) = p_J^+ (probability of an up jump), beta(inf) = J_bar^+ = E[J 1{J > 0}].
- Theorem 3 (two-sided exponential trade sizes, no cancellations): alpha(q) = p_J^+ + mu (1 - p_J^+)/(mu + 2 gamma)
  e^{-b q} (eq. 9), with beta(q) in eq. (10). (The definition of b in the saved text contains a symbol, zeta, that
  is not defined on the page I read; I do not use b numerically.)
- Inputs (paper's list): gamma/mu, eta^+/mu (cancellation rate over trade rate), trade-size distribution f, lambda,
  p_J^+, E[J | J > 0].

###### 6.3 Dahlstrom-Hagstromer-Norden findings (order-level hazard model)
Cox-type hazard model of cancellation for 138,486 limit orders in OMXS 30 stocks, Nasdaq Stockholm, May 2014.
They split same-side depth into depth AHEAD of the order (Front-of-Queue) and BEHIND it (Back-of-Queue). Result:
cancellation hazard falls strongly when depth behind the order grows (hazard-rate change -56.4% for changes,
-58.7% for levels) and is almost unaffected by depth ahead (-2.2% for the level; -11.5% is the non-HFT firms' coefficient for changes
in Front-of-Queue Depth, HFTs -42.0%). Their reading: traders manage the
expected profit at execution, and a larger queue ahead means a fill requires a larger, more informed market order:
[quote removed: 17 words] HFTs react more strongly than other firms.

###### 6.4 Data; enough?
Queue position needs order-level data: mbo identifies each order's priority and which orders ahead cancel.
mbp-10 can only approximate position by an assumption (proportional cancellations as Moallemi-Yuan assume, or
uniform as HLR assume). Moallemi-Yuan used Nasdaq ITCH (market-by-order) and say why: "Market-by-order data makes it
possible to reconstruct the limit order book". For the MES pilot, an mbo purchase is the schema that makes queue
position, and therefore every number in this section, measurable rather than assumed.

###### 6.5 Worked example (C2_LOB_examples2.py)
- Moallemi-Yuan Table 3 decomposition check, BAC: fill probability 0.62, adverse selection 0.57 tick, premium
  delta_0 = 0.8 tick (half-spread 0.5 + Nasdaq rebate 0.3): 0.62 x (0.8 - 0.57) = +0.143 tick, matching the reported
  0.14. Remove the rebate (CME charges a fee to passive orders, there is no maker rebate for a retail MES account):
  0.62 x (0.5 - 0.57) = -0.043 tick, i.e. -$0.054 per MES contract-equivalent before fees. CSCO: +0.076 with rebate,
  -0.113 without. PBR: -0.028 even with the rebate.
- Back of a very long queue (Theorem 2 limits, no cancellations), BAC 8/9/2013 inputs mu = 1.65/min,
  gamma = 0.71/min, mean jump 0.91 tick, p_J^+ = 0.5 assumed: alpha(0) = (mu/2 + gamma p_J^+)/(mu/2 + gamma) =
  (0.825 + 0.355)/(0.825 + 0.71) = 0.769; alpha(inf) = 0.5; beta(inf) = 0.5 x 0.91 = 0.455 tick;
  V(inf) = 0.5 x 0.8 - 0.455 = -0.055 tick with the rebate, 0.5 x 0.5 - 0.455 = -0.205 tick without.
- The paper's own front-versus-average gap: "about 0.26 ticks on 8/9/2013 and 0.21 ticks on 8/20/2013".
- Reading for MES: a retail order arriving tens of milliseconds after a price level forms joins behind the fast
  participants, so it is a back-of-queue order by construction; the model says such an order is worth roughly
  zero to negative ticks gross on a large-tick product without a rebate. This is the central risk for the program's
  limit-order direction and the pilot's markouts are the direct test.

###### 6.6 Testable hypothesis
- H6 (queue-position value at retail position): "[quote removed: 28 words]" (one-sided, the program's working
  null is that it is not positive). Statistic: mean V per placement with a day-block bootstrap CI; decomposition
  into fill rate x (half-spread - adverse selection) reported alongside. Moallemi-Yuan used exactly this
  non-parametric backtest: 1,000 random artificial orders per day over 30 days, mid one minute after execution as
  the fundamental value; they stress that the estimates are noisy and need many observations.
- H6b: "Value is decreasing in queue position" (model-implied alpha(q) and beta(q) calibrated on training months
  predict the held-out sign and slope of V across queue-position terciles).
- Sample: Moallemi-Yuan's design is 30 days x 1,000 = 30,000 placements; the pilot's 80+ days at one placement per
  5 minutes (22,000) is comparable; mbo needed to place orders at defined positions other than the back.
- N: H6 is a single descriptive go/no-go number (1 if registered); H6b adds 1.

###### 6.7 Compute
Volterra equations (6)-(7) on a grid of queue positions: a few seconds per day of parameters on the laptop. The
backtest is a replay of mbo events with a virtual order: CPU and memory bound by the data size (the pilot's
problem, not the model's).

###### 6.8 Evidence on retail scale
- Moallemi-Yuan's sample is large-tick Nasdaq stocks in August 2013 with a 0.3-tick maker rebate that dominates the
  sign of the back-of-queue value (worked example). No futures, no fees, no latency treatment beyond queue position.
- Dahlstrom et al. is descriptive (cancellation behaviour), not a trading test.
- Both point the same way: queue position is valuable to whoever gets the front; a slow participant gets the back
  and the adverse selection that comes with it.

---

##### 7. Execution-time survival models (Lo, MacKinlay and Zhang 2002)

Source: [quote removed: 20 words] (closed access per OpenAlex). Full text used: NBER Working Paper 6257 (November
1997), saved as `lo_mackinlay_zhang_nber_w6257.pdf`. The PDF is a scan with no text layer; Firecrawl OCR failed
(credits exhausted, logged); I read the pages as images and transcribed the quotes in the evidence table (page
numbers given). The abstract on the authors' MIT page (`lmz_mit_page.html/.txt`) is the published version's.

###### 7.1 Core idea
Treat time-to-fill of a limit order as a lifetime and use survival analysis: orders cancelled or unfilled at the
horizon are censored, not discarded. Covariates (distance of the limit price from the quotes, size, spread,
volatility, depth) shift the distribution. The authors also show that "hypothetical" fills built from price paths
are very poor proxies for real fills, which matters for any virtual-order pilot.

###### 7.2 Equations (NBER WP section 4, equation numbers as printed)
- Censoring indicator (4.2) and likelihood (4.3): L = prod_{uncensored} f(t_i) * prod_{censored} S(t_i), where f is
  the density and S(t) = P(T > t) the survival function. (The printed exponent form f(t_i)^delta_i S(t_i)^(1 -
  delta_i) has delta_i = 1 for censored, which contradicts the product form; the product form is the correct
  likelihood.)
- Generalized gamma density (4.4): f(t) = lambda |p| kappa^kappa (lambda t)^(p kappa - 1) exp(-(lambda t)^p kappa)
  / Gamma(kappa), with shape parameters kappa, p and scale lambda; survival (4.5): S(t) = 1 - Gamma(kappa,
  (lambda t)^p kappa)/Gamma(kappa) for p > 0 (Gamma(a, b) the incomplete gamma function as the paper defines it).
  kappa = 1 gives the Weibull (4.6), kappa = 1 and p = 1 the exponential, kappa -> infinity the lognormal (the WP prints kappa = 0, a misprint; the
  published JFE version may differ).
- Kaplan-Meier estimator (section 4.3): S_hat(t) = prod_{t_(i) <= t} ((n - i)/(n - i + 1))^(1 - censoring flag),
  i.e. multiply by (at-risk - 1)/at-risk at each fill time.
- Covariates (section 4.4): accelerated failure time (AFT) T = exp(X' beta) T_0, or proportional hazards
  h(t; X) = h_0(t) exp(-X' beta) (4.7). The paper prefers the generalized gamma AFT model; it "fits remarkably
  well" and beats Cox in the right tail.

###### 7.3 Data; enough?
Each placement needs a start time, an end time, and whether it ended in a fill or a censoring (cancel, price moved
away, horizon). For the pilot's VIRTUAL orders the fill time comes from the queue simulation (section 11), so the
survival model inherits whatever bias the virtual-fill rule has. Covariates at placement (queue ahead, imbalance,
spread, recent volatility) come from mbp-10; queue ahead requires mbo. 4 months gives tens of thousands of
placements, ample for a 3-parameter baseline plus a handful of covariates.

###### 7.4 What it estimates or decides
The whole distribution of time-to-fill, so P(fill within 1, 10, 60 s | covariates) = 1 - S(h | X), and how much
one tick of price improvement shortens the wait. The paper's example: for ABT, "[quote removed: 35 words]".

###### 7.5 Worked example (C2_LOB_examples2.py)
- Kaplan-Meier on 10 toy placements (seconds; F = fill, C = censored): 3F, 5F, 5C, 8F, 12F, 15C, 20F, 30C, 45F,
  60C. S_hat: after 3 s 9/10 = 0.900; after the 5 s fill 0.900 x 8/9 = 0.800 (fills before censorings at ties);
  after 8 s 0.800 x 6/7 = 0.686; 12 s 0.686 x 5/6 = 0.571; 20 s 0.571 x 3/4 = 0.429; 45 s 0.429 x 1/2 = 0.214.
  So P(fill within 60 s) = 1 - 0.214 = 0.786 in this toy.
- Generalized gamma with scale 1/lambda = 30 s: exponential (kappa = 1, p = 1) gives S(10 s) = e^(-1/3) = 0.717 and
  S(60 s) = e^(-2) = 0.135; a Weibull with p = 0.7 gives 0.629 and 0.197 (more early fills and a fatter tail).
- AFT reading: if one tick more aggressive pricing has x'beta = -1, all fill times shrink by e^-1 = 0.368.

###### 7.6 Testable hypothesis
- H7: "[quote removed: 36 words]"
- Statistic: Brier score at 1, 10, 60 s with inverse-probability-of-censoring weights, and Harrell's concordance;
  block bootstrap by day for the difference.
- Sample: about 22,000 placements; with 5 covariates, events per variable far exceed the usual 10-20 minimum.
- N: 1 per frozen covariate set and distribution.

###### 7.7 Compute
Maximum likelihood with 3 + k parameters on 10^4-10^5 rows: seconds on the laptop.

###### 7.8 Evidence on retail scale; the hypothetical-execution warning
- The data are actual ITG institutional limit orders, 100 large S&P 500 stocks, 1994-1995: a different market era.
- The key result for the pilot: hypothetical fills are poor proxies. For ABT the lower-bound (first trade at the
  limit price) mean execution time was 15.58 minutes, the upper bound 60.12 minutes, the actual 25.39 minutes;
  differences significant for all 16 stocks (z from 5.93 to 18.18); even "n-th passage" rules (a crude queue
  position) "cannot match the empirical distribution of actual limit-order execution times". With mbo data the
  pilot can do far better than TAQ first-passage rules (it sees the queue ahead), but its fills remain
  hypothetical: no own-order impact, no latency, no information about whether a real order at the back would be
  selected against more than the replay shows. The pilot's virtual fill rule should therefore be stated as a
  lower bound on adverse selection.

---

##### 8. Deep fill-probability estimators (Maglaras, Moallemi and Wang 2022; Arroyo, Cartea, Moreno-Pino and Zohren 2023)

Sources: Maglaras, C., Moallemi, C. C., [quote removed: 18 words] 22(11), 1989-2003; full text: working paper revision of
11 March 2021 (Wayback copy of the author page, `maglaras_moallemi_wang_2021_deeplob.pdf/.txt`; the live page is
behind a Cloudflare challenge). [quote removed: 24 words] 24(1), 35-57 (Crossref, `crossref_reference_check.txt`); full text: arXiv
2306.05479v1 (`arroyo_etal_2023_survival.pdf/.txt`). Related analytic work: Lokin, F., Yu, F., "Fill probabilities
in a limit order book with state-dependent stochastic order flows", arXiv 2403.02572v2 (February 2026)
(`fill_prob_state_dependent_2024.pdf/.txt`).

###### 8.1 Core idea
Replace the hand-built queue model with a neural network that maps the recent history of the book (a time series
of features) to the distribution of time-to-fill of a passive order, trained by the censored-data likelihood of
section 7. MMW use an LSTM that outputs piecewise-constant hazard rates; Arroyo et al. use a convolutional
Transformer encoder and a monotonic decoder that outputs a survival function S(t | x) at any t.

###### 8.2 Equations
MMW (section 3.3 and 4.3):
- Partition time into M + 1 intervals [0, tau_1), ..., [tau_M, inf) (they use the deciles of observed fill times,
  10 intervals) and let the network output hazards lambda_1..lambda_{M+1} >= 0.
- Cumulative hazard: Lambda(t) = sum_{i=1..i*(t)} lambda_i (tau_i - tau_{i-1}) + lambda_{i*(t)+1} (t - tau_{i*(t)}),
  i*(t) = max{i : tau_i < t}. Then F_T(t) = 1 - exp(-Lambda(t)), f_T(t) = lambda_{i*(t)+1} exp(-Lambda(t)).
- Log-likelihood per order: filled at t: -Lambda(t) + log lambda_{i*(t)+1}; unfilled through t: the survival term,
  which is log S(t) = -Lambda(t). (The saved text prints "log(1 - e^{Lambda(t)})" for the unfilled case, which
  cannot be right for a survival term; I use -Lambda(t), the standard right-censored contribution.)
- Decision rule (section 6.4): use a limit order iff P_hat(T <= h) > Theta; implementation shortfall
  IS = 1{p_hat <= Theta} IS_mkt + 1{p_hat > Theta} IS_limit, IS_mkt = p_A(0) - p_M(0),
  IS_limit = 1{T <= h} [p_B(0) - p_M(0)] + 1{T > h} C_cleanup, C_cleanup = p_A(h) - p_M(0).
Arroyo et al. (eq. 1): L(theta) = sum_k [ delta_k log f_hat(z_k | x_k, theta) + (1 - delta_k) log S_hat(z_k | x_k,
theta) ], delta_k = 1 if filled; right-censored log-likelihood (RCLL) is a proper scoring rule (they cite Rindt et
al. 2022). The decoder's weights are constrained positive so S_hat is monotone in t.

###### 8.3 Data; enough?
- Both build training sets from VIRTUAL orders replayed through order-level data: MMW from Nasdaq ITCH, 1,000
  synthetic orders per day, fill rules that track the queue ahead [quote removed: 23 words] cancellations in front advance the
  position). That rule needs mbo. Arroyo et al. use LOBSTER (Nasdaq message data), 100 orders per day per ticker,
  either tracked real orders or hypothetical one-share orders "placed last in the queue" and pegged to the best
  level.
- Sample sizes: MMW use 502 trading days (Oct 2012 to Sep 2014), rolling 12 months train, 1 month validation, 1
  month test, repeated 10 times. Arroyo et al. train on 1 September to 26 December 2022 (about 4 months). One CME
  contract for 4 months at, say, 1,000 virtual orders per day (Moallemi-style) gives about 80,000 labelled orders;
  enough for an LSTM of modest size, short of MMW's scale. 12 months would match MMW's training window.

###### 8.4 What it estimates or decides
The conditional fill-time distribution, so P(fill within 1, 10, 60 s | book history), and through the threshold
rule, whether to post passively or cross.

###### 8.5 Worked example (numbers from MMW tables)
- Fill-probability AUC, horizons 1/5/10 min: logistic 0.62/0.60/0.60; bucket (time of day x imbalance quintile)
  0.63/0.60/0.60; RNN 0.72/0.67/0.66 (Table 6).
- Implementation shortfall to buy one share, ticks (Table 8), 1-minute horizon: always market order 0.508; always
  limit then clean-up 0.443; logistic threshold 0.321; bucket 0.317; RNN 0.279 (s.e. 0.02).
- Arithmetic of what IS measures: a filled limit buy scores p_B(0) - p_M(0) = -0.5 tick (a gain of half a spread
  against the arrival mid) no matter where the price goes after the fill; an unfilled one pays the clean-up cost
  (1.09 to 1.22 ticks at 1 minute, Table 9). IS is the right yardstick for a broker who MUST buy; it is NOT the
  P&L of a trader who chooses whether to trade, because it ignores the post-fill markout (adverse selection) on
  filled orders.
- Hazard arithmetic: with two intervals [0, 10 s) hazard 0.03/s and [10 s, inf) hazard 0.01/s, Lambda(60 s) =
  0.03 x 10 + 0.01 x 50 = 0.8, P(fill within 60 s) = 1 - e^-0.8 = 0.551.

###### 8.6 Testable hypothesis
- H8: "[quote removed: 43 words]"
- H8b (the one that matters for money): "[quote removed: 22 words]" Statistic: difference in mean V with a
  day-block bootstrap; Newey-West t.
- Sample: 4 months x 1,000 virtual orders per day = about 80,000; split chronologically (train / validation /
  test by month), never randomly.
- N: H8 adds 1 per architecture frozen; H8b adds 1 per Theta. MMW chose Theta "empirically over the test data set",
  i.e. on the test month; a pre-registered pilot must freeze Theta on validation data.

###### 8.7 Compute (hardware and cost)
- An LSTM over the last 50-500 book events with a few dozen features and ~10^5 training sequences is a small model;
  it fits in the RTX 3050's 4 GB and trains in minutes to hours. The papers do not report hardware or wall time, so
  this is my estimate [unverified].
- Arroyo et al.'s convolutional Transformer with lookback T = 1,000 events: attention cost grows with T^2, so 4 GB
  VRAM limits batch size; feasible with small batches and mixed precision in my estimate [unverified].
- Cloud fallback, from the Lambda price page fetched 2026-10-21 (`lambda_pricing.html`), per GPU-hour plus sales
  tax: NVIDIA A10 24 GB $1.29; A100 PCIe 40 GB $1.99; H100 PCIe 80 GB $3.29; A6000 48 GB $1.09. A 20-run
  hyper-parameter sweep at 2 GPU-hours each on an A10 costs 20 x 2 x $1.29 = $51.60; each run is a configuration
  that enters N.
- The binding cost is not GPU time but building the training labels: replaying mbo events with virtual orders is
  CPU and memory work on the laptop (14 GB RAM limit; chunk by day).

###### 8.8 Evidence on retail scale
- MMW test on large-tick Nasdaq stocks 2012-2014 with a rolling monthly test; Arroyo et al. compare models only by
  likelihood-based scores (Tables 5-8; the convolutional Transformer improves the RCLL over an MLP encoder by
  62-86% on average), with no trading or cost evaluation. In arXiv v1 Table 7 several T = 1000 entries repeat
  across tickers (13.77, 7.02, 79.29 each three times), which looks like a copy error.
- Arroyo et al.'s Table 3 shows how rarely REAL orders at the best level fill (fill probability 0.039 to 0.095 for
  the nine tickers shown, October-December 2022), because most are cancelled first.
- Arroyo et al. describe the adverse-selection signature directly: an order inside the spread that fills within a
  few seconds did so because "the price moved in the favorable direction", while one that does not "is likely that
  the price moved adversely".
- No paper found that shows a deep fill-probability model turning a retail-latency passive strategy profitable
  after fees.

---

##### 9. FIFO versus pro-rata matching on CME, and what each means for a back-of-queue order

Sources: CME Group Client Systems Wiki pages "CME Globex Matching Algorithms" and "Supported Matching Algorithms"
(`cme_globex_matching_algorithms.*`, `cme_supported_matching_algorithms.*`); CME Micro E-mini FAQ via Wayback,
snapshot 2025-11-16 (`cme_micro_emini_faq_wayback.*`; cmegroup.com refuses this machine); Databento blog "CME
matching algorithms explained" (`databento_cme_matching_blog.*`, a vendor explainer, used only for the product
examples and volume shares).

###### 9.1 The rules
- [quote removed: 44 words]
- MES: [quote removed: 16 words] Databento lists ES, NQ, ZN, ZF, ZB and CL outrights as FIFO examples, with FIFO at 70.3% of CME
  volume (vendor figure).
- Pro rata (CME steps): [quote removed: 30 words] Pro
  rata is never the last step; remainders go FIFO (or "Leveling", at most one lot per order).
- Allocation (SOFR futures): TOP order priority to the first order that betters the market, then pro rata with a
  2-lot minimum [quote removed: 17 words] then FIFO for the residual. [quote removed: 27 words]
- Configurable (Databento examples: ZT, ZQ, ZC, ZS, ZW outrights): TOP, Split between FIFO and pro rata by product
  parameters, Leveling.

###### 9.2 What each means for a 1-lot at the back
- FIFO: fill time = time for the queue ahead to be consumed by trades plus cancellations ahead. Everything in
  sections 1, 3, 6, 7 and 8 applies; queue position is the state variable; latency decides position.
- Pro rata: position matters little; SIZE matters. Worked example: a 1,000-lot bid level hit by a 50-lot sell.
  A 1-lot's pro-rata share is 50 x 1/1,000 = 0.05 lot, floored to 0, and the 2-lot minimum would remove it anyway;
  it can only be filled through the FIFO residual or a TOP allocation. A 40-lot resting order gets
  floor(50 x 40/1,000) = 2 lots. A 1-lot trader in a pro-rata product is therefore filled mostly when the
  level is swept, which is the adverse path. The TOP rule is the exception: a 1-lot that improves the market when
  the spread is wider than one tick gets priority.
- For this program: MES (and the other equity-index micros) is FIFO, so queue-position models are the right
  family; a pro-rata contract would need a different fill model (allocation share, minimums, over-sizing
  incentives) and is a poor fit for 1-lot passive orders.

###### 9.3 Data, hypothesis, compute
- mbo shows each order's priority and its fills, so the pilot can check the FIFO assumption directly: H9: "[quote removed: 17 words]" (descriptive
  check of the matching rule on mbo data; a failure would invalidate every FIFO fill model). Statistic: share of
  trades whose fills violate time priority among visible orders. N: 0 (data validation, not a hypothesis), the lead
  decides. Compute: trivial.
- Evidence: CME's own documentation (primary). No academic test found of FIFO behaviour on MES.

---

##### 10. Bouchaud, Bonart, Donier and Gould, Trades, Quotes and Prices (2018), and its market-making break-even

Source: Bouchaud, [quote removed: 20 words] DOI 10.1017/9781316659335. The book's full text is not open; I
verified only its chapter titles and page ranges from Crossref (`bouchaud_tqp_crossref_chapters.txt`). The
break-even relation below is taken from the open arXiv paper by the same group: Wyart, M., Bouchaud, J.-P.,
Kockelkoren, J., Potters, M., Vettorazzo, M. (2008), "Relation between bid-ask spread, impact and volatility in
order-driven markets", Quantitative Finance 8(1), 41-57 (Crossref); arXiv physics/0603084v3
(`wyart_etal_2008_spread_impact_vol.*`).

###### 10.1 What the book covers (verified chapter list)
Single-queue dynamics: simple models (pp. 78-100); single-queue dynamics for large-tick stocks (101-116);
joint-queue dynamics for large-tick stocks (117-133); the Santa Fe model; Hawkes processes; long-range persistence
of order flow; the impact of market orders and metaorders; propagator models; the Kyle model; the determinants of
the bid-ask spread (298-318); the profitability of market-making (319-332); optimal execution (384-405). It is the
reference text that ties the queue models of sections 1-3 to impact and adverse selection. Content claims about
the book beyond titles are [unverified] here.

###### 10.2 Core idea and equation (from Wyart et al., same research group)
- Lagged impact (response) function, eq. (6): R_l = < eps_i (m_{i+l} - m_i) >, where eps_i = +1 for a buyer-
  initiated trade and -1 for a seller-initiated one, m_i the mid just before trade i, l the lag in trades.
- A liquidity provider filled on trade i earns the half-spread S/2 against the mid and loses R_l as the price
  moves against it; the market-making P&L of a strategy participating in a fraction phi_i of trades is
  G_L = sum_i phi_i eps_i v_i (m_i + eps_i S_i/2) (eq. 20), and the zero-profit (competitive) condition gives a
  linear spread-impact relation, with R_1 = S/(2 lambda_inf), lambda_inf = 1/(1 - C_1) >= 1 (eq. 7, 10 with phi = 0); R_1 = S/2 only when order
  signs are uncorrelated (C_1 = 0).
- Empirical statement: "fast market making strategies are on average weakly profitable" on the Paris Bourse; and
  [quote removed: 18 words] because of long-range order-flow correlations.

###### 10.3 Pilot translation
The pilot's markout of a filled passive buy at horizon h is exactly m_h = (M(t_fill) - B) + (M(t_fill + h) -
M(t_fill)) = S/2 - (adverse move), i.e. the empirical S/2 - R_h for our fills. With S = 1 tick on MES:
m_h = 0.5 tick - adverse move. If the adverse move over 60 s averages 0.57 tick (the BAC adverse-selection figure
from Moallemi-Yuan, used only for scale), m_60 = -0.07 tick before fees. A per-side fee f in ticks is subtracted
on top; for example a $0.50 all-in fee per side would be 0.50/1.25 = 0.40 tick (illustrative number, not a quote of
any broker's or Topstep's fee).

###### 10.4 Testable hypothesis, data, compute
- H10: "[quote removed: 30 words]" One-sided; Newey-West t > 3.0 to pass. This is
  the pilot's headline hypothesis and the one every other section feeds.
- Data: any schema that gives the mid at fill time and h seconds later (mbp-1 or better); the fill itself needs the
  queue model (mbo for the position). Sample: about 6,600 fills (section 4.6 guess); with a markout standard
  deviation of about 1 tick at 60 s (guess, to be measured), the standard error of the mean is 1/sqrt(6,600) =
  0.012 tick, ignoring clustering; day-block resampling will widen it.
- N: 3 if the three horizons are separate hypotheses; 1 if one horizon (say 10 s) is pre-registered as primary.
- Compute: trivial.

###### 10.5 Evidence on retail scale
Wyart et al. study the profitability of an "infinitesimal" market maker that participates in a vanishing fraction
of all trades at the touch, i.e. one with average queue luck, not one at the back of the queue with tens of
milliseconds of latency. Their "weakly profitable" is a ceiling for a retail participant, not a floor.

---

##### 11. The fill-probability formulas a pilot can estimate and test (synthesis)

Each line: formula, inputs, schema that identifies it, how to test it on the pilot. Notation as in section 0.

F1. Empirical fill curve (non-parametric). p_hat(h) = 1 - S_KM(h), Kaplan-Meier over virtual placements with
censoring at cancel (price moved away) or horizon. Inputs: placement time, end time, filled flag. Schema: needs the
virtual fill rule (F2). Test: it is the baseline every model must beat (Brier score at h = 1, 10, 60 s).

F2. FIFO virtual fill rule (the label generator). A buy at B placed at t0 behind Q_ahead(t0) contracts fills at the
first t with V_sell(t0, t) >= Q_ahead(t0) - C_ahead(t0, t) + 1, where V_sell is sell-aggressor volume traded at B
and C_ahead the cancelled volume ahead of us. mbo observes C_ahead exactly; mbp-10 must assume it (HLR Assumption 3:
uniform over the queue; Moallemi-Yuan: proportional shrinkage). Rule if the price moves through B: filled (a trade
below B implies our bid was taken; MMW's rule). Test: compare fill rates under the mbo-exact rule and the mbp-10
approximations on the same days; the gap measures the error of buying only mbp-10.

F3. Queue-depletion time with Poisson unit flow (CST eq. 14): zeta = sum_{i=1..b} Exp(mu + theta (i - 1)),
E[zeta] = sum_{i=1..b} 1/(mu + theta (i - 1)). Worked (hypothetical rates, C2_LOB_examples3.py): mu = 2 lots/s of
sell market orders at B, theta = 0.02 per lot per second cancellations: 10 lots ahead, mean 5.2 s, P(fill <= 10 s)
= 0.994; 50 ahead, mean 20.7 s, P(<= 10 s) = 0.000, P(<= 60 s) = 1.000; 200 ahead, mean 55.3 s, P(<= 60 s) =
0.875. These near-deterministic times show the model's weakness: with unit-size Poisson flow the waiting time
concentrates around its mean, whereas real fills come from bursty, lumpy sweeps (Hawkes terms, order-size models,
section 3.8). It ignores the price moving away. Test against F1: calibration by queue-ahead bucket.

F4. Fill before the mid moves (CST Proposition 5, S = 1): P[zeta_B < sigma_A], ask queue a birth-death process
(birth lambda, death mu + i theta). Exact solve as an absorbing chain (my script) rather than Laplace inversion.
Test: H1.

F5. Direction of the next move (CdL eq. 7; continuum form): P(up | q_b, q_a) ~ (2/pi) arctan(q_b/q_a); empirical
version: logistic in I = (q_b - q_a)/(q_b + q_a) (Gould-Bonart). The probability that a back-of-queue bid's queue is
depleted before the ask is 1 - P(up), i.e. the probability of the adverse path. Test: H2, H4.

F6. Order value (Moallemi-Yuan eq. 1): V = alpha (delta - AS) - fee x alpha (fee only on fills), estimated
non-parametrically as V_hat = mean over placements of 1{fill} x (m_60 - f). Test: H6 (V < 0 is the null to
reject).

F7. Covariate fill-time models: AFT T = exp(X'beta) T_0 with generalized-gamma T_0 (LMZ), or piecewise-constant
hazards P(T <= h | x) = 1 - exp(-Lambda(h | x)) (MMW), or a neural S(t | x) (Arroyo). Test: H7, H8 against F1.

F8. Markout identity (Wyart et al., applied to our fills): m_h = S/2 - (adverse move over h) - f. Test: H10.

Recommended order for a pilot: F2 (labels) -> F1 (baseline) -> F8/F6 (is there any money at the back of the
queue?) -> only if F6/F8 are not clearly negative, F5/F7 as conditioning filters (each filter adds to N).

---

##### 12. Latency: why the models above favour the fastest participant (evidence)

- Lehalle and Mounjid (2018 version of arXiv 1610.00261, `lehalle_mounjid_latency.*`): on NASDAQ-OMX labelled
  data (AstraZeneca, January to September 2013), imbalance predicts the next mid move, and different participant
  classes accept passive fills at different imbalances; high-frequency proprietary traders "achieve to buy via
  limit orders when the imbalance is very small" (they are the least adversely selected). In their control model,
  [quote removed: 37 words] and
  "the faster will have more profits than the slower". Their latency is a modelling factor (reacting every tau
  book changes), not milliseconds, so the size of the retail penalty is not quantified.
- Baron, Brogaard, Hagstromer and Kirilenko (2019, JFQA 54(3), 993-1024; accepted version
  `baron_etal_2019_hft_risk_return.*`): on Swedish equities 2010-2014, "differences in relative latency account for
  large differences in HFTs' trading performance"; "The fastest firms earn a higher realized spread when trading
  passively"; and a previous version on the E-mini S&P 500 futures (2010-2012) found "high industry concentration,
  difficulty of new entry, and the importance of latency".
- Implication for the pilot: a retail-to-Aurora order arrives tens of milliseconds after the book state that
  triggered it. The pilot's virtual orders should be placed with a delay (for example 50 ms after the trigger event,
  using exchange timestamps) and cancellations should take effect with the same delay; results without the delay
  overstate fills at good queue positions and understate adverse selection.

---

##### 13. Verdict per method (for this program: one CME FIFO contract, 1-lot, retail latency, Part B pilot)

These are a reader's recommendations to the lead, not selection decisions.

| Method | Verdict | Reason |
|---|---|---|
| CST (2010) birth-death queues, Laplace probabilities | maybe | Cheap, interpretable baseline for fill-before-move (F4) and mid direction; Result A reproduces exactly, but I could not reproduce its fill-before-move Table 4, and the model has no adverse-selection channel, so it cannot say whether a fill is worth having. Use only as a benchmark inside H1. |
| Cont-de Larrard (2013) level-1 Markov model | use | Zero-parameter direction probability, phi ~ (2/pi) arctan(q_b/q_a), exact at index-future queue sizes (my check: 4 decimals at 300/100); gives the probability of the adverse (queue-depletion) path for a back-of-queue order. One configuration. |
| Queue-reactive model (HLR 2015) and extensions | maybe (later) | A good simulator for counterfactual placement policies, but it is a tool for after the pilot shows that some passive fills are worth having; each variant (Hawkes, sizes, deep) is another configuration. mbp-10 suffices for intensities; mbo removes its cancellation assumptions. |
| Queue imbalance (Gould-Bonart 2016) | use | One logistic curve; strong for large-tick books (AUC 0.75-0.81 on large-tick stocks); serves as the conditioning variable for H4b. Direction is not profit; latency erodes it (section 12). |
| Microprice (Stoikov 2018) | maybe | Better fair-value reference than the mid for markouts and a natural filter (H5), but it overlaps with imbalance, the full paper was not available to me, and every bucket choice is a configuration. |
| Queue-position value (Moallemi-Yuan; Dahlstrom et al.) | use | The decision framework for the whole direction: value = fill probability x (half-spread - adverse selection). Their own numbers turn negative at the back of the queue once the Nasdaq rebate is removed (-0.043 tick for BAC). H6 is the pilot's go/no-go. Needs mbo for positions other than the back. |
| Survival models (LMZ 2002) | use | Kaplan-Meier with censoring is the correct way to report the pilot's fill rates; a generalized-gamma AFT is a cheap covariate model. LMZ's warning on hypothetical fills shapes the pilot's fill rule. |
| Deep fill-probability (MMW 2022; Arroyo et al. 2024) | skip for now | Better AUC (0.62 to 0.72 at 1 minute in MMW) and better likelihood scores, but evaluated on implementation shortfall or likelihood, not on post-fill markouts; MMW tuned the threshold on the test month; many configurations; needs 12 months of labels to match MMW. Revisit only if H6/H10 find value somewhere. |
| FIFO vs pro-rata (CME) | use | MES is FIFO per CME; queue-position models apply. Pro-rata products (SOFR Allocation, 2-lot minimum) are a poor fit for 1-lot passive orders. |
| Bouchaud et al. (2018) / Wyart et al. markout identity | use | Gives the headline test H10: mean net markout = S/2 - adverse move - fee > 0? Wyart et al.'s "weakly profitable" result is for a participant with average queue luck, a ceiling for a slow one. |

Overall reading of the evidence: every model here agrees that a slow 1-lot at the back of a FIFO queue on a
one-tick large-tick contract is filled disproportionately on the paths where the price then moves against it.
No source I found shows a retail-latency passive strategy on such a contract that is profitable after fees out of
sample. The pilot's markouts (H6, H10) are the direct test of whether that negative prior holds for the chosen
contract.

##### 14. What I could not finish or verify

- Stoikov (2018) full paper: closed access, SSRN blocked; used the author's slides and code. Its published-abstract
  claim is [unverified] (search snippet only).
- Bouchaud et al. (2018): only chapter titles and pages verified (Crossref); contents [unverified]. The break-even
  relation is cited from the open Wyart et al. paper instead.
- Lo, MacKinlay and Zhang: the only open full text (NBER WP 6257) is an image-only scan. Firecrawl OCR failed with
  "Insufficient credits" (logged 2026-10-21 PDT); quotes were transcribed by reading page images (pages given in the
  evidence table) and cannot be grep-checked. The published JFE version may differ in numbers.
- CST Table 4 (fill before move) not reproduced by my exact-chain solve under three readings of the model (section
  1.5); cause unknown.
- MMW: the live author PDF sits behind a Cloudflare challenge; I used the Wayback copy (April 2024 snapshot).
- Wayback answered 429 once (other workers likely on the same service); retried later successfully.
- Compute and training-time figures for the deep models are my estimates; none of the papers reports hardware.
- All MES-scale queue sizes, flow rates and fees in worked examples are hypothetical illustrations, labelled where
  used; the pilot will measure them. No market data was read.
- I found no Dahlstrom-Hagstromer-Norden paper on queue VALUE as such; their 2023 cancellations paper is used.
- WebSearch calls used: 11 of 60.

##### 15. References

1. [quote removed: 24 words] 24(1), 35-57.
   DOI 10.1080/14697688.2023.2286351. arXiv 2306.05479.
2. Baron, M., Brogaard, J., Hagstromer, [quote removed: 18 words] DOI 10.1017/S0022109018001096.
3. Bodor, H., Carlier, L. (2024). A novel approach to queue-reactive models: the importance of order sizes. arXiv
   2405.18594 (SSRN 4722082).
4. Bodor, H., Carlier, L. (2025). Deep learning meets queue-reactive: a framework for realistic limit order book
   simulation. arXiv 2501.08822.
5. Bouchaud, [quote removed: 20 words] DOI 10.1017/9781316659335.
6. CME Group Client Systems Wiki. CME Globex Matching Algorithms; Supported Matching Algorithms.
   cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457316046 and /457218479 (fetched 2026-10-21).
7. CME Group. Frequently Asked Questions: Micro E-mini Equity Index Futures. Wayback snapshot 2025-11-16 of
   cmegroup.com/articles/faqs/frequently-asked-questions-micro-e-mini-equity-index-futures.html.
8. Cont, R., [quote removed: 19 words] DOI 10.1137/110856605. arXiv 1104.4596.
9. [quote removed: 16 words] 58(3),
   549-563. DOI 10.1287/opre.1090.0780.
10. Dahlstrom, P., Hagstromer, B., Norden, L. L. (2024). The determinants of limit order cancellations. Financial
    Review 59(1), 181-201 (online 2023). DOI 10.1111/fire.12363.
11. Databento (n.d.). CME matching algorithms explained. databento.com/blog/cme-matching-algorithms-explained
    (vendor blog; product examples only).
12. Gould, M. D., Bonart, J. (2016). [quote removed: 16 words] 2(2), 1650006. DOI 10.1142/S2382626616500064. arXiv 1512.03492.
13. Huang, W., Lehalle, C.-A., [quote removed: 20 words] DOI 10.1080/01621459.2014.982278.
    arXiv 1312.0563.
14. Lambda (2026). GPU cloud pricing. lambda.ai/pricing (fetched 2026-10-21).
15. Lehalle, C.-A., [quote removed: 21 words] 1750009. DOI 10.1142/S2382626617500095. arXiv 1610.00261.
16. [quote removed: 18 words] 65(1), 31-71. DOI 10.1016/S0304-405X(02)00134-4. NBER Working Paper 6257 (1997).
17. Lokin, F., Yu, F. (2026 revision). Fill probabilities in a limit order book with state-dependent stochastic
    order flows. arXiv 2403.02572v2.
18. Maglaras, C., Moallemi, C. C., [quote removed: 18 words] 22(11), 1989-2003. DOI 10.1080/14697688.2022.2124189.
19. Moallemi, C. C., Yuan, K. (2017 revision). A model for queue position valuation in a limit order book. Working
    paper, Columbia Business School; SSRN 2996221.
20. Sfendourakis, E. (2025). Multi-dimensional queue-reactive model and signal-driven models: a unified framework.
    arXiv 2506.11843.
21. Stoikov, S. (2018). The micro-price: a high-frequency estimator of future prices. Quantitative Finance 18(12),
    1959-1966. DOI 10.1080/14697688.2018.1489139. Slides: "The Micro-Price", Gatheral 60 conference; code:
    github.com/sstoikov/microprice.
22. Wu, P., Rambaldi, M., Muzy, J.-F., Bacry, E. (2019). Queue-reactive Hawkes models for the order flow. arXiv
    1901.08938 (a related version appears as "A single queue reactive Hawkes model for the order flow", Market
    Microstructure and Liquidity 6, 2020, DOI 10.1142/S2382626620500136).
23. Wyart, M., Bouchaud, J.-P., Kockelkoren, J., Potters, M., Vettorazzo, M. (2008). Relation between bid-ask
    spread, impact and volatility in order-driven markets. Quantitative Finance 8(1), 41-57.
    DOI 10.1080/14697680701344515. arXiv physics/0603084.

##### 16. Evidence table

All files are under reports/stage_e28_briefs/pages/C2_LOB/. Every quote below except the LMZ rows was checked
with `grep -F` against the saved text (script work/C2_LOB/C2_LOB_quotes.tsv, 64 of 64 found). Ligatures (fi) are
as in the PDF text layer. LMZ rows are transcribed from page images of an image-only scan.

| Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|
| CST: market orders are Poisson at rate mu | Cont, Stoikov, Talreja 2010, sec. 2 | "Market buy (resp. sell) orders arrive at independent, exponential times with rate μ," | cst_2010_try1.pdf/.txt |
| CST: cancellation rate proportional to queue size | same | "parameter θ(i), then the overall cancellation rate for the batch is θ(i)x." | cst_2010_try1.txt |
| CST could not validate fill-before-move empirically | same, sec. 5.2.3 | [quote removed: 21 words] | cst_2010_try1.txt |
| CST Table 3 checked by 30,000 simulations | same, sec. 5.2.2 | "30,000 replications) and the Laplace transform methods described in §4. The simulation results," | cst_2010_try1.txt |
| CdL: balanced-case direction probability free of rates | Cont, de Larrard 2013, sec. 3.2 | [quote removed: 24 words] | cont_delarrard_2013_markovian.txt |
| CdL: lambda just below mu + theta in data | same, sec. 2.2 | "the difference is small" | cont_delarrard_2013_markovian.txt |
| QR: order identifiers needed to model cancellations ahead | Huang, Lehalle, Rosenbaum 2015, sec. 2.5 | "need more detailed market data keeping records of the identifiers of the submitted and canceled" | huang_lehalle_rosenbaum_2015_qr.txt |
| QR: fill probabilities may be overestimated | same | "As a result, execution probabilities might be slightly overestimated using Assumptions" | huang_lehalle_rosenbaum_2015_qr.txt |
| QR: Poisson model overestimates execution probability | same | "our three models give fairly similar execution probabilities, while the Poisson model clearly" | huang_lehalle_rosenbaum_2015_qr.txt |
| QR: mechanical volatility far below empirical | same, sec. 3.1.2 | [quote removed: 16 words] | huang_lehalle_rosenbaum_2015_qr.txt |
| Hawkes term improves QR on Eurex futures | Wu et al. 2019, abstract | [quote removed: 22 words] | qr_hawkes_2019.txt |
| Order-size QR improves order-flow description | Bodor, Carlier 2024, abstract | "reveals that the extended queue-reactive model significantly improves the description of" | qr_order_sizes_2024.txt |
| MDQR trained with early stopping on 3 months of Bund futures | Bodor, Carlier 2025 | "Training termination after 10 consecutive epochs without improvement" ; [quote removed: 16 words] | dl_meets_qr_2025.txt |
| Imbalance gain smaller for small-tick stocks | Gould, Bonart 2016, intro | "10–30% for small-tick stocks." | gould_bonart_2016_qi.txt |
| Null model mean squared residual | same, sec. 5.3 | "and the mean squared residual is exactly 1/4." | gould_bonart_2016_qi.txt |
| Out-of-sample split is random, not chronological | same, sec. 5.2 | "performing this analysis, we randomly partition each stock’s aggregated data" | gould_bonart_2016_qi.txt |
| Strong imbalance gives higher predictability | same, sec. 6 / 7 | "regression curves predict that when I is close to 1, the probability of an upward" ; "the out-of-sample performance of our estimators would improve considerably." | gould_bonart_2016_qi.txt |
| Microprice claims (author slides) | Stoikov, Gatheral60 slides | "Micro-price is a good predictor of future mid prices" ; "Micro-price seems to live between the bid and the ask" | stoikov_gatheral60_slides.txt |
| Microprice calibration data | same | "Bid and ask quotes for Bank of America (BAC) and Chevron" | stoikov_gatheral60_slides.txt |
| Microprice code uses 10 imbalance buckets | author notebook | "n_imb=10" | stoikov_microprice_notebook.ipynb |
| Order value decomposition | Moallemi, Yuan 2017, sec. 2.1 | "order value = fill probability × (liquidity spread premium − adverse selection cost) ." | moallemi_yuan_2017_queuevalue.txt |
| Premium includes a 0.3-tick rebate | same, sec. 4.2 | "δ0 = (half-spread) + (rebate) = 0.8 (ticks)." | moallemi_yuan_2017_queuevalue.txt |
| Front-vs-average queue value gap | same, sec. 4.3 | [quote removed: 17 words] | moallemi_yuan_2017_queuevalue.txt |
| Order-level data needed | same, sec. 4 | "Market-by-order data makes it possible to reconstruct the limit order book at any" | moallemi_yuan_2017_queuevalue.txt |
| Backtest design: artificial orders, 1-minute mid | same, sec. 5.1 | [quote removed: 34 words] | moallemi_yuan_2017_queuevalue.txt |
| Queue ahead implies adverse selection | Dahlstrom, Hagstromer, Norden 2023, intro | [quote removed: 17 words] | dhn_2023_full_scrapling_fetch.md |
| DHN sample | same, Table 1 note | [quote removed: 18 words] | dhn_2023_full_scrapling_fetch.md |
| Execution time sensitive to price, not size | Lo, MacKinlay, Zhang, abstract (MIT page) | "We find that execution times are very sensitive to limit" | lmz_mit_page.txt |
| Hypothetical fills are poor proxies (transcribed, WP p. 14, PDF page 18) | LMZ NBER WP 6257 | "In summary, hypothetical limit-order executions are very poor substitutes for actual limit-order data." | lo_mackinlay_zhang_nber_w6257.pdf |
| ABT lower/upper/actual execution times (transcribed, WP p. 13, PDF page 17) | same | "[quote removed: 21 words]" | lo_mackinlay_zhang_nber_w6257.pdf |
| One-tick price change moves survival a lot (transcribed, WP p. 32, PDF page 36) | same | "[quote removed: 35 words]" | lo_mackinlay_zhang_nber_w6257.pdf |
| Generalized gamma AFT fits well (transcribed, WP p. 33, PDF page 37) | same | "[quote removed: 18 words]" | lo_mackinlay_zhang_nber_w6257.pdf |
| MMW virtual fill rule tracks queue ahead | Maglaras, Moallemi, Wang 2021 WP, sec. 4.2 | [quote removed: 18 words] | maglaras_moallemi_wang_2021_deeplob.txt |
| MMW sample design | same, sec. 5.1 | "For each trading day, 1000 synthetic limit orders are simulated at times chosen uniformly" | maglaras_moallemi_wang_2021_deeplob.txt |
| MMW threshold chosen on the test set | same, sec. 6.4 | "implementation shortfall empirically over the test data set." | maglaras_moallemi_wang_2021_deeplob.txt |
| MMW RNN AUC at 1/5/10 min | same, Table 6 | "RNN              0.72      0.67      0.66" | maglaras_moallemi_wang_2021_deeplob.txt |
| Fast fills inside spread mean favourable move | Arroyo et al. 2023, sec. 5 | [quote removed: 19 words] | arroyo_etal_2023_survival.txt |
| Arroyo training window | same, sec. 7 | [quote removed: 18 words] | arroyo_etal_2023_survival.txt |
| Arroyo hypothetical orders placed last in queue | same, sec. 5.1 | [quote removed: 18 words] | arroyo_etal_2023_survival.txt |
| State-dependent extension of CST fill probabilities | Lokin, Yu 2026, abstract | "including the probability of a mid-price change, the fill probabilities of orders placed at the" | fill_prob_state_dependent_2024.txt |
| FIFO definition | CME Client Systems Wiki | "The FIFO algorithm uses price and time as the only criteria for filling an order." | cme_supported_matching_algorithms.txt |
| Pro-rata rounding | same | "All fills are rounded down to the nearest integer (which may be zero)." | cme_supported_matching_algorithms.txt |
| 2-lot minimum in Allocation | same | [quote removed: 17 words] | cme_supported_matching_algorithms.txt |
| Allocation applies to SOFR futures | same | [quote removed: 17 words] | cme_supported_matching_algorithms.txt |
| MES is FIFO | CME Micro E-mini FAQ (Wayback 2025-11-16) | [quote removed: 16 words] | cme_micro_emini_faq_wayback.html/.txt |
| FIFO product examples and volume share (vendor) | Databento blog | "Popular products: ES, NQ, ZN, ZF, ZB, CL outrights" ; "Volume: 70.3%" | databento_cme_matching_blog.txt |
| Cloud GPU price | Lambda pricing page | "NVIDIA A10 24 GB 30 226 GiB 1.3 TiB SSD $1.29" ; "plus applicable sales tax/VAT/GST" | lambda_pricing.html/.txt |
| Fast market making weakly profitable | Wyart et al. 2008 | "2.64. Hence, fast market making strategies are on average weakly profitable on" | wyart_etal_2008_spread_impact_vol.txt |
| Fast MM profitable despite long-run cost | same, intro | "We show in particular that fast market making strategies can be profitable even" | wyart_etal_2008_spread_impact_vol.txt |
| Latency erodes imbalance value | Lehalle, Mounjid 2018 | "by latency: being able to predict future liquidity consuming flows is of less use if" | lehalle_mounjid_latency.txt |
| Faster agent profits more | same, sec. 4.2 | "two agents act optimally according the same criterion, the faster will have more profits than" | lehalle_mounjid_latency.txt |
| HF prop traders fill at small imbalance | same, sec. 5 | "frequency proprietary traders (HFPT), we see that HFPT achieve to buy via limit orders when" | lehalle_mounjid_latency.txt |
| Lehalle-Mounjid sample | same, sec. 5 | [quote removed: 16 words] | lehalle_mounjid_latency.txt |
| Relative latency explains HFT performance | Baron et al. 2019, abstract | "measures of latency and find that differences in relative latency account for large differences in" | baron_etal_2019_hft_risk_return.txt |
| Fastest earn higher passive realized spread | same, intro | "dimensions. The fastest firms earn a higher realized spread when trading passively, consistent with" | baron_etal_2019_hft_risk_return.txt |
| Same findings in E-mini S&P 500 futures | same, footnote [quote removed: 21 words] ; "sizes and lower trading volumes. Nevertheless, we generate similar findings (e.g., high industry concentration," | baron_etal_2019_hft_risk_return.txt |
| TQP book has a market-making profitability chapter | Crossref metadata | "The Profitability of Market-Making \| 319-332" | bouchaud_tqp_crossref_chapters.txt |

End of C2_LOB. Finished 2026-10-21 PDT (time of last write in log.tsv).

##### Corrections after review (Stage E.28, MathReviewer G3)

- MG3-01: sec. 2.2 CdL eq. (5) now carries the reviewer's flag (eq. 5 inconsistent with eqs. 3-4; exponential tail, finite mean; not used by any pilot quantity). The rate is written "0.02 per unit time" instead of "0.02/s" because of MG3-07.
- MG3-02: secs. 5.3 and 5.8 now state that the slides fit on the first trading day of March 2011 and compare with month-average (and 3-day) mid changes; the calibration day is inside the validation month.
- MG3-03: sec. 7.2 lognormal limit changed from kappa -> 0 to kappa -> infinity, with the WP misprint noted.
- MG3-04: sec. 10.2 now R_1 = S/(2 lambda_inf), lambda_inf = 1/(1 - C_1); R_1 = S/2 only when C_1 = 0.
- MG3-07: sec. 2.5 "per second" removed from the CdL example (source gives no unit); also marks the t^-2 tail as the eq. (5) claim.
- MG3-11: sec. 6.3 -11.5% relabelled as the non-HFT coefficient for changes in Front-of-Queue Depth (HFTs -42.0%); -2.2% is the level.
- MG3-12: sec. 8.8 "six tickers" changed to "nine tickers".


### 2.4 Stochastic optimal control, HJB, market making and execution

Source file: reports/stage_e28_briefs/C2_Control.md.

#### C2 Control: stochastic optimal control, HJB, market making and execution

Stage E.28 methods brief, deep-dive section C2. Worker: C2_Control (Opus 5.5). Written 2026-10-21 from
02:30 PDT. Pages: reports/stage_e28_briefs/pages/C2_Control/ (log.tsv lists every fetch). Scripts and
their outputs: reports/stage_e28_briefs/work/C2_Control/ (C2_examples.py, C2_examples_out.txt,
C2_threshold.py, C2_threshold_out.txt). No market data was read. Every number in a worked example is
either an assumption (labelled "assumed") or arithmetic on one; none is a measurement of MES or ES.

Conventions used throughout
- Prices in ticks, time in seconds, unless stated. MES tick = 0.25 index points = USD 1.25 (CME page,
  cme_mes_specs_wayback.txt: [quote removed: 23 words] Round-turn costs are the program's own table
  (rules/products.py line 154: MES 122 cents, line 153: ES 378 cents; source named there as Topstep's
  commission table). I did not re-verify those costs in this section.
- s = mid (or reference) price; x = cash; q = signed inventory in contracts; t = time; T = horizon;
  delta^b = s - p^b (distance of my bid below mid), delta^a = p^a - s (distance of my ask above mid);
  lambda(delta) = Poisson rate at which a resting order at distance delta gets filled; gamma = risk
  aversion; sigma = volatility of the mid in ticks per sqrt(second).
- "[unverified]" marks a claim I could not confirm from fetched full text, with the reason.

Bottom line up front (details and sources in the sections): these models are inventory-risk policies
built on an assumed exogenous fill process. Where the fill process is independent of future prices (the
A-S and GLFT assumption), the spread is free money and the control only trades mean for variance. On
real large-tick books, fills are correlated with adverse price moves, queue position decides whether a
fill happens at all, and the tick grid collapses the continuous optimal quote onto two or three discrete
choices. For a 1-lot MES trader at tens of milliseconds, the published evidence and the fee arithmetic
(MES round-turn cost is 97.6% of one tick) say the models give no edge by themselves. Their usable
content for this program is (a) a clean language for pre-registering a passive policy, (b) the
fill-intensity and markout measurements the pilot will make, and (c) one testable profitability
criterion (Gao and Wang 2020) that the pilot can evaluate directly.

---

##### 1. Dynamic programming and the Hamilton-Jacobi-Bellman (HJB) equation

###### 1.1 Core idea in plain words
You control something over time (here: where to put your bid and ask) and are scored at the end (here:
utility of final wealth). Dynamic programming says: the best you can do from today equals the best
single small step you can take now, followed by playing optimally from wherever that step leaves you.
Write that statement for an infinitesimal step and you get a partial differential equation for the
"value function" V (the best achievable expected score from each state). That equation is the HJB
equation. Solving it gives V; the control that attains the maximum inside the equation is the optimal
policy, as a function of the state (a feedback rule).

###### 1.2 Derivation summary (the market-making case)
State Z_t = (t, x, s, q). Controls (delta^b_t, delta^a_t). Assumptions (those of Avellaneda and Stoikov
2008, and of Gueant, Lehalle and Fernandez-Tapia 2013):
- A1. The mid follows an arithmetic Brownian motion, dS = sigma dW (A-S eq. 2.1).
- A2. My bid is hit by a counting process N^b with intensity lambda^b(delta^b); my ask is lifted by
  N^a with intensity lambda^a(delta^a); both decreasing in the distance; each fill is one unit; the
  counting processes are independent of W (GLFT state this explicitly: "the point processes
  (independent of (Wt )t )", gueant_lehalle_ft_2013.txt line 181).
- A3. Two fills in the same dt have probability O(dt^2); quotes can be changed continuously at no cost.
- A4. Objective: maximize E[U(X_T + q_T S_T)], with U(w) = -exp(-gamma w) (CARA).

Value function: V(t, x, s, q) = sup over admissible quote processes of E_t[ U(X_T + q_T S_T) ].

Bellman principle over [t, t+dt]: V(t, z) = sup_{delta} E[ V(t+dt, Z_{t+dt}) ].
Expand the right-hand side over dt, using three possible events:
- No fill (probability about 1 - (lambda^b + lambda^a) dt): only s moves. By Ito's lemma,
  E[V(t+dt, x, s+dS, q)] = V + (dV/dt + (1/2) sigma^2 d2V/ds2) dt + o(dt).
- Bid filled (probability lambda^b(delta^b) dt): I buy one unit at s - delta^b, so x -> x - s + delta^b
  and q -> q + 1. Change in V: V(t, x - s + delta^b, s, q+1) - V(t, x, s, q).
- Ask filled (probability lambda^a(delta^a) dt): x -> x + s + delta^a, q -> q - 1.
Subtract V from both sides, divide by dt and let dt -> 0:

  dV/dt + (1/2) sigma^2 d2V/ds2
    + max_{delta^b} lambda^b(delta^b) [ V(t, x - s + delta^b, s, q+1) - V(t, x, s, q) ]
    + max_{delta^a} lambda^a(delta^a) [ V(t, x + s + delta^a, s, q-1) - V(t, x, s, q) ] = 0,
  with terminal condition V(T, x, s, q) = -exp(-gamma (x + q s)).

This is exactly the equation printed by A-S (avellaneda_stoikov_2008.txt lines 296-310: "[quote removed: 19 words]", Greek transliterated).
Each bracket is "rate of an event times the value jump it causes": that is the generic HJB term for a
controlled jump process. Rigor (existence, the "verification theorem" that a smooth solution of the HJB
really is the value function) is what GLFT added for the bounded-inventory version [quote removed: 21 words] gueant_lehalle_ft_2013.txt lines 120-121).

###### 1.3 The one-line first-order condition behind every formula below
With CARA utility the value function factors as V = -exp(-gamma (x + theta(t, s, q))) (the A-S
"ansatz", eq. 3.2). Substituting, each max term becomes, with p := the inventory-dependent "reservation
offset" (for the bid, p = theta(q) - theta(q+1) + s, measured from the mid):

  max over delta of  lambda(delta) * [1 - exp(-gamma (delta - p))] / gamma.

For an exponential fill rate lambda(delta) = A exp(-k delta), set the derivative to zero:
  -k e^{-k delta} [1 - e^{-gamma(delta - p)}] + e^{-k delta} gamma e^{-gamma(delta - p)} = 0
  => e^{-gamma(delta - p)} = k / (k + gamma)
  => delta* = p + (1/gamma) ln(1 + gamma/k).
So the optimal distance = (inventory-driven reservation offset) + (a constant "liquidity" half-spread
(1/gamma) ln(1 + gamma/k), which tends to 1/k as gamma -> 0). This is A-S eq. (3.6) specialised to the
exponential rate (there, ln(1 - gamma lambda/lambda') with lambda/lambda' = -1/k gives ln(1 + gamma/k)).
The risk-neutral case (gamma -> 0, the Cartea-Jaimungal "Model B") gives delta* = p + 1/k
(gueant_2017_optimal_mm.txt lines 462-465, which give for xi = 0 the condition p = delta*(p) + Lambda(delta*)/Lambda'(delta*) [rendered from the PDF layout],
and Lambda/Lambda' = -1/k for the exponential).

###### 1.4 Data, outputs, compute
- Data: none by itself; it is a solution method. The data needs come from the parameters of each model
  (sections 3 to 9).
- Decides: a feedback policy (quote distances as a function of time-to-horizon and inventory).
- Compute: for these models the HJB reduces to a small system of ordinary differential equations in t,
  one per inventory level (GLFT Proposition 1; Gueant 2017 eq. 3.9). With |q| <= Q that is 2Q+1
  equations: Q = 50 is 101 equations, solvable in milliseconds on the laptop. Only the high-dimensional
  order-book versions (section 8.4) need heavy numerics.

###### 1.5 Testable hypothesis, evidence, verdict
Not a hypothesis-bearing method by itself. Verdict at the end (section 11).

---

##### 2. Ho and Stoll (1981): the monopolistic dealer under transaction and return uncertainty

Source status: the original (Journal of Financial Economics 9(1), 47-73) was not retrievable (no open
copy found; a search on 2026-10-21 returned only citations). Everything below comes from two secondary
descriptions with full text on disk: Avellaneda and Stoikov's introduction, and the review section of
arXiv 1512.08866 (multiple_dealers_2015_review.txt). The original's equations are [unverified].

###### 2.1 Core idea
A single dealer posts a bid and an ask around a "true" price he takes as given. Buyers and sellers
arrive as Poisson processes whose rates fall as his fees (half-spreads) rise. He holds an inventory
whose value is risky, and chooses the fees to maximize expected utility of terminal wealth over many
periods. The result: the spread compensates for the risk of carrying inventory, and the quotes shift
with the inventory he holds. A-S describe it: [quote removed: 30 words] (avellaneda_stoikov_2008.txt lines 39-41).

###### 2.2 Key equations (as reported by the secondary source)
From multiple_dealers_2015_review.txt lines 149-200:
- Order flow: dq^a = 1{a market buy arrives} Q lambda^a dt, dq^b = 1{a market sale arrives} Q lambda^b dt
  (Q = order size; lambda^a, lambda^b = arrival intensities, which "depend on the dealer's selling fee
  and buying fee", and the review says Ho and Stoll assume "a linear demand relation", lines 79-80).
- Quotes: p^b = p - b and p^a = p + a, with p the dealer's view of the true price and a, b the fees.
- Accounts: dF = r F dt - (p - b) dq^b + (p + a) dq^a (cash); dI = r_I I dt + p dq^b - p dq^a + I dZ_I
  (inventory, with return noise dZ_I); dY = r_Y Y dt + Y dZ_Y (base wealth).
- Objective: maximize E_t[U(W_T)], W_T = F_T + I_T + Y_T.
The solution method is the same dynamic programming argument as section 1.2; A-S say [quote removed: 29 words] (avellaneda_stoikov_2008.txt lines 296-298).

###### 2.3 Data needs and what it decides
Needs the arrival rates as a function of the fee, a return variance, and a utility. A monopolist dealer
sets the price of immediacy; a retail participant in a CME central limit order book does not, so the
model's decision variable (the fee level) does not exist for us in that form. One-contract mbp-10/mbo
data would let one estimate "arrival rate versus distance from mid" (section 9), which is the modern
replacement for the linear demand curve.

###### 2.4 Worked example, hypothesis, compute
No separate example: its modern form is A-S (section 3). No separate hypothesis. Compute: trivial.

###### 2.5 Evidence at retail scale
Historical foundation only. A-S cite an empirical inventory effect in AMEX options quotes (Ho and Macris)
[quote removed: 20 words] (lines 41-43); that is evidence that dealers skew quotes with inventory, not that skewing
earns money for a small participant. No out-of-sample or retail evidence found.

---

##### 3. Avellaneda and Stoikov (2008): reservation price and optimal spread

File: avellaneda_stoikov_2008.txt (the October 2006 draft hosted on Stoikov's Cornell page; the
published version is Quantitative Finance 8(3), 217-224, 2008, as cited in guilbaud_pham_2013.txt
references). Equation numbers below are the draft's.

###### 3.1 Core idea in plain words
Two steps. First, ask: "[quote removed: 18 words]" That subjective value is the reservation (indifference) price r; it sits below the mid when
you are long (you want to sell) and above it when short. Second, place your bid and ask around r, at a
distance that trades off "closer quotes fill more often" against "closer quotes earn less per fill". The
paper's own summary: [quote removed: 48 words] (lines 64-68).

###### 3.2 Key equations
Model: dS = sigma dW (2.1); fills at Poisson rate lambda(delta), derived as lambda(delta) = A exp(-k delta)
(2.11) from a power-law market-order size density f(x) ~ x^(-1-alpha) and a log impact Delta p ~ ln Q,
with A = Lambda/alpha and k = alpha K, where Lambda is the frequency of market orders and K the
impact-scale constant (lines 260-277: "where A = Lambda/alpha and k = alpha K", Greek transliterated).

Frozen-inventory value (no trading): v(x, s, q, t) = -exp(-gamma x) exp(-gamma q s)
exp(gamma^2 q^2 sigma^2 (T - t)/2) (2.3). The reservation bid r^b solves v(x - r^b, s, q+1, t) = v(x, s,
q, t) (2.4); the reservation ask solves v(x + r^a, s, q-1, t) = v(x, s, q, t) (2.5). Solving with (2.3):

  r^a = s + (1 - 2q) gamma sigma^2 (T - t)/2,   r^b = s + (-1 - 2q) gamma sigma^2 (T - t)/2   (2.6, 2.7)
  reservation price r(s, q, t) = s - q gamma sigma^2 (T - t).

Terms: gamma (1/price unit) = CARA risk aversion; sigma^2 (T - t) = variance of the mid over the
remaining horizon; q gamma sigma^2 (T-t) = the price concession that makes holding q more units
acceptable.

With trading, the HJB of section 1.2 holds; the ansatz u = -exp(-gamma x) exp(-gamma theta(s, q, t))
(3.2) gives the theta-equation (3.3), and the optimal distances (3.6)-(3.7). Expanding theta to second
order in q and linearising the arrival term (3.10)-(3.16) gives theta^1 = s and theta^2 =
(1/2) sigma^2 gamma (T - t), hence the famous approximate solution (lines 432-442):

  r(s, t) = s - q gamma sigma^2 (T - t)                                         (3.17)
  delta^a + delta^b = gamma sigma^2 (T - t) + (2/gamma) ln(1 + gamma/k)          (3.18)

quoted symmetrically around r. Note what is absent: A, the overall fill frequency, does not enter the
approximate quotes; and the spread does not depend on q [quote removed: 19 words] lines 408-409).

###### 3.3 Data needs; is one contract's 4-12 months enough?
Parameters: sigma (from mid changes), A and k (fill rate versus distance), gamma (chosen, not
estimated), T (chosen). For one CME contract: sigma is easy from any schema. A and k need, for each
distance delta, how often a resting order at that distance would have been filled. tbbo gives every
trade with the BBO just before it ("provides every trade event alongside the BBO immediately before the
effect of each trade", databento_tbbo.txt), enough for the A-S/hftbacktest "did a trade reach my price"
proxy. mbp-10 adds the visible queue ahead at each of ten levels ("every order book event across the top
ten price levels", databento_mbp10.txt), needed for a queue-aware fill estimate. mbo gives exact queue
position [quote removed: 16 words]
databento_queue_position.txt). Four months of MES gives tens of thousands of trades per day [unverified:
volume not measured here], ample for A and k; the binding constraint is not the sample but the model's
fit to a one-tick book (section 8).

###### 3.4 What it decides
A feedback rule: bid = r - spread/2, ask = r + spread/2, as functions of (q, T - t). It estimates nothing
about future prices: the mid has zero drift by assumption ("our agent has no opinion on the drift or any
autocorrelation structure for the stock", lines 91-93).

###### 3.5 Worked examples (C2_examples.py, output in C2_examples_out.txt)
(a) Reproducing the paper. Parameters from lines 463-464: s = 100, T = 1, sigma = 2, gamma = 0.1, k = 1.5.
At t = 0, q = 0:
  gamma sigma^2 (T - t) = 0.1 x 4 x 1 = 0.400
  (2/gamma) ln(1 + gamma/k) = 20 x ln(1.0667) = 20 x 0.06454 = 1.2908
  spread = 1.6908; bid = 99.1546, ask = 100.8454.
With q = +1: r = 100 - 1 x 0.1 x 4 x 1 = 99.60, so bid 98.7546, ask 100.4454 (the ask moves toward the
mid to shed the long). The paper's Table 1 lists "Spread 1.29" for gamma = 0.1, and 1.33 and 1.15 for
gamma = 0.01 and 0.5; those match the constant term alone: 200 ln(1 + 0.01/1.5) = 1.329 and
4 ln(1 + 0.5/1.5) = 1.151. So the tabulated "spread" is the horizon-independent part; the
gamma sigma^2 (T-t) part adds 0.4 at t = 0 and shrinks to 0 at T. (My reading of the table; the paper
does not say so explicitly.)

(b) MES-like units (all assumed, not measured): sigma = 1.0 tick/sqrt(s), k = 1.5 per tick,
gamma = 0.01 per tick, T - t = 600 s.
  inventory term gamma sigma^2 (T - t) = 0.01 x 1 x 600 = 6.0 ticks
  constant term (2/gamma) ln(1 + gamma/k) = 200 x ln(1.00667) = 1.329 ticks
  spread = 7.33 ticks; with q = +1, r - s = -6.0 ticks and delta^a = -2.34 ticks (a negative distance:
  the "limit" ask would sit 2.3 ticks below the mid, i.e., cross the market).
The approximation (3.17)-(3.18) is therefore unusable at realistic horizons for a futures contract: a
single contract moves the reservation price six ticks. GLFT show the cause (the expansion in q is poor
away from T) and fix it with inventory bounds; section 4.5 recomputes this case with their exact
solution and gets sensible quotes.

###### 3.6 Turning the pilot into a pre-registerable test
A-S makes no claim of predictive edge; its money comes from assumption A2 (fills independent of the next
price move). The pilot can test that assumption directly.
- Hypothesis H-AS0 (assumption check, not a strategy): for a simulated 1-lot passive order resting at
  the best bid or ask, the mean mid-price markout after fill, signed in my favour, is zero at 1, 10 and
  60 s (A-S assumption) against the alternative that it is negative (adverse selection).
- Statistic: mean markout m_h = (1/n) sum_i side_i x (mid_{t_i + h} - fill price_i), in ticks, with a
  t-statistic clustered by day (or Newey-West over the fill sequence), one per horizon.
- Sample: under a random-walk mid the per-fill markout s.d. at horizon h is about sigma sqrt(h). With
  sigma = 1 tick/sqrt(s) (assumed) the 10 s s.d. is 3.2 ticks; detecting a mean of -0.25 tick at t = 3
  needs n = (3 x 3.2 / 0.25)^2 = 1,475, about 1,450 fills (1,440 with the unrounded s.d. 3.162). Four months should provide that [unverified until the
  pilot counts fills].
- Trial count: this selects no rule, so I would not count it in N; that is the lead's decision. If it
  is counted, it is 3 configurations (three horizons) or 1 if a single primary horizon is declared.
- A strategy-level hypothesis (H-AS1: inventory-skewed quoting at touch versus symmetric quoting) is in
  section 4.6, because on a one-tick book only the GLFT bounded-inventory version gives usable quotes.

###### 3.7 Compute
The closed form is a few floating-point operations per quote update: microseconds on the laptop. The
calibration is a pass over the trades (section 9). No GPU. No need for a bigger machine.

###### 3.8 Evidence: does it work at retail scale and latency?
- The paper itself tests only on simulated data in which A2 holds by construction, and even there the
  inventory policy earns less on average than the symmetric benchmark: Table 1 (gamma = 0.1),
  "Inventory 1.29 62.94 5.89" versus "Symmetric 1.29 67.21 13.43" (profit, s.d. of profit); for
  gamma = 0.5, 33.92 versus 66.20 (lines 528-560). The paper: "the inventory strategy obtains a P&L
  profile with a much smaller variance" (lines 525-526). So the method's product is variance reduction.
- Falces Marin, Diaz Pardo de Vera and Lopez Gonzalo (2022, PLOS ONE), backtest on 30 days of BTC-USD
  L2 data: the Avellaneda-Stoikov model with genetically tuned parameters (AS-Gen) had a negative daily
  Sharpe ratio on 28 of 30 test days, mean -0.24 (my count from their Table 2, falces_marin_2022_plosone.txt
  lines ~1196-1232: "Mean -0.43 -0.36 -0.24 -0.11 -0.13" for FOIC, LIIC, AS-Gen, Alpha-AS 1, Alpha-AS 2).
  Even the RL-improved variants had negative mean daily Sharpe. Crypto, not CME; but it is a
  cost-inclusive out-of-sample test of the method and it is negative.
- Gueant (2017) on applicability: "[quote removed: 60 words] (gueant_2017_optimal_mm.txt
  lines 169-171). MES and ES are large-tick books; the same objection applies.
- hftbacktest (open-source practitioner documentation) runs the GLFT closed form, the A-S family's
  descendant, on Binance futures with a maker rebate: "Improved, but even when accounting for rebates,
  it can only achieve breakeven at best" and "it's evident that profits are generated through rebates"
  (hftbacktest_glft_tutorial.txt lines 577, 623). CME offers a retail account no maker rebate; the
  program pays a commission on both sides.

---

##### 4. Gueant, Lehalle and Fernandez-Tapia (2013): inventory limits and closed-form approximations

File: gueant_lehalle_ft_2013.txt (arXiv 1105.3115v5, July 2012 draft; published in Mathematics and
Financial Economics 7(4), 2013 [venue from my knowledge, not from the fetched text: unverified]).

###### 4.1 Core idea
Same market as A-S, plus a hard inventory limit: at q = +Q the market maker stops bidding, at q = -Q he
stops offering ("we add a bound Q to the inventory ... will never set a bid quote", lines 216-222). With
that bound and exponential fill rates the HJB becomes a finite linear ODE system, solved exactly by a
matrix exponential, and as T grows the quotes converge to time-independent values with a simple closed
form. The paper shows the [quote removed: 31 words]"
(lines 391-394).

###### 4.2 Key equations
Change of variables (Proposition 1, lines 300-313): u(t, x, q, s) = -exp(-gamma (x + q s)) v_q(t)^(-gamma/k),
where v = (v_{-Q}, ..., v_Q) solves the linear system
  dv_q/dt = alpha q^2 v_q - eta (v_{q-1} + v_{q+1})   (|q| < Q; one neighbour only at q = +/-Q),
  v_q(T) = 1,   alpha = (k/2) gamma sigma^2,   eta = A (1 + gamma/k)^(-(1 + k/gamma)).
In matrix form v(t) = exp(-M (T - t)) 1, with M tridiagonal: diagonal alpha q^2, off-diagonals -eta
(lines 320-353). Optimal quotes (Theorem 1, lines 360-381):
  delta^b*(t, q) = (1/k) ln( v_q(t) / v_{q+1}(t) ) + (1/gamma) ln(1 + gamma/k),   q != Q
  delta^a*(t, q) = (1/k) ln( v_q(t) / v_{q-1}(t) ) + (1/gamma) ln(1 + gamma/k),   q != -Q
Terms: alpha measures inventory risk per unit time (variance sigma^2 times risk aversion, scaled by k);
eta measures how much fill opportunity there is (A, discounted by the risk-adjusted liquidity factor).
The ratio v_q/v_{q+1} is the inventory skew; the last term is the constant from section 1.3.

Closed-form asymptotic approximation (the display at lines 612-630): replacing the
discrete eigenvector by a Gaussian exp(-(1/2) sqrt(alpha/eta) q^2),
  delta^b*(q) ~ (1/gamma) ln(1 + gamma/k) + ((2q + 1)/2) sqrt( (sigma^2 gamma / (2 k A)) (1 + gamma/k)^(1 + k/gamma) )
  delta^a*(q) ~ (1/gamma) ln(1 + gamma/k) - ((2q - 1)/2) sqrt( same )
  spread psi*  ~ (2/gamma) ln(1 + gamma/k) + sqrt( (sigma^2 gamma / (2 k A)) (1 + gamma/k)^(1 + k/gamma) ).
hftbacktest writes the same thing as c1 = (1/gamma) ln(1 + gamma/k) (per unit size) and c2 = the square
root, so that half-spread = c1 + sigma c2/2 and skew = sigma c2 per unit of inventory
(hftbacktest_glft_tutorial.txt lines 67-75). Unlike A-S, the inventory skew now scales with
sigma / sqrt(A k), so a liquid market (large A) means small skews, which is the economically right sign.

###### 4.3 Data needs
As A-S: sigma, A, k from data; gamma and Q chosen. GLFT add the practical caveat: "A and k have to depend
at least on the actual market bid-ask spread" (lines 1281-1283). On MES the spread is one tick almost
always [unverified here; the pilot will measure], so conditioning on spread mostly means conditioning on
the rare wide-spread moments. One contract's tbbo is enough for the trade-through proxy; mbp-10 or mbo
for queue-aware fills.

###### 4.4 What it decides
Exact optimal quotes for each inventory level within [-Q, Q] and each time to horizon; plus the
stationary closed form for long horizons.

###### 4.5 Worked examples (C2_examples.py)
(a) The paper's Figure 1 parameters (lines 434-435): sigma = 0.3 tick/sqrt(s), A = 0.9 /s, k = 0.3 /tick,
gamma = 0.01 /tick, T = 600 s; I assumed Q = 10 (the caption lines I read do not state Q).
  alpha = (0.3/2) x 0.01 x 0.09 = 0.000135;  eta = 0.9 x (1 + 0.0333)^(-(1 + 30)) = 0.9 x 0.3619 = 0.3257
  c1 = 100 x ln(1.0333) = 3.279 ticks;  root term (sigma included) = sqrt(0.09 x 0.01 / (2 x 0.3 x 0.9)
  x 1.0333^31) = sqrt(0.001667 x 2.764) = 0.068 tick
  q = 0: exact delta^b = delta^a = 3.324 ticks; approximation 3.279 + 0.5 x 0.068 = 3.313 ticks
  (C2_examples_out.txt). q = 5: exact (3.848, 2.840) versus
  approximation (3.652, 2.974). With Q = 10 the exact q = 5 quotes differ from the approximation by 0.2 and 0.13 tick; the
  difference comes from the inventory bound (Q = 20 gives 3.654/2.972, equal to the approximation to 3 d.p.).
  The approximation is the Q -> infinity limit. Gueant (2017) makes the matching remark for the bounded case
  ("the closed-form approximations are satisfactory for small values of the inventory",
  gueant_2017_optimal_mm.txt line 2331).
(b) MES-like (assumed sigma = 1.0 tick/sqrt(s), A = 0.5 /s, k = 1.5 /tick, gamma = 0.01, T = 600 s).
  alpha = 0.75 x 0.01 x 1 = 0.0075;  eta = 0.5 x (1.00667)^(-151) = 0.1833.
  Q = 1 (a 1-lot trader): flat, delta^b = delta^a = 0.905 tick; long one, delta^a = 0.424 tick and no bid.
  Q = 3: flat 0.746; q = +1: (0.920, 0.583); q = +2: (1.171, 0.409).
  Compare A-S section 3.5(b), which put the ask 2.3 ticks through the mid for q = +1: the bound fixes it.
(c) The tick grid. On a one-tick-wide book the only passive distances are 0.5, 1.5, 2.5 ... ticks from
the mid (you cannot improve inside a one-tick spread). Rounding as GLFT do in their backtest ("we
decided to round the optimal quotes to the nearest tick", lines 1272-1273): 0.905 -> 0.5 (|0.905 - 0.5| =
0.405 < |1.5 - 0.905| = 0.595), and 0.424 -> 0.5. So for a 1-lot trader the exact optimal control
becomes: join the best bid and best ask when flat; when long one, offer at the best ask only; when short
one, bid at the best bid only. That is a position cap, nothing more. The quote moves one tick behind the
touch only when delta* exceeds 1.0 tick: with A = 0.5, k = 1.5, sigma = 1.0 the exact bounded solution needs gamma >= 0.13 (Q = 1) to 0.19 (Q = 3) per tick;
with sigma = 0.5, gamma >= 0.79 to 0.95; with A = 0.1, gamma >= 0.022 to 0.035 (REV_G4_control_check_out.txt).
(The large-Q approximation gives 0.31, 1.78 and 0.052.) So the whole continuous (gamma, Q) family maps onto a handful of discrete
policies: {touch, one tick behind} on the entry side, times Q in {1, 2, 3, ...}.

###### 4.6 Pre-registerable hypothesis from the pilot
- H-GLFT1: a 1-lot discrete GLFT policy (join the touch on both sides when |q| < Q; quote only the
  unwinding side at |q| = Q; flatten at session end) has positive mean daily net P&L on the contract,
  where fills come from a queue-aware replay of the pilot's mbp-10 or mbo data (an order joins at the
  back of the visible queue and fills only after the queue ahead is consumed by trades; cancellations
  ahead advance it pro rata, or exactly with mbo).
- Statistic: mean daily net P&L (after the program's round-turn cost per completed round trip),
  day-level t-statistic (days are close to independent after the flat-at-close rule); report also the
  per-fill 1/10/60 s markouts so the P&L can be decomposed into spread captured, adverse selection and
  fees.
- Sample: about 80 RTH days in four months. For a day-level t > 3 with 80 days the daily Sharpe must be
  at least 3/sqrt(80) = 0.335, i.e. an annualized Sharpe near 0.335 x sqrt(252) = 5.3. Only an edge that
  large is detectable from the pilot window; a smaller real edge would need a longer purchase. Fees set
  the bar: per fill, MES earns half a tick (USD 0.625) minus half the round-turn cost (USD 0.61) = USD
  0.015 = 0.012 tick before any adverse selection; ES earns USD 6.25 - 1.89 = USD 4.36 = 0.349 tick
  (C2_examples_out.txt section 5). Any adverse markout larger than 0.012 tick makes MES passive making
  a loser; ES has thirty times the margin in tick terms.
- Trial count: Q in {1, 2, 3} times entry side {touch, one tick behind} = 6 configurations if all are
  declared; 1 if the lead declares a single policy (Q = 1, touch) ex ante. Gamma adds nothing beyond
  the policies it maps to, provided the declaration lists the discrete policies rather than gamma
  values.
- Limitations to declare: a replay cannot show the trader's own effect on others' behaviour, and the
  queue model is an assumption; the test is of the policy under that fill model.

###### 4.7 Compute
Exact solution: one (2Q+1) x (2Q+1) matrix exponential per time step, microseconds for Q <= 50. The
replay is the cost: one pass over each day's events. Laptop CPU is sufficient; memory is the limit when
loading a whole day of mbo at once, so stream by day (CLAUDE.md compute rules). No GPU use.

###### 4.8 Evidence
- The paper's only real-data test is one day of one stock with optimistic fills: "we considered the
  case of the French stock France Telecom on March 15th 2012", [quote removed: 22 words] and "We, voluntarily, do
  not give full details about the algorithm based on the model" (lines 1291-1297 and footnote 11). That
  is an illustration, not an out-of-sample test.
- The independence assumption (A2) is stated outright (line 181) and is exactly what fails at the top
  of a large-tick queue (section 6.8, section 8.5).
- hftbacktest's GLFT implementation: breakeven at best even with a 0.005% maker rebate (lines 281, 577).
- The paper says gamma is not estimated but picked: "[quote removed: 20 words]" (lines 1287-1289). A free
  parameter tuned on the test day is a selection that must be counted.

---

##### 5. Gueant (2016), The Financial Mathematics of Market Liquidity (book), with Gueant (2017)

Source status: the book is not open. I have its table of contents (gueant_2016_routledge.txt, line 39)
and the author's 2017 paper "Optimal market making" (arXiv 1605.01862, gueant_2017_optimal_mm.txt), which
generalises the book's market-making chapter. Statements about the book's text beyond its contents
list are [unverified].

###### 5.1 Core idea and contents
The book builds one framework, starting from Almgren-Chriss execution and ending with market making.
Contents (Routledge page): Part II "[quote removed: 32 words]", Part III (block trades, option hedging with
execution costs, share buy-backs), and Part IV "[quote removed: 16 words]". The 2017 paper does three useful things:
(i) it allows general intensity functions Lambda(delta), not only exponential; (ii) it shows the
CARA objective (Model A) and the risk-neutral objective with a running inventory penalty used by
Cartea and Jaimungal (Model B) lead to the same family of ODEs; (iii) it gives closed-form
approximations for both, and multi-asset versions.

###### 5.2 Key equations (Gueant 2017)
Model A: maximize E[-exp(-gamma (X_T + q_T S_T - l(|q_T|)))]. Model B: maximize
E[X_T + q_T S_T - l(|q_T|) - (1/2) gamma sigma^2 integral_0^T q_t^2 dt] (lines 310-322); l is a
terminal liquidation penalty. Both reduce to (eq. 3.9, lines 428-436)
  0 = d theta/dt(t, q) - (1/2) gamma sigma^2 q^2 + 1{q<Q} H^b_xi( (theta(t,q) - theta(t,q+Delta))/Delta )
      + 1{q>-Q} H^a_xi( (theta(t,q) - theta(t,q-Delta))/Delta ),   theta(T, q) = -l(|q|)
(the sign convention in the PDF has the time derivative with a minus sign and the H terms with minus
signs; I rewrote it with the same content), where H_xi(p) = sup_delta Lambda(delta)(1 - exp(-xi Delta
(delta - p)))/xi, xi = gamma for Model A and xi = 0 (limit) for Model B (lines 406-424). The optimal
quote solves the first-order condition of section 1.3 with Lambda general (lines 453-465). Delta is the
order size.

###### 5.3 Data, decisions, compute
Same as section 4, with the advantage that Lambda can be estimated non-parametrically (one rate per
tick distance, section 9) and plugged in directly; no exponential-shape assumption is needed. Compute:
(2Q+1) nonlinear ODEs, solved by explicit Euler backward from T in milliseconds.

###### 5.4 Worked example
For Model B with an exponential Lambda the quote is delta* = 1/k + (theta(q) - theta(q+1)): with
k = 1.5 /tick that is 0.667 tick plus the inventory term, which on a one-tick book again rounds to the
touch when flat (0.667 is closer to 0.5 than to 1.5). Same discrete collapse as section 4.5(c).

###### 5.5 Hypothesis and trial count
None separate from H-GLFT1; Model A versus Model B is a choice of objective, and on a one-tick book both
map to the same few discrete policies. If the lead declares Model B with a non-parametric Lambda, it
adds no configuration beyond the discrete policy list.

###### 5.6 Evidence
Gueant's own statement of the limits (section 3.8 quote, lines 169-171) applies. The 2017 paper's
numerical examples are corporate-bond and CDS-index market making with assumed parameters (lines
2222-2430: "the case of two credit (or CDS) indices"); no out-of-sample P&L test. The book is a
reference text; no evidence of retail profitability found or expected.

---

##### 6. Cartea, Jaimungal and Penalva (2015): market making with adverse selection and alpha signals

Source status: the book (Algorithmic and High-Frequency Trading, Cambridge University Press 2015) is not
open. I have its contents list (cjp_2015_frontmatter.txt) and two open papers by the same authors that
carry the same models with full equations and data: Cartea, Jaimungal and Ricci, "Buy low, sell high"
(SIAM J. Financial Mathematics 2014; the Oxford copy fetched is titled "Algorithmic trading, stochastic
control, and mutually-exciting processes", DOI 10.1137/130911196: cartea_jaimungal_ricci_2018_siamrev.txt),
and Cartea, Donnelly and Jaimungal, "Enhancing trading strategies with order book signals" (Applied
Mathematical Finance 25(1), 2018: cartea_donnelly_jaimungal_2018_obsignals.txt). The book's chapter 10
equations are [unverified]; its contents are: "[quote removed: 33 words] (frontmatter lines 386-397),
and chapter 12 uses order-flow information (lines 573-575).

###### 6.1 Core idea in plain words
A-S and GLFT assume the mid does not care who just traded. Cartea and Jaimungal drop that: some market
orders are "influential" and push the short-term drift of the mid (the "short-term alpha") in their
direction. A passive order that is filled by an influential order is, on average, filled just before the
price moves against it: that is adverse selection. The optimal policy therefore (a) widens or withdraws
the quote on the side that is about to be picked off, (b) leans into the predicted move on the other
side, and (c) still controls inventory. Their stated finding, from simulation: [quote removed: 38 words] (cartea_jaimungal_ricci lines 11-13). In other words, in their own framework the
inventory control alone is not a business; the signal is.

###### 6.2 Key equations
(a) Cartea, Jaimungal, Ricci. Mid: dS_t = (upsilon + alpha_t) dt + sigma dW_t (eq. 1, line 242), upsilon
set to 0. Short-term alpha (Assumption 4, eq. 4, lines 595-600):
  d alpha_t = -zeta alpha_t dt + sigma_alpha dB_t + eps^+ dM^+_t - eps^- dM^-_t
zeta = mean-reversion speed of the alpha; sigma_alpha = its diffusion; M^+ and M^- count influential buy
and sell market orders; eps^+/- = random jump sizes in the drift. Fill probability given an arriving
market order: h(delta; kappa) = e^(-kappa delta) (exponential class, lines 446-449), with kappa itself
random (the book's shape changes). Objective: maximize expected terminal wealth with a running inventory
penalty phi integral q^2 dt and a terminal liquidation penalty (Model B of section 5.2). The optimal
half-spreads expand as (eq. 11, line 729)
  delta^{+/-*}_t = delta_0^{+/-} + alpha_t delta_alpha^{+/-} + eps delta_eps^{+/-} + phi delta_phi^{+/-} + o(.)
so the quote = a base half-spread + a correction proportional to the current alpha + a correction for
the expected impact of the next influential order + an inventory correction. [quote removed: 24 words] (lines 779-782).

(b) Cartea, Donnelly, Jaimungal, at-the-touch version (the one that fits a one-tick futures book).
Volume imbalance (eq. 1, lines 168-171): rho_t = (V^b_t - V^a_t)/(V^b_t + V^a_t) in [-1, 1], with V^b,
V^a the volumes at the best bid and ask. It is cut into n_Z buckets; the state J = (imbalance bucket,
spread in ticks). Controls gamma^+/- in {0, 1}: post (1) or do not post (0) a one-lot order at the best
ask/bid. Cash: dX_t = gamma^+ (S_{t-} + Delta_{t-}/2) dM^+_t - gamma^- (S_{t-} - Delta_{t-}/2) dM^-_t
(Delta = spread). Value function (eq. 8, line 829):
  H(t, x, q, S, J) = sup E[ X_T + q_T (S_T - l(q_T, Delta_T)) - phi integral_t^T q_u^2 du ].
The HJB reduces to an ODE system h(t, q, J), and the optimal control is a comparison (eq. 13a, lines
967-975): post at the ask iff
  Delta/2 - eps^+(J) + Sigma_1^+(t, q, J) > Sigma_0^+(t, q, J)  and q is not at the limit,
where Delta/2 is the half-spread earned on a fill, eps^+(J) is the expected adverse mid move after a buy
market order arrives in state J ("the immediate costs incurred due to adverse selection after having an
LO filled", lines 949-951), and the Sigma terms are the continuation values with and without the fill.
This is the single most useful formula in the section for this program: whether to post is "half-spread
versus expected post-fill markout in the current book state", plus an inventory term.

###### 6.3 Data needs; is one contract enough?
Needs, per imbalance bucket J: market-order arrival rates, the probability a market order fills my
order (queue), and eps(J) = mean mid change after the order (exactly the pilot's conditional markouts).
rho_t needs the best-level volumes, which tbbo gives only at trade times (BBO "immediately before the
effect of each trade") and mbp-10/mbp-1 give continuously. One contract, four months of mbp-10, is
enough to estimate a 3- or 5-bucket table of eps(J) and fill rates; CDJ calibrated on six months and
tested on the next six, per stock (abstract, lines 26-29).

###### 6.4 What it decides
When to post and when to step away, conditioned on the book state and inventory; and in the CJR version
how far from the touch to post.

###### 6.5 Worked example (myopic version of eq. 13a; numbers assumed except fees)
Drop the continuation terms (a myopic agent with zero inventory). Post at the ask iff
half-spread - fee per side - eps^+(J) > 0. On MES, half-spread = 0.5 tick = USD 0.625, fee per side
= USD 0.61 (program table), so the condition is eps^+(J) < 0.012 tick. Suppose (assumed) the pilot
finds, for a passive ask filled by a buy market order, 10 s markouts of -0.40, -0.15 and +0.05 tick in
imbalance buckets "bid-heavy", "neutral", "ask-heavy" (negative = price rose after I sold). Then MES
posts only in the "ask-heavy" bucket, earning 0.05 + 0.012 = 0.062 tick = USD 0.078 per fill there. On ES
the threshold is 0.349 tick, so ES would post in "neutral" (0.349 - 0.15 = 0.199 tick = USD 2.49 per
fill) and "ask-heavy" (0.399 tick), and step away when the book is bid-heavy. The numbers show the
mechanism: the signal's value is the markout difference across buckets, and the fee sets how much of
it is left.

###### 6.6 Pre-registerable hypotheses from the pilot
- H-CJ1 (signal exists): for simulated 1-lot passive fills, the mean 10 s markout differs between the
  extreme imbalance buckets in the direction CDJ report. Statistic: difference of bucket means, t
  clustered by day. Sample: if a third of fills fall in each extreme bucket and the per-fill s.d. is 3.2
  ticks (assumed), a 0.25-tick difference at t = 3 needs about 2 x (3 x 3.2 / 0.25)^2 = 2,950 fills per
  bucket. This is a measurement; whether it counts in N is the lead's decision (I would count it as 1
  if the bucket edges and horizon are declared in advance).
- H-CJ2 (gated policy pays): the policy "[quote removed: 25 words]" has positive mean daily net
  P&L under the queue-aware replay. Statistic and sample as H-GLFT1 (section 4.6), but gating removes
  fills, so the day count needed rises roughly as 1/(fraction of time posted).
- Trial count: n_Z in {3, 5} times a gate threshold in {0, small positive} = 4 configurations, times
  horizons if more than one is used to define the gate. The bucket edges must be declared before
  computing, or each edge choice is another configuration.

###### 6.7 Compute
CDJ's ODE system has (2Q+1) x n_Z x n_Delta states: Q = 1, n_Z = 5, n_Delta = 2 gives 30; Q = 50 gives
1,010; solved by backward Euler in well under a second. CJR's expansion is closed-form given parameters.
Estimating eps(J) is a pass over the fills. Laptop only.

###### 6.8 Evidence (the strongest in this section, and it cuts both ways)
- Naive market making loses: CDJ's "zero-intelligence" strategy (always post both sides) has negative
  annualized Sharpe ratios for all eleven Nasdaq stocks and all inventory limits in Table 2 (for example
  "INTC -20.97 -26.15 ..." and "ORCL -20.24 -28.23 ...", lines 1560-1562), [quote removed: 20 words] (lines
  1538-1539). This is out-of-sample (July to December 2014). It is the cleanest published evidence that
  the inventory-control part alone, on large-tick books, does not earn money.
- With the imbalance signal, out-of-sample Sharpe ratios become large under "always filled at the touch"
  (Table 4, n_Z = 3: e.g. ORCL 11.65 to 34.25 across phi; Table 5, n_Z = 5: 11.75 to 33.29), but the authors themselves flag the bias: [quote removed: 28 words] (lines 1622-1624). With a back-of-queue fill
  probability (Table 7) the Sharpe ratios fall to roughly -5 to +12, and ARCC is negative at every phi
  ("ARCC -4.43 -3.79 -4.75 -5.02 -2.28 -3.34 -4.40 -3.18", line 1706).
- Further assumptions that favour the strategy: zero latency [quote removed: 56 words]"commission", "transaction
  cost" and "exchange fee"[quote removed: 22 words]
- CJR's evidence is simulation only ("We test our model using simulations", lines 187 and 1166), with the
  parameters chosen by the authors (lines 1000-1012).
- Retail relevance: the edge in these papers comes from processing order flow faster than others and
  repositioning before being picked off. CDJ's own latency remark (10 ms for a colocated agent) is below
  the program's tens of milliseconds from the operator's location to Aurora. Baron, Brogaard and Kirilenko find on the
  E-mini [quote removed: 22 words] (baron_brogaard_kirilenko_2014_cftc.txt
  lines 14-15), and that "Small traders experience a much larger loss of -$3.49" per contract over one
  minute when trading with aggressive HFTs (lines 1452-1454). The direction of flow is from slow to fast.

---

##### 7. Almgren and Chriss (2000): optimal execution, mean-variance, the sinh trajectory

File: almgren_chriss_2000.txt (December 2000 version, published in Journal of Risk 3(2), 2000/01; the
venue is from my knowledge, not the fetched text [unverified]).

###### 7.1 Core idea
You must sell X units by time T. Selling fast costs more (temporary impact: your own selling pushes the
price you get down); selling slowly leaves you exposed to price risk for longer. Choose the schedule that
minimises expected cost plus lambda times its variance. With linear impact the answer is a smooth
schedule that decays like sinh, front-loaded when you are risk averse, a straight line (TWAP) when you
are risk neutral.

###### 7.2 Key equations (discrete time, N intervals of length tau = T/N)
Price: S_k = S_{k-1} + sigma tau^(1/2) xi_k - tau g(n_k/tau), with n_k the units sold in interval k and
x_k the units still held. Price received: S~_k = S_{k-1} - h(n_k/tau) (eq. 2). Linear impact:
g(v) = gamma v (permanent, eq. 6) and h(n_k/tau) = eps sgn(n_k) + (eta/tau) n_k (temporary, eq. 7);
eps = fixed cost per unit (half-spread plus fees), eta = temporary impact per unit of trading rate,
gamma = permanent impact per unit sold. Expected shortfall and variance (eqs. 4, 5, 8):
  E(x) = (1/2) gamma X^2 + eps sum|n_k| + (eta~/tau) sum n_k^2,   eta~ = eta - (1/2) gamma tau
  V(x) = sigma^2 sum tau x_k^2.
Minimise U = E + lambda V. Setting dU/dx_j = 0 gives the difference equation
(x_{j-1} - 2 x_j + x_{j+1})/tau^2 = kappa~^2 x_j with kappa~^2 = lambda sigma^2 / eta~ (eq. 16), solved by
  x_j = sinh(kappa (T - t_j)) / sinh(kappa T) * X                    (eq. 17)
  n_j = [2 sinh(kappa tau/2) / sinh(kappa T)] cosh(kappa (T - t_{j-1/2})) X   (eq. 18)
with (2/tau^2)(cosh(kappa tau) - 1) = kappa~^2, and for small tau kappa ~ sqrt(lambda sigma^2 / eta) (eq. 19).
The "half-life" theta = 1/kappa is "the amount of time it takes to deplete the portfolio by a factor of
e" (lines 683-684). Derivation: a quadratic in x minimised by its first-order conditions (lines 589-608),
the discrete analogue of the Euler-Lagrange equation x'' = kappa^2 x.

###### 7.3 Data needs
sigma (any schema); eta and eps from the cost of trading at different speeds, which needs trades and
the book (mbp-10 shows how many contracts sit at each level, so the cost of sweeping n contracts is
directly readable); gamma (permanent impact) from price changes after metaorders, which a single
trader's public data cannot identify well. For a 1-lot trader the inputs are moot (section 7.5).

###### 7.4 What it decides
The execution schedule for a given order size and horizon, and the cost-risk frontier.

###### 7.5 Worked example (ticks, seconds; parameters assumed; C2_examples_out.txt section 8)
(a) Half-lives: with sigma = 1 tick/sqrt(s), eta = 0.05 tick per (contract/s), lambda = 0.1 per
tick-contract: kappa = sqrt(0.1 x 1 / 0.05) = 1.414 /s, theta = 0.71 s: sell almost at once. With
lambda = 1e-4: kappa = 0.0447 /s, theta = 22.4 s. With eta = 5: theta = 224 s.
(b) Schedule: X = 20 contracts, T = 60 s, N = 6, lambda = 1e-3, eta = 5:
kappa~^2 = 1e-3 x 1 / 5 = 2e-4; cosh(kappa x 10) = 1 + 2e-4 x 100/2 = 1.01 -> kappa = 0.01413 /s;
holdings 20.0, 16.09, 12.50, 9.16, 6.01, 2.97, 0.00; trades 3.91, 3.59, 3.34, 3.15, 3.03, 2.97: mildly
front-loaded, close to TWAP because kappa T = 0.85 < 1.
(c) The retail case: X = 1 contract. There is nothing to split; the only decision is "[quote removed: 17 words]". That
decision is the limit-versus-market-order problem of Guilbaud and Pham (section 8.1), not A-C.

###### 7.6 Hypothesis from the pilot
None that bears on edge. The pilot can measure the A-C inputs for later use (the visible depth at each
level gives the sweep cost; 1/10/60 s markouts of aggressive trades give a permanent-impact proxy), but
for one lot the schedule is trivial. Trial count: 0. If the lead wants an unwind rule inside H-GLFT1
(at the inventory cap, cross immediately versus rest at the touch for up to t seconds), each declared
alternative adds 1 configuration.

###### 7.7 Compute
Closed form. Microseconds. Laptop.

###### 7.8 Evidence
A-C is a cost-minimisation model; it promises lower implementation shortfall, not alpha. Its own
footnote limits it: monotone selling [quote removed: 16 words] (line 649, footnote 11). Lehalle and Neuman (2019) describe the field's later turn:
[quote removed: 18 words] (lehalle_neuman_2019_signals.txt abstract). I did not fetch an empirical post-publication
test of A-C on futures (the Almgren et al. 2005 impact-estimation paper URL returned a 404; logged).
For a 1-lot MES trader, impact relative to the visible depth is negligible [unverified: depth not
measured here; the pilot will show it].

---

##### 8. Discrete-tick adaptations for a futures book with a fixed tick

Why this section matters: MES and ES are "large-tick" books in the sense of Huang, Lehalle and Rosenbaum
[quote removed: 19 words]
huang_lehalle_rosenbaum_2015_qr.txt line 96; they add that index futures are among such assets, lines
240-241) [the MES spread distribution itself is unverified here; the pilot measures it]. On such a book
the continuous models' main output, a distance delta, has only a few feasible values, and the main
determinant of fills is queue position, which the continuous models ignore.

###### 8.1 Guilbaud and Pham (2013): limit and market orders with a spread in ticks
File: guilbaud_pham_2013.txt (arXiv 1106.5040). Core idea: the spread is a Markov chain on multiples of
the tick, changing at the jumps of a "tick-time clock"; the agent can post at the best quote or one tick
better (to get priority), and can also cross with a market order; fills are Cox processes whose
intensities depend on the spread and the chosen quote (abstract, lines 18-31). The problem is a mixed
regular/impulse control, reduced to "a system of simple equations involving only the inventory and
spread variables" under mean-variance or exponential utility (lines 33-37). Calibration: execution
intensities are counts over time-in-state, lambda^b_i(q^b) = N^b_T / T^b_T (eq. 2.9, lines 491-500),
with a queue-aware proxy that counts a fill at the best bid only if the sell volume traded exceeds
"V0 + V^b" (my size plus the queue ahead, lines 576-580). Evidence: real data were used only for
calibration (one day, SOGN.PA, lines 513-515); the performance tests are simulated, and the authors say
so: [quote removed: 26 words] (lines 1162-1165). A net information ratio of 47
on simulated data is a warning about what these models produce when their assumptions hold by
construction.

###### 8.2 Gao and Wang (2020): large-tick market making with latency, and a profitability criterion
File: gao_wang_2020_latency.txt (arXiv 1806.05849v3, Quantitative Finance 20(9), 2020 per the RePEc
listing in my search results). Model: spread fixed at one tick, mid a compound Poisson process jumping
+/- 1 tick at rate lambda (eq. 2.1, lines 187-197); a resting ask is filled either (2a) when the price
jumps through it, "among the last in the queue to get filled just as the market moves higher", which
"serves the role of 'adverse selection'", or (2b) by "small or 'uninformed' buy market order flow" at
rate lambda^+ without the mid moving (lines 270-295). Orders arrive at the exchange after a latency.
Result (lines 568-575): the expected profit of a filled at-the-touch ask is
  E[profit | fill] = lambda^+/(lambda^+ + lambda/2) x 0.5 + (lambda/2)/(lambda^+ + lambda/2) x (-0.5)
                   = lambda^+/(lambda^+ + lambda/2) - 0.5   ticks,
and "Value of an order = (spread capture - adverse selection cost) x fill probability" (line 581). If
lambda^+ <= lambda/2 on both sides, [quote removed: 18 words] (Theorem 4.3 (1), lines 690-697). Latency perturbs the quote and
lowers the order value (Theorem 4.1 (b), lines 584-587).

Worked example with fees (C2_gaowang.py, C2_gaowang_out.txt). With a per-side fee f in ticks the
condition becomes lambda^+/(lambda^+ + lambda/2) > 0.5 + f, i.e. the share of fills that are "benign"
(filled without the price trading through) must exceed 0.5 + f.
- MES: f = 0.61/1.25 = 0.488 tick, so the benign share must exceed 0.988, i.e. lambda^+ > 82.3 x (lambda/2):
  fewer than 1.2% of fills may be trade-through fills. At a benign share of 0.80 the expected net per
  fill is 0.80 x 0.5 - 0.20 x 0.5 - 0.488 = -0.188 tick = -USD 0.235.
- ES: f = 1.89/12.50 = 0.151 tick, threshold 0.651; at 0.70 the net is +0.049 tick = +USD 0.61 per fill,
  at 0.80 it is +0.149 tick = +USD 1.86.
Pilot hypothesis H-GW1: on the contract, the share of simulated 1-lot touch fills that are benign (the
level was not cleared and the mid did not move against the order within the fill event) exceeds
0.5 + f. Statistic: the benign share with a day-clustered standard error; one-sided t > 3 against 0.5 + f.
Sample: under independent fills, showing 0.70 > 0.651 at t = 3 needs about 9 x 0.7 x 0.3 / 0.049^2 = 794
fills; showing 0.995 > 0.988 for MES needs about 914; clustering will raise both. Trial count: 1 per
contract tested (2 if both MES and ES are evaluated from separate purchases). This is the most direct,
cheapest test in the section, and it uses exactly the pilot's fill classification. It ignores drift
after the fill; the 10 and 60 s markouts cover that.

###### 8.3 Queue position: Moallemi and Yuan
File: moallemi_yuan_queue_value.txt (Columbia working paper, revision June 2017). [quote removed: 46 words] (lines 29-32), and "adverse
selection costs are increasing with queue position" (line 24). A retail order arriving tens of
milliseconds after a level forms joins at the back; if queue value is of the order of the spread, the
back of the queue is where the spread is given away. The pilot's queue-time and fill-rate measurements
by queue position (exact with mbo, estimated with mbp-10) test this on the contract.

###### 8.4 Order-book state models: queue-reactive (Huang, Lehalle, Rosenbaum 2015) and
###### Abergel, Hure, Pham (2020)
Queue-reactive model: between changes of the reference price, the book is a Markov queueing system whose
insertion, cancellation and market-order intensities depend on the current queue sizes; intensities
are estimated by maximum likelihood from the event times ("it is easy to estimate lambda^L_i(n),
lambda^C_i(n) and lambda^M_i(n) by the maximum likelihood method", lines 331-333; for a Poisson rate in
state n this is count in state n divided by time in state n). Useful as the fill simulator behind
H-GLFT1 and H-CJ2. Abergel, Hure and Pham solve market making in a FIFO book whose event intensities
depend on the book state, by MDP dynamic programming with quantization ("We use a control
randomization method combined with quantization method to compute the optimal strategies", abstract),
but "Several computational tests are performed on simulated data" only (abstract). These are the right
models for a one-tick futures book; none of the fetched papers shows them earning money out of sample.

###### 8.5 Summary for a one-tick book
- Feasible quotes: touch, one tick behind, two behind. Continuous optima are rounded (GLFT section 7).
- Fills: decided by queue position and by whether the level is swept (Gao-Wang case 2a). The continuous
  models' lambda(delta) = A e^(-k delta) has, on a one-tick book, only one point inside the touch region
  and should be replaced by a fill model conditioned on queue position and book state.
- The decision that remains is binary per side: post or not (CDJ), plus an inventory cap.
- Compute: queue-reactive calibration on one contract is a single pass over mbo/mbp-10 events per day;
  the Abergel-Hure-Pham numerics (quantization with many grid points over book states) are the only
  piece where a bigger machine might help, and only if the lead wants a full book-state policy, which
  this section does not recommend.

---

##### 9. Calibration of fill intensities from data

###### 9.1 Core idea
Every model above needs "how often does a resting order at a given place get filled". There are four
ways to estimate it, in increasing realism and data need.
1. From market-order statistics (A-S section 2.5): lambda(delta) = Lambda P(Delta p > delta), the rate of
   market orders times the probability that an order moves the price past delta. With power-law sizes
   and log impact this gives A e^(-k delta) with A = Lambda/alpha, k = alpha K (eq. 2.11, lines 260-277).
2. Trade-through counting (hftbacktest; GLFT backtest): at each decision step, record how deep trades
   reached relative to the mid; the rate at which trades reach distance delta estimates lambda(delta);
   fit log lambda = log A - k delta by regression [quote removed: 27 words]",
   hftbacktest_glft_tutorial.txt line 198). Queue ignored: "only market trades that cross our quote will
   be counted as executed" (line 135). This undercounts fills at the touch (a trade at my price can fill
   me without crossing) and overstates their quality (only sweeping trades, the adverse ones, count).
   The same documentation flags a units bug in its own example ("The trading intensity ... is
   incorrectly in half-tick units instead of tick units", line 136), a reminder to unit-test calibration
   code.
3. Counts over time-in-state with a queue proxy (Guilbaud-Pham eq. 2.9-2.11; CDJ eq. 17): lambda_hat =
   (number of qualifying executions in state) / (time spent in state), where an execution qualifies only
   if traded volume at the level exceeds my size plus the visible queue ahead. CDJ's version, the share
   of market orders "large enough to fill the entire first price queue", is a back-of-queue lower bound
   (cartea_donnelly_jaimungal lines 1622-1640 and 1685-1690).
4. Exact queue tracking with order IDs (mbo): follow a hypothetical order placed at the back of the
   queue, advance it when orders ahead are filled or cancelled, and record whether and when it fills
   (Databento's example uses [quote removed: 22 words] and also shows how to "use the MBP-10 schema ("L2" data)
   to estimate queue position", databento_queue_position.txt). With mbp-10 the position must be inferred
   from aggregate size changes (cancellations ahead versus behind are not identified, so an assumption
   such as pro-rata cancellation is needed).

###### 9.2 Key equations and the statistics of the estimate
For a Poisson rate, the maximum-likelihood estimator in a state is lambda_hat = N/T (count over exposure
time), with standard error sqrt(N)/T; the delta method gives se(log lambda_hat) = 1/sqrt(N), so a
weighted regression of log lambda_hat on delta uses weights N. Queue-reactive MLE is the same estimator
per (queue size, event type) cell.

###### 9.3 Worked example (toy counts, not data; C2_examples_out.txt section 6)
Exposure T = 3,600 s; trades reaching 0.5, 1.5, 2.5, 3.5 ticks from mid: N = 1,800, 400, 90, 20.
lambda_hat = 0.500, 0.111, 0.025, 0.0056 per s (standard errors 0.0118, 0.0056, 0.0026, 0.0012).
log lambda_hat = -0.693, -2.197, -3.689, -5.193: each tick costs about 1.5 in log rate. Weighted least
squares: k = 1.501 per tick (s.e. 0.036), A = e^0.0568 = 1.06 per s. Interpretation: at the touch
(0.5 tick) about one qualifying trade every 2 s; one tick further back, one every 9 s. On a one-tick book
the A-S/GLFT formulas then say delta* ~ 1/k = 0.67 tick for small gamma, which rounds to the touch.

###### 9.4 Data needs; one contract, 4-12 months
Approach 2 needs only trades and the BBO (tbbo). Approaches 3 and 4 need depth (mbp-10) or order IDs
(mbo). Rates vary through the day and with the spread (GLFT, lines 1281-1283), so estimates should be
per time-of-day bucket and per spread state; four months gives about 80 RTH days, enough for a
time-of-day profile [unverified until counted]. Twelve months would allow a stability test across
regimes.

###### 9.5 Pre-registerable hypotheses
- H-CAL1 (stability): fill rates at the touch estimated on the first half of the pilot window predict
  the second half's within a declared tolerance (for example, the ratio of realised to predicted fills
  per time-of-day bucket has a mean within 1 +/- 0.2). Statistic: the realised/predicted ratio with a
  day-clustered interval. This selects no trading rule; I would not count it in N (lead's decision).
- H-CAL2 (shape): the exponential form fits the per-level rates (likelihood-ratio test of free per-level
  rates against A e^(-k delta)). Model validation only; 0 configurations.

###### 9.6 Compute
One pass over the events per day; streaming by day keeps memory small. Laptop CPU. The exact mbo queue
tracker is a per-event loop; in plain Python it may be slow over months of a busy contract [unverified:
not timed here]; a numba or compiled loop, or processing days in parallel within the CLAUDE.md CPU
limit, solves that without new hardware.

###### 9.7 Evidence
Calibration methods are standard and not in dispute. The evidence problem is that the most common
practitioner method (trade-through counting) ignores the queue, which is exactly where the profit and the
adverse selection live on a large-tick book (sections 8.2 and 8.3).

---

##### 10. Do these models give a retail 1-lot trader an edge, or only an inventory-risk policy?

An inventory-risk policy, not an edge. The reasons, with sources:
1. No price forecast. A-S, GLFT and Gueant assume a driftless mid and fills independent of it (A-S
   lines 91-93; GLFT line 181). Under those assumptions every passive fill earns the half-spread on
   average, so any quoting rule makes money; the control only moves risk around. A-S's own table shows
   the inventory policy earning less than the symmetric one (62.94 against 67.21) with far lower
   variance (5.89 against 13.43).
2. The edge in this literature comes from the signal, and the signal needs speed. Cartea, Jaimungal and
   Ricci: market makers without short-term-alpha predictors are "driven out of the market". CDJ: the
   zero-intelligence policy has negative out-of-sample Sharpe ratios on all eleven stocks; the
   imbalance-gated policy is positive under front-of-queue, zero-latency, no-fee assumptions, and falls
   to roughly -5 to +12 with a back-of-queue fill model (Table 7).
3. Speed and queue position. Gao and Wang: latency "impacts negatively the performance of market makers"
   and profit needs uninformed fills to outnumber trade-through fills; Moallemi and Yuan: queue value
   can be as large as the spread; Baron, Brogaard and Kirilenko (E-mini): revenue goes to the fastest
   firms, and small traders lose USD 3.49 per contract at one minute against aggressive HFTs.
4. Fees on MES. Round-turn cost USD 1.22 against a USD 1.25 tick: a passive round trip that captures the
   full spread nets USD 0.03. By the Gao-Wang arithmetic, 98.8% of fills would have to be benign. ES is
   less hopeless (threshold 65.1% benign), but ES has the longest queues.
5. Published real-data tests are thin and mostly negative: GLFT one day with optimistic fills; Guilbaud
   and Pham simulated (NIR 47, "must be completed by a backtest on real data"); A-S-tuned on 30 days of
   BTC-USD negative on 28 of 30 days; hftbacktest GLFT breakeven only with exchange rebates.
What survives for the program: (a) the at-the-touch "post or not" decision of CDJ, whose inputs are the
pilot's conditional markouts; (b) the Gao-Wang benign-fill criterion, a one-number go/no-go test per
contract; (c) GLFT's discrete policy as the default inventory cap for any passive rule the program
tests; (d) the calibration estimators of section 9 for the fill simulator. None of these is evidence of
an edge; each is a way to find out cheaply whether one exists.

---

##### 11. Verdicts (use / maybe / skip, for this program)

| Method | Verdict | Reason |
|---|---|---|
| Dynamic programming / HJB | use (as a tool) | The language for writing any passive policy as a pre-declared feedback rule; tiny ODE systems, laptop-scale. Not a source of edge. |
| Ho and Stoll (1981) | skip | Historical foundation; monopolist-dealer setting does not fit a CLOB participant; original not retrieved. |
| Avellaneda and Stoikov (2008) | skip as a strategy; use as background | The approximate quotes misbehave at futures horizons (section 3.5b: 6-tick skew for one contract); no edge mechanism; negative cost-inclusive test (Falces Marin 2022). |
| GLFT (2013) | maybe (as the inventory cap inside another rule) | Exact bounded-inventory quotes; on a one-tick book they reduce to "touch, cap at Q" (section 4.5c). H-GLFT1 tests whether that policy alone pays; prior evidence says it will not. |
| Gueant (2016 book, 2017 paper) | use as reference | Best single treatment; general intensities allow a non-parametric fill curve; no extra configurations. |
| Cartea, Jaimungal, Penalva (2015) and CDJ (2018) | maybe, leaning use for the measurement | The only family with an edge mechanism (book-imbalance gating against adverse selection). The pilot's conditional markouts are its inputs (H-CJ1); a gated policy (H-CJ2) is testable, but the published gains shrink with realistic fills and assume zero latency and no fees. |
| Almgren and Chriss (2000) | skip for a 1-lot trader | Nothing to schedule for one contract; relevant only if position sizes grow. |
| Discrete-tick models (Guilbaud-Pham, Gao-Wang, queue-reactive, Abergel-Hure-Pham) | use Gao-Wang criterion; maybe queue-reactive as simulator; skip the high-dimensional MDPs | Gao-Wang gives a cheap, decisive go/no-go (H-GW1); queue-reactive estimation gives a fill simulator; full book-state MDPs are simulation-only in the fetched evidence. |
| Fill-intensity calibration | use | Needed for every passive test; prefer queue-aware estimators (mbo exact, mbp-10 inferred) over trade-through counting. |

---

##### 12. Pilot hypotheses proposed by this section (for the lead; nothing here is declared)

All use the pilot's simulated 1-lot passive orders on one contract (fill rates, queue times, 1/10/60 s
markouts). "Configurations" is my count if the lead adopts the hypothesis as written; whether a
measurement-only hypothesis enters N is the lead's decision.

| ID | Hypothesis | Statistic | Sample needed (assumptions in the cited section) | Configurations |
|---|---|---|---|---|
| H-AS0 | Mean signed markout of touch fills is 0 (A-S assumption) vs negative | mean markout per horizon, day-clustered t | ~1,450 fills to detect -0.25 tick at t = 3 if s.d. = 3.2 ticks (3.6) | 0 (measurement) or 1-3 |
| H-GW1 | Benign-fill share > 0.5 + fee per side (MES 0.988, ES 0.651) | proportion, day-clustered one-sided t > 3 | ~800 fills (ES, true share 0.70 vs 0.651) or ~900 (MES, 0.995 vs 0.988) (8.2) | 1 per contract |
| H-CJ1 | 10 s markout differs between extreme imbalance buckets | difference of bucket means | ~2,950 fills per bucket for 0.25 tick (6.6) | 1 if edges and horizon declared |
| H-CJ2 | Imbalance-gated touch posting, Q = 1, flat at close, has mean daily net P&L > 0 | day-level t | daily Sharpe >= 0.335 detectable in 80 days (annualized ~5.3) | 4 (n_Z in {3,5} x 2 gates) |
| H-GLFT1 | Discrete GLFT policy (touch, cap Q) has mean daily net P&L > 0 | day-level t | as H-CJ2 (4.6) | 6 (Q in {1,2,3} x {touch, one behind}) or 1 |
| H-CAL1 | Touch fill rates are stable between halves of the window | realised/predicted ratio | 80 days split 40/40 (9.5) | 0 (validation) |
| H-CAL2 | Exponential fill-rate shape fits | likelihood-ratio test | per-level counts (9.5) | 0 (validation) |

Ordering suggestion (for the lead to accept or not): H-GW1 first, because it is cheap, uses only the
fill classification, and on MES its threshold (98.8% benign) can reject passive market making outright.
If it fails, the touch variant of H-GLFT1 cannot pass (same fills). H-CJ2 can still pass if the gated
buckets' benign share clears 0.5 + f; H-GW1 computed per imbalance bucket is its precondition.

---

##### 13. Compute needs and cost

| Piece | Laptop (20 CPUs, 14 GB, RTX 3050 4 GB) | Bigger machine needed? |
|---|---|---|
| A-S / GLFT closed forms, GLFT matrix exponential (Q <= 50) | microseconds to milliseconds | no |
| Gueant 2017 / CDJ ODE systems (up to ~1,000 states) | well under a second | no |
| Fill-intensity calibration, markouts, queue-reactive MLE | one pass over each day's events, streamed by day | no, if streamed; memory is the limit |
| Queue-aware replay for H-GLFT1 / H-CJ2 (a handful of configurations) | one replay per configuration, hours at most for 4 months in compiled code [unverified: not timed] | no |
| Abergel-Hure-Pham style high-dimensional MDP | possible but slow | maybe; not recommended |
| GPU | not used by any method in this section | no |

Cloud prices (lambda_pricing.txt, fetched 2026-10-21, on-demand, "plus applicable sales tax"): 1x NVIDIA
A10 instance "24 GB 30 226 GiB 1.3 TiB SSD $1.29" per GPU-hour (30 vCPUs, 226 GiB RAM); 1x "NVIDIA A6000
48 GB 14 100 GiB 512 GiB SSD $1.09"; 1x "NVIDIA Quadro RTX 6000 24 GB 14 46 GiB 512 GiB SSD $0.69".
The only reason to rent would be RAM (loading many months of mbo at once): 10 hours on the 226 GiB A10
instance costs 10 x 1.29 = USD 12.90 before tax. Streaming by day on the laptop makes even that
unnecessary. RunPod's page (runpod_pricing.html) was saved but its prices did not extract cleanly by grep
and are not used.

---

##### 14. References (fetched full text unless marked)

1. Avellaneda, M. and Stoikov, S. (2008). High-frequency trading in a limit order book. Quantitative
   Finance 8(3), 217-224. Draft of 5 Oct 2006 from https://people.orie.cornell.edu/sfs33/LimitOrderBook.pdf
   (avellaneda_stoikov_2008.pdf/.txt).
2. [quote removed: 20 words] arXiv 1105.3115v5 (gueant_lehalle_ft_2013.pdf/.txt). Journal venue
   [unverified from fetched text].
3. Gueant, O. (2017). Optimal market making. arXiv 1605.01862v5 (gueant_2017_optimal_mm.pdf/.txt).
4. Gueant, O. (2016). The Financial Mathematics of Market Liquidity: From Optimal Execution to Market
   Making. Chapman and Hall/CRC. Contents only, Routledge page (gueant_2016_routledge.html/.txt); book
   text [unverified].
5. Cartea, A., Jaimungal, S. and Penalva, J. (2015). Algorithmic and High-Frequency Trading. Cambridge
   University Press. Front matter and index only (cjp_2015_frontmatter.pdf/.txt, cjp_2015_index.pdf/.txt);
   chapter text [unverified].
6. [quote removed: 18 words] J. Financial Mathematics 5(1), DOI 10.1137/130911196; Oxford ORA copy titled
   "Algorithmic trading, stochastic control, and mutually-exciting processes"
   (cartea_jaimungal_ricci_2018_siamrev.pdf/.txt).
7. Cartea, A., Donnelly, R. and Jaimungal, S. (2018). Enhancing trading strategies with order book
   signals. Applied Mathematical Finance 25(1), 1-35. Oxford ORA copy
   (cartea_donnelly_jaimungal_2018_obsignals.pdf/.txt).
8. Almgren, R. and Chriss, N. (2000). Optimal execution of portfolio transactions. December 2000 version
   (almgren_chriss_2000.pdf/.txt, smallake.kr mirror). Journal of Risk 3(2) [venue unverified from text].
9. Ho, T. and Stoll, H. R. (1981). Optimal dealer pricing under transactions and return uncertainty.
   Journal of Financial Economics 9(1), 47-73. NOT fetched; described via refs 1 and 10 [unverified].
10. Ching, W.-K., Gu, J.-W., Yang, Q.-Q. and Siu, T.-K. (2015). On optimal pricing model for multiple
    dealers in a competitive market. arXiv 1512.08866v1; used only for its description of Ho-Stoll (multiple_dealers_2015_review.pdf/.txt).
11. [quote removed: 16 words] (as cited by Gueant 2017); arXiv 1106.5040 (guilbaud_pham_2013.pdf/.txt).
12. [quote removed: 16 words]
    20(9), 1495-1512; arXiv 1806.05849v3 (gao_wang_2020_latency.pdf/.txt).
13. Moallemi, C. C. and Yuan, K. (2017). A model for queue position valuation in a limit order book.
    Working paper, revision June 2017, Columbia GSB copy (moallemi_yuan_queue_value.pdf/.txt).
14. [quote removed: 17 words] JASA 110(509); arXiv 1312.0563v2 (huang_lehalle_rosenbaum_2015_qr.pdf/.txt).
15. Abergel, F., Hure, C. and Pham, H. (2020). Algorithmic trading in a microstructural limit order book
    model. arXiv 1705.01446v3 (abergel_hure_pham_2020.pdf/.txt).
16. Lehalle, C.-A. and Neuman, E. (2019). Incorporating signals into optimal trading. arXiv 1704.00847v3
    (lehalle_neuman_2019_signals.pdf/.txt).
17. Falces Marin, J., Diaz Pardo de Vera, D. and [quote removed: 21 words] (falces_marin_2022_plosone.pdf/.txt).
18. Baron, M., Brogaard, J. and Kirilenko, A. (2014). Risk and return in high frequency trading. CFTC OCE
    draft (baron_brogaard_kirilenko_2014_cftc.pdf/.txt); published with Hagstromer in JFQA 54(3), 2019
    [published version not fetched].
19. hftbacktest documentation: "Gueant-Lehalle-Fernandez-Tapia Market Making Model and Grid Trading" and
    "Impact of Order Latency" (hftbacktest_glft_tutorial.html/.txt, hftbacktest_latency_tutorial.html/.txt).
    Open-source practitioner documentation; the latency page yielded no quotable conclusion and is not
    cited for a claim.
20. Databento documentation: MBP-10, MBO, TBBO schema pages and "Queue position of an order" example
    (databento_mbp10, databento_mbo, databento_tbbo, databento_queue_position .html/.txt).
21. CME Group, Micro E-mini S&P 500 contract specifications, via Wayback 2025 (cme_mes_specs_wayback.html/.txt).
22. Lambda, GPU cloud pricing page (lambda_pricing.html/.txt), fetched 2026-10-21.
23. Spooner, T., Fearnley, J., Savani, R. and Koukorinis, A. (2018). Market making via reinforcement learning. arXiv 1804.04216
    (spooner_2018_rl_mm.pdf/.txt). Fetched; not used for any claim.
24. Program file rules/products.py (MES and ES tick values and round-turn costs), repository source, not
    re-verified here.

---

##### 15. Evidence table

Saved files are under reports/stage_e28_briefs/pages/C2_Control/. Quotes are verbatim from the .txt
extraction (PDF line breaks and hyphenation joined; Greek letters as extracted).

| Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|
| A-S quotes come from indifference value plus fill-probability calibration | Avellaneda-Stoikov 2008 | [quote removed: 28 words] | avellaneda_stoikov_2008.txt l.64-67 |
| A-S assume no view on drift | A-S 2008 | "our agent has no opinion on the drift or any autocorrelation structure for the stock" | avellaneda_stoikov_2008.txt l.91-93 |
| HJB derived by dynamic programming, following Ho-Stoll | A-S 2008 | [quote removed: 40 words] | avellaneda_stoikov_2008.txt l.296-298 |
| Exponential intensity from power-law sizes and log impact | A-S 2008 | "where A = Λ/α and k = αK" | avellaneda_stoikov_2008.txt l.277 |
| Spread independent of inventory under exponential rates | A-S 2008 | [quote removed: 19 words] | avellaneda_stoikov_2008.txt l.408-409 |
| Inventory policy lowers variance, not mean | A-S 2008 | "the inventory strategy obtains a P&L profile with a much smaller variance"; Table 1 "Inventory 1.29 62.94 5.89" / "Symmetric 1.29 67.21 13.43" | avellaneda_stoikov_2008.txt l.525-530 |
| Ho-Stoll: true price exogenous, quotes around it for inventory | A-S 2008 (secondary) | [quote removed: 30 words] | avellaneda_stoikov_2008.txt l.39-41 |
| Ho-Stoll: linear demand for dealer services | Ching et al. 2015 (secondary) | "assuming a linear demand relation for dealer sales and purchases" | multiple_dealers_2015_review.txt l.79-80 |
| GLFT add an inventory bound | GLFT 2013 | [quote removed: 16 words] | gueant_lehalle_ft_2013.txt l.217-218 |
| Fills independent of price in GLFT | GLFT 2013 | [quote removed: 20 words] | gueant_lehalle_ft_2013.txt l.181-182 |
| A-S expansion is poor away from T | GLFT 2013 | [quote removed: 32 words]" | gueant_lehalle_ft_2013.txt l.391-394 |
| A and k depend on the spread | GLFT 2013 | [quote removed: 21 words] | gueant_lehalle_ft_2013.txt l.1281-1283 |
| GLFT round to tick | GLFT 2013 | "we decided to round the optimal quotes to the nearest tick" | gueant_lehalle_ft_2013.txt l.1272-1273 |
| GLFT gamma is chosen, not estimated | GLFT 2013 | [quote removed: 20 words] | gueant_lehalle_ft_2013.txt l.1287-1289 |
| GLFT real-data test is one day with optimistic fills | GLFT 2013 | [quote removed: 22 words] ... "France Telecom on March 15th 2012" | gueant_lehalle_ft_2013.txt l.1291-1295 |
| A-S-type models hardly apply to large-tick queue books | Gueant 2017 | [quote removed: 60 words] | gueant_2017_optimal_mm.txt l.169-171 |
| Cartea-Jaimungal objective is Model B (running penalty) | Gueant 2017 | [quote removed: 24 words] | gueant_2017_optimal_mm.txt l.315-316 |
| Closed forms fine near q = 0 | Gueant 2017 | "the closed-form approximations are satisfactory for small values of the inven-[tory]" | gueant_2017_optimal_mm.txt l.2331 |
| Gueant book contents include A-S to GLFT chapter | Routledge page | "IV: MARKET MAKING Market Making: From Avellaneda-Stoikov to Guéant-Lehalle, and Beyond" | gueant_2016_routledge.txt l.39 |
| CJP book has an adverse-selection chapter | CJP front matter | "10.4 Market Making with Adverse Selection" / "10.4.2 Short-Term-Alpha and Adverse Selection" | cjp_2015_frontmatter.txt l.393-395 |
| Market makers without alpha are driven out | Cartea-Jaimungal-Ricci | [quote removed: 27 words] | cartea_jaimungal_ricci_2018_siamrev.txt l.11-13 |
| CJR alpha dynamics | CJR | "[quote removed: 16 words]" (jump terms ε± garbled in extraction) | cartea_jaimungal_ricci_2018_siamrev.txt l.597 |
| CJR evidence is simulation | CJR | "We test our model using simulations where we assume different types of HFTs" | cartea_jaimungal_ricci_2018_siamrev.txt l.187 |
| CDJ imbalance definition | CDJ 2018 | "ρt = (Vtb − Vta)/(Vtb + Vta) ∈ [−1, 1]" (layout joined) | cartea_donnelly_jaimungal_2018_obsignals.txt l.168-171 |
| CDJ out-of-sample design | CDJ 2018 | [quote removed: 34 words] | cartea_donnelly_jaimungal_2018_obsignals.txt l.27-29 |
| Naive two-sided posting loses | CDJ 2018 | [quote removed: 20 words] | cartea_donnelly_jaimungal_2018_obsignals.txt l.1538-1539 |
| Front-of-queue assumption biases results | CDJ 2018 | [quote removed: 32 words] | cartea_donnelly_jaimungal_2018_obsignals.txt l.1622-1624 |
| With back-of-queue fills, some stocks negative | CDJ 2018 Table 7 | "ARCC -4.43 -3.79 -4.75 -5.02 -2.28 -3.34 -4.40 -3.18" | cartea_donnelly_jaimungal_2018_obsignals.txt l.1706 |
| CDJ assume zero latency | CDJ 2018 | [quote removed: 36 words] | cartea_donnelly_jaimungal_2018_obsignals.txt l.818-820 |
| A-C sinh trajectory and half-life | Almgren-Chriss 2000 | [quote removed: 20 words] | almgren_chriss_2000.txt l.683-684 |
| A-C monotonicity can fail with drift | Almgren-Chriss 2000 | [quote removed: 17 words] | almgren_chriss_2000.txt l.649 |
| Signals in execution are recent | Lehalle-Neuman | [quote removed: 18 words] | lehalle_neuman_2019_signals.txt abstract |
| Guilbaud-Pham: spread in ticks, priority by one tick | Guilbaud-Pham | [quote removed: 20 words] | guilbaud_pham_2013.txt l.20-21 |
| Guilbaud-Pham: simulated NIR must be checked on real data | Guilbaud-Pham | [quote removed: 26 words] | guilbaud_pham_2013.txt l.1162-1165 |
| Gao-Wang: per-fill value decomposition | Gao-Wang 2020 | "Value of an order = (spread capture − adverse selection cost) × fill probability." | gao_wang_2020_latency.txt l.581 |
| Gao-Wang: no profit if uninformed fills too rare | Gao-Wang 2020 | [quote removed: 19 words] | gao_wang_2020_latency.txt l.695-697 |
| Gao-Wang: latency hurts | Gao-Wang 2020 | [quote removed: 17 words] | gao_wang_2020_latency.txt l.18-19 |
| Queue value comparable to spread | Moallemi-Yuan | [quote removed: 22 words] | moallemi_yuan_queue_value.txt l.29-30 |
| Large-tick definition; index futures included | Huang-Lehalle-Rosenbaum | [quote removed: 19 words] "index futures (among which large tick assets are quite numerous" | huang_lehalle_rosenbaum_2015_qr.txt l.96, 240-241 |
| Queue-reactive intensities by MLE | HLR 2015 | "[quote removed: 17 words]" (layout joined) | huang_lehalle_rosenbaum_2015_qr.txt l.331-333 |
| High-dimensional LOB MDP tested on simulation only | Abergel-Hure-Pham | [quote removed: 17 words] | abergel_hure_pham_2020.txt abstract |
| A-S tuned model negative on BTC-USD | Falces Marin 2022 Table 2 | "Mean -0.43 -0.36 -0.24 -0.11 -0.13" (FOIC, LIIC, AS-Gen, Alpha-AS 1, Alpha-AS 2; daily Sharpe) | falces_marin_2022_plosone.txt l.1230 |
| E-mini HFT revenue concentrated in fast, liquidity-taking firms | Baron-Brogaard-Kirilenko 2014 | [quote removed: 21 words] | baron_brogaard_kirilenko_2014_cftc.txt l.14-15 |
| Small traders lose per contract at 1 minute | BBK 2014 | "Small traders experience a much larger loss of -$3.49" | baron_brogaard_kirilenko_2014_cftc.txt l.1452-1453 |
| Practitioner GLFT breaks even only with rebates | hftbacktest docs | "Improved, but even when accounting for rebates, it can only achieve breakeven at best." / "it's evident that profits are generated through rebates" | hftbacktest_glft_tutorial.txt l.577, 623 |
| Trade-through calibration ignores queue | hftbacktest docs | "only market trades that cross our quote will be counted as executed" | hftbacktest_glft_tutorial.txt l.135 |
| mbp-10 content | Databento docs | [quote removed: 18 words] | databento_mbp10.txt |
| mbo content | Databento docs | [quote removed: 18 words] | databento_mbo.txt |
| tbbo content | Databento docs | [quote removed: 18 words] | databento_tbbo.txt |
| Exact queue position needs mbo | Databento example | [quote removed: 25 words] | databento_queue_position.txt |
| MES tick | CME (Wayback) | "has a minimum tick of 0.25 index points" | cme_mes_specs_wayback.txt l.44 |
| Cloud price | Lambda pricing | "NVIDIA A10 24 GB 30 226 GiB 1.3 TiB SSD $1.29" | lambda_pricing.txt l.8 |

---

##### 16. What I could not do, failures and caveats

- Ho and Stoll (1981) original not retrieved (no open copy; one WebSearch and one secondary search).
  Its content here is secondary and marked [unverified].
- Gueant (2016) and Cartea-Jaimungal-Penalva (2015) books: only contents pages; equations taken from
  the authors' open papers instead.
- Almgren et al. (2005) impact-estimation paper: the NYU URL returned an HTML 404 (logged, file
  deleted); no empirical post-publication test of Almgren-Chriss on futures was fetched.
- First Almgren-Chriss URL (upenn) also returned a 404 page; the smallake.kr mirror worked.
- RunPod pricing page saved but not parsed; only Lambda prices are used.
- hftbacktest's latency tutorial page carried no quotable conclusion in its text (figures only); not
  used for a claim.
- No market data read. Every MES/ES number other than tick size and the program's round-turn costs is
  an assumption (sigma, A, k, gamma, markout s.d., fill counts). The pilot replaces them.
- Equation numbers: A-S numbers are those of the 2006 draft; the published 2008 numbering may differ.
- WebSearch calls used: 12 of the 60 budget. No budget notice was received.
- Times: work ran 2026-10-21 from 02:21 PDT (log.tsv has per-file UTC and PDT times).

##### Corrections after review (Stage E.28, MathReviewer G4)

- MG4-01: section 4.5(c) gamma thresholds replaced by the exact bounded values (0.13 to 0.19; 0.79 to 0.95; 0.022 to 0.035), approximation values kept in brackets. The script C2_threshold.py (sigma applied twice) was not edited here; see R_fix_G4.md.
- MG4-02: the q = 5 drift is now attributed to the Q = 10 inventory bound (Q = 20 matches the approximation); approximation called the Q -> infinity limit; the Gueant 2017 quote is attached to the bounded case only.
- MG4-03: ORCL row corrected to Table 4 (11.65 to 34.25) with the Table 5 range (11.75 to 33.29) labelled separately.
- MG4-04: the H-GW1-first ordering argument now holds for the touch variant of H-GLFT1 only; H-CJ2 can still pass on gated buckets.
- MG4-05: sample for H-AS0 stated as about 1,450 fills (1,440 with s.d. 3.162), in 3.6 and in the hypothesis table.
- MG4-06: H-GW1 sample stated as ~800 (ES) or ~900 (MES), with the two margins.
- MG4-07: "(Greek transliterated)" added to the two transliterated quotes (A-S lines 260-277 and the HJB quote); "(layout joined)" added to the HLR queue-reactive quote. The other listed quotes already carry the extraction caveat.
- MG4-09: "Proposition 3 and" removed; the citation is now the display lines 612-630 only.
- Not applied (style NOTE): MG4-08.

Lead note (Stage E.28, after MathReviewer G4): the helper script work/C2_Control/C2_threshold.py still contains the
sigma-twice error that MG4-01 found; the text above is corrected and the script's printed threshold is superseded.


### 2.5 Filtering: Kalman, particle filters, hidden Markov regimes

Source file: reports/stage_e28_briefs/C2_Filter.md.

#### E.28 methods brief, Part C2: filtering and latent-state models (Kalman, EKF/UKF, particle filters, HMMs)

Worker: C2_Filter (MethodReader, Opus 5.5). Written 2026-10-21 PDT, starting 02:43. Pages:
`reports/stage_e28_briefs/pages/C2_Filter/` (log: `log.tsv`). Scripts and probe outputs:
`reports/stage_e28_briefs/work/C2_Filter/` (`C2F_bench.py` with `C2F_bench_results.json` and `C2F_bench.log`;
`C2F_examples.py` with `C2F_examples.json`; `C2F_fetch.sh`, `C2F_ctx.py` are fetch and grep helpers). Every number
marked "measured" comes from those files. They use synthetic data only: no market data was read, nothing was
registered, and N stays 538.

How to read this section. Section 0 sets up the one object every method here shares: a hidden state observed
through noise, and the difference between filtering, smoothing and prediction. That difference decides whether a
regime model leaks the future into a backtest. Sections 1 to 4 take each method in turn with the eight items the
brief asks for: (1) idea, (2) equations, (3) data, (4) what it estimates or decides, (5) worked example,
(6) pilot hypothesis, (7) compute, (8) evidence. Section 5 collects the evidence on intraday futures. Section 6 says
how a regime model could gate a passive strategy without adding hidden trials. Section 7 is the compute summary
with cloud prices, section 8 the candidate hypotheses in one table, section 9 the verdicts, then the references,
the evidence table and the gaps log.

Quotes are verbatim from the saved text files (pdftotext output of the saved PDFs, or the de-tagged HTML). Two
sources are scanned images with no text layer (Hamilton 1989, Rabiner 1989); their quotes were read from the page
image of the saved PDF, and the evidence table says so. pdftotext mangles some mathematical symbols (subscripts,
hats, Greek letters). Where a quote contains mangled symbols I say so and restate the equation in clean notation.

Units used in the examples: MES (Micro E-mini S&P 500) has a tick of 0.25 index points worth $1.25. "Markout at h
seconds" for a passive buy filled at price p is (mid at fill time + h) minus p, signed so that a negative number is
a loss to the passive side; for a sell, the sign flips.

---

##### 0. Common frame: hidden states, filtering, smoothing, and the look-ahead rule

All four methods in this section share one structure, the state-space (or hidden-state) model:

    hidden state:   x_t ~ p(x_t | x_{t-1}; theta)        (how the unobserved thing evolves)
    observation:    y_t ~ p(y_t | x_t; theta)            (how what we see depends on it)

- x_t is the thing we cannot see: the efficient price, a hedge ratio, log volatility, or a discrete regime label.
- y_t is what the data show: a mid-price, a trade price, a return, a spread.
- theta is the vector of fixed parameters (noise variances, transition probabilities).

Three different questions can be asked of this model, and they use different data:

| Question | Object | Uses data | Legal at decision time t? |
|---|---|---|---|
| Filtering | p(x_t \| y_1..y_t) | up to and including t | yes |
| Prediction | p(x_{t+h} \| y_1..y_t) | up to t | yes |
| Smoothing | p(x_t \| y_1..y_T), T > t | past AND future | no: look-ahead |
| Viterbi path | most likely x_1..x_T jointly given y_1..y_T | past AND future | no: look-ahead |

Hamilton (2005, Palgrave entry) states the distinction directly: filtered probabilities are "ξ jt = Pr(st = j|Ωt ;
θ)" with "[quote removed: 21 words]", while [quote removed: 39 words]
(hamilton_palgrave_regime.txt, eqs. 5 and the paragraph after eq. 12).

**The look-ahead rule for this program.** Any trading decision, gate or feature at time t may use only filtered or
predicted quantities, computed with parameters theta estimated on data that ended before the evaluation window.
Smoothed probabilities and Viterbi paths are fine for describing history and for the E-step of estimation inside a
training window, never as an input to a decision in the evaluation window. Section 4 measures how large the bias is
on synthetic data (filtered regime classification accuracy 97.3% versus smoothed 99.0%), and shows a three-line
example in which the Viterbi label of a past observation flips when two later observations arrive.

A second shared point: theta is estimated by maximum likelihood. For every model here the likelihood comes out of
the filter itself, through the "prediction error decomposition":

    log L(theta) = sum_{t=1}^{T} log p(y_t | y_1..y_{t-1}; theta)

Each term is the density of the new observation given only the past, which the filter computes as a by-product.
Hamilton writes it for the regime model as "[quote removed: 18 words]" (eq. 10,
summation sign restated) and says [quote removed: 17 words] (hamilton_palgrave_regime.txt). The same holds for the Kalman filter (Gaussian terms,
section 1) and the particle filter (a Monte Carlo estimate of each term, section 3).

---

##### 1. The Kalman filter (linear Gaussian state-space model)

###### 1.1 Idea

The Kalman filter tracks a hidden quantity that moves smoothly (a random walk or an autoregression) and is
observed with noise. Each step does two things. **Predict**: move the previous estimate forward with the state
equation, and widen its uncertainty by the state noise. **Update**: compare the new observation with what the
prediction expected (the "innovation"), and move the estimate toward the observation by a fraction K, the Kalman
gain. K is large when the prediction is uncertain relative to the observation noise, and small when the
observations are noisy. Kalman's 1960 paper introduced the recursive form; its abstract says [quote removed: 41 words] (kalman_1960.txt; letters clipped at the column edge by
pdftotext are restored in brackets).

###### 1.2 Equations

Model (Welch and Bishop, TR 95-041, eqs. 1.1 to 1.4, restated without the control input B u):

    state:        x_t = A x_{t-1} + w_t,        w_t ~ N(0, Q)
    observation:  z_t = H x_t + v_t,            v_t ~ N(0, R)

- x_t: n-vector hidden state at step t. z_t: m-vector observation.
- A: n x n state transition matrix. H: m x n observation matrix.
- Q: n x n covariance of the state noise w_t. R: m x m covariance of the observation noise v_t.
- Welch and Bishop: [quote removed: 30 words]
  (welch_bishop_kf_intro.txt).

Recursion (Welch and Bishop Tables 1-1 and 1-2, eqs. 1.9 to 1.13; the superscript minus there means "prior",
written here as t|t-1):

    time update (predict):
      x_{t|t-1} = A x_{t-1|t-1}                                   (1.9)
      P_{t|t-1} = A P_{t-1|t-1} A' + Q                             (1.10)
    measurement update (correct):
      F_t       = H P_{t|t-1} H' + R                    (innovation covariance; inside 1.11)
      K_t       = P_{t|t-1} H' F_t^{-1}                            (1.11)
      x_{t|t}   = x_{t|t-1} + K_t (z_t - H x_{t|t-1})              (1.12)
      P_{t|t}   = (I - K_t H) P_{t|t-1}                            (1.13)

- x_{t|t-1}, P_{t|t-1}: mean and covariance of the state given data to t-1 (prior).
- x_{t|t}, P_{t|t}: mean and covariance given data to t (posterior, the filtered estimate).
- v_t = z_t - H x_{t|t-1}: the innovation. Welch and Bishop: [quote removed: 20 words]
- K_t: the Kalman gain. Welch and Bishop: K [quote removed: 16 words] and [quote removed: 36 words]

**Derivation summary (Gaussian conditioning).** Assume x_{t-1} given data to t-1 is N(x_{t-1|t-1}, P_{t-1|t-1}),
and the model above holds with known A, H, Q, R. Then (x_t, z_t) given data to t-1 is jointly Gaussian with means
(x_{t|t-1}, H x_{t|t-1}), variances P_{t|t-1} and F_t, and cross-covariance P_{t|t-1} H'. The conditional mean of
a Gaussian x given z is mean_x + Cov(x,z) Var(z)^{-1} (z - mean_z), and the conditional covariance is Var(x) -
Cov(x,z) Var(z)^{-1} Cov(z,x). Substituting gives exactly 1.11 to 1.13. Welch and Bishop reach the same gain by
minimising the trace of the posterior covariance: [quote removed: 32 words] If the noises are not Gaussian but have the stated covariances, the same recursion is
still the best linear estimator; it is no longer the full conditional distribution.

**Likelihood for parameter estimation.** With Gaussian noises, z_t given the past is N(H x_{t|t-1}, F_t), so

    log L(theta) = -1/2 * sum_t [ m log(2 pi) + log det F_t + v_t' F_t^{-1} v_t ]

where theta collects the unknowns in A, H, Q, R. This is the prediction error decomposition of section 0 with
Gaussian terms (my derivation from the conditional density above; the textbook treatment is Harvey 1990, which
Cartea and Karyampas cite but which I did not fetch). It is maximised numerically. An alternative is EM: the E-step
runs the filter and the Rauch-Tung-Striebel smoother inside the training window (smoothing is legal there), the
M-step updates Q and R in closed form. Ho and Xin (2016) describe this for noisy high-frequency prices: "One
technique for addressing both asynchronous returns and market microstructure is the Kalman-EM (KEM) algorithm"
(ho_xin_2016_sparse_kf.txt).

**Steady state.** Welch and Bishop: [quote removed: 30 words] For the local-level model
below this gives a closed form.

###### 1.3 The local-level model: an efficient price observed with microstructure noise

This is the case the brief names. Cartea and Karyampas (2009, eq. 4) write it as "Yt = Xt + εt", where [quote removed: 25 words] and by microstructure error they mean "the bid-ask bounces; differences in trade sizes; and
other sources" (cartea_karyampas_2009.txt). Adding a random-walk efficient price gives the local-level model:

    x_t = x_{t-1} + eta_t,     eta_t ~ N(0, q)     (efficient price, a random walk)
    y_t = x_t + eps_t,         eps_t ~ N(0, r)     (observed mid or trade price)

so A = H = 1, Q = q, R = r. The filter is the scalar version of 1.9 to 1.13:

    P_{t|t-1} = P_{t-1|t-1} + q,   K_t = P_{t|t-1} / (P_{t|t-1} + r),
    x_{t|t} = x_{t|t-1} + K_t (y_t - x_{t|t-1}),   P_{t|t} = (1 - K_t) P_{t|t-1}.

**Steady state, derived.** Write P for the steady prior variance P_{t|t-1}. The posterior is P r / (P + r), and the
next prior adds q, so P = P r / (P + r) + q. Multiply by (P + r): P^2 - q P - q r = 0, whose positive root is

    P = ( q + sqrt(q^2 + 4 q r) ) / 2,        K = P / (P + r).

The steady filter is x_{t|t} = (1 - K) x_{t-1|t-1} + K y_t: **an exponentially weighted moving average with weight K
set by the signal-to-noise ratio q/r.** This matters for the program: on a regularly sampled mid-price, a
local-level Kalman filter adds nothing that an EWMA with the right span does not already give. What the model adds is
(a) a principled choice of the span, (b) the decomposition of observed variance into q and r, and (c) a way to handle
irregular spacing (let q scale with elapsed time) and missing observations (skip the update).

**What the model implies for returns.** Differencing y_t gives dy_t = eta_t + eps_t - eps_{t-1}, an MA(1) process with

    Var(dy) = q + 2r,    Cov(dy_t, dy_{t-1}) = -r,    rho_1 = -r / (q + 2r),

so the first-order autocorrelation of price changes lies between -0.5 and 0, and is more negative the larger the
noise. A method-of-moments estimate is r_hat = -gamma_1_hat and q_hat = gamma_0_hat + 2 gamma_1_hat, where gamma_k
are sample autocovariances of dy (my derivation; it is the Roll-type bid-ask bounce argument).

**Assumptions that fail on CME order-book data, and what they do.** (i) The noise is not Gaussian or independent: the
MES mid moves on a half-tick grid (0.125 points) and stays constant for many events, so the "noise" is partly
rounding. Dahlhaus and Neddermeyer propose a particle filter for exactly this reason (section 3). (ii) q is not
constant: it has a strong time-of-day pattern (Stroud and Johannes model "seasonal components capturing time of the
day patterns" for 5-minute S&P futures returns; stroud_johannes_2014.txt). (iii) The efficient price may be better
observed by a depth-weighted price (microprice) than by the mid; that is a choice of observation, and each choice
is a configuration (section 1.6).

###### 1.4 Dynamic hedge ratios

Here the hidden state is the regression coefficient between two prices. Palomar (Portfolio Optimization book,
section 15.6.3, eq. 15.3) writes it, restated from its LaTeX, as y1t = [1, y2t] (µt, γt)' + εt and (µt+1, γt+1)'
= I (µt, γt)' + (η1t, η2t)', and then, verbatim apart from removed LaTeX delimiters: "[quote removed: 34 words]"
(palomar_book_kalman_pairs.html.txt; LaTeX markup removed). So A = I, H_t = [1, y2t] changes every step (allowed: the
recursion uses H_t at step t), Q = diag(sigma_mu^2, sigma_gamma^2), R = sigma_eps^2. The spread traded is the
innovation y1t - mu_{t|t-1} - gamma_{t|t-1} y2t, scaled by its standard deviation sqrt(F_t). Palomar motivates the
filter as the replacement for rolling least squares: [quote removed: 46 words] Montana, Triantafyllopoulos and Tsagaris (2009) connect it to flexible least squares (arXiv 0709.3884).

**Data limit for this program.** A hedge ratio needs two contracts. Part B buys ONE contract, so this application
cannot be tested on the pilot. It needs a second purchase (for example MES with MNQ, or two adjacent maturities of
one root for a calendar spread), and a two-legged trade pays two round trips. Section 9 rates it skip for now.

###### 1.5 Worked examples (computed in C2F_examples.py; numbers from C2F_examples.json)

**(a) Local level on MES mids, one-second steps.** Take q = 0.01 points^2 (efficient-price standard deviation 0.1
points, 0.4 tick, per second) and r = 0.015625 points^2 (noise standard deviation 0.125 points, half a tick).

- Steady state: P = (0.01 + sqrt(0.0001 + 4 x 0.01 x 0.015625)) / 2 = (0.01 + sqrt(0.000725)) / 2 = (0.01 +
  0.026926) / 2 = 0.018463. K = 0.018463 / (0.018463 + 0.015625) = 0.5416. So the filter puts 54% weight on the
  newest mid: an EWMA with a half-life under one second.
- Implied return autocorrelation: rho_1 = -0.015625 / (0.01 + 2 x 0.015625) = -0.015625 / 0.04125 = -0.379.
- Four steps from prior mean 5000.00 and variance 0.02, observing mids 5000.25, 5000.25, 5000.00, 5000.50:

| t | y_t | x_{t\|t-1} | P_{t\|t-1} = P + q | K_t | innovation | x_{t\|t} | P_{t\|t} |
|---|---|---|---|---|---|---|---|
| 1 | 5000.25 | 5000.00000 | 0.030000 | 0.03 / 0.045625 = 0.65753 | 0.25000 | 5000.00 + 0.65753 x 0.25 = 5000.16438 | 0.34247 x 0.03 = 0.010274 |
| 2 | 5000.25 | 5000.16438 | 0.020274 | 0.56475 | 0.08562 | 5000.21274 | 0.008824 |
| 3 | 5000.00 | 5000.21274 | 0.018824 | 0.54643 | -0.21274 | 5000.09649 | 0.008538 |
| 4 | 5000.50 | 5000.09649 | 0.018538 | 0.54263 | 0.40351 | 5000.31545 | 0.008479 |

  The gain falls from 0.66 toward the steady 0.54 within three steps, as Welch and Bishop say it should.

- Measured on synthetic data (C2F_bench_results.json): 1,000,000 simulated one-second steps with these q and r;
  maximum likelihood (Nelder-Mead on the steady-state innovations likelihood of dy; steady-state K and F; exact only asymptotically) returned q_hat = 0.009981 and
  r_hat = 0.015577 in 0.68 s (66 likelihood evaluations); the sample rho_1 was -0.3794 against the theoretical
  -0.3788.

**(b) Dynamic hedge ratio, three steps.** Model y1 = gamma_t y2 + eps (intercept fixed at 0 for clarity),
gamma a random walk with sigma_gamma^2 = 0.0001, sigma_eps^2 = 1, prior gamma = 2.0 with variance 0.01.

| t | y2 | y1 | gamma prior | P prior = P + 0.0001 | F = y2^2 P + 1 | K = P y2 / F | innovation y1 - gamma y2 | gamma post | P post = (1 - K y2) P |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 10.0 | 21.0 | 2.00000 | 0.010100 | 100 x 0.0101 + 1 = 2.01 | 0.101 / 2.01 = 0.050249 | 21 - 20 = 1.0 | 2.05025 | 0.005025 |
| 2 | 10.5 | 21.5 | 2.05025 | 0.005125 | 1.56502 | 0.034384 | -0.02761 | 2.04930 | 0.003275 |
| 3 | 9.8 | 19.0 | 2.04930 | 0.003375 | 1.32410 | 0.024977 | -1.08313 | 2.02225 | 0.002549 |

  The innovation divided by sqrt(F) is the z-score a pairs rule trades on: at t = 3 it is -1.083 / sqrt(1.324) =
  -0.94.

###### 1.6 A testable, pre-registerable hypothesis from the pilot

The pilot measures, for a 1-lot passive order on one contract: whether it fills (under TopstepX's rule, a resting
limit fills only on a trade-through; C3_lead_draft.md quotes docs/DECISIONS.md:30-46 to that effect), the queue time,
and the 1, 10 and 60 s markouts. A Kalman filter can only turn this into a hypothesis by supplying a feature.

**H-KF1 (filtered-price deviation predicts adverse selection).** At the moment a passive bid (ask) is placed, compute
d_t = x_{t|t} - mid_t from a local-level filter on one-second mids, with q and r estimated by maximum likelihood on
the training window only. Hypothesis: the mean 10 s markout of passive fills placed when d_t < 0 for a bid (d_t > 0
for an ask; the filter puts the efficient price on the order's own side of the mid, nearer the resting bid or ask, so the fill is more likely adverse) is lower than for the other fills.

- Test statistic: difference of mean 10 s markouts between the two groups, in ticks, with a t-statistic clustered
  by trading day (fills on the same day are not independent). One-sided, against the program's bar t > 3.0.
- Sample needed: n per group = 2 (z_alpha + z_beta)^2 sigma^2 / d^2 with z_alpha = 3.0 and power 0.8 (z_beta =
  0.8416), so (3.8416)^2 = 14.758. With a markout standard deviation sigma = 1.5 ticks (an ASSUMPTION; the pilot
  will measure it) and a difference d = 0.25 tick: 2 x 14.758 x (1.5 / 0.25)^2 = 2 x 14.758 x 36 = 1,063 fills per
  group. For d = 0.10 tick it is 6,642 per group; for d = 0.5 tick, 266. Full grid in C2F_examples.json (power).
  Day clustering raises these numbers by the design effect, which the pilot must estimate.
- Trial count: if the observation (mid), the sampling (1 s), the estimation window and the sign split are fixed in
  advance, this is one configuration: N rises by 1. Each extra choice multiplies: mid or microprice (x2), 1 s or
  event time (x2), and three markout horizons tested separately (x3) would make 12.
- What a pass would mean: only that the feature sorts fills. It would still need a strategy that uses it (pull the
  order when d_t is adverse), which is a second, separately counted test on data that did not select it.

A descriptive use, not a hypothesis: estimating q and r by time of day measures how much of the observed price
variance is noise. Whether a purely descriptive measurement adds to N is the lead's decision; I flag it and do not
count it.

###### 1.7 Compute

Measured on the ThinkPad (synthetic data, nice 10; C2F_bench_results.json): a plain Python loop of the scalar filter
runs 1,000,000 steps in 0.85 s; the steady-state filter as a linear filter (scipy lfilter) runs 10,000,000 steps in
0.074 s; the MLE on 1,000,000 steps took 0.68 s. Four months of regular-hours one-second mids are about 80 days x
23,400 s = 1.87 million steps, so a full fit takes seconds. A two-state hedge-ratio filter is the same order. No GPU or
cloud machine is needed. (Cloud prices are in section 7 for the methods that might need them.)

Software: pykalman 0.11.2 (PyPI, uploaded 2026-01-31; "An implementation of the Kalman Filter, Kalman Smoother, and EM
algorithm in Python"), filterpy 1.4.5 (last upload 2018-10-10), statsmodels 0.15.0 (2026-08-27) (pypi_*.json). None
is installed in the project environment; the scalar filter is twenty lines of numpy.

###### 1.8 Evidence: does it work at retail scale and latency?

- **As a volatility and covariance estimator under microstructure noise: yes, on equities, as a measurement tool.**
  Cartea and Karyampas: [quote removed: 42 words] (cartea_karyampas_2009.txt). Owens
  and Steigerwald: [quote removed: 27 words] (owens_steigerwald.txt). Both
  are estimation results (RMSE of volatility), not trading results; neither is on futures; neither has costs because
  neither trades.
- **Kalman price-impact on order-book data:** Mertens, Ciacci, Lillo and Livieri (2022, Quantitative Finance) fit a
  state-space price-impact model with a Kalman filter on 2016 NASDAQ order-book data and report better out-of-sample
  price-impact forecasts than historical estimates. [unverified: known only from the LSE repository page via WebFetch,
  which says "Full text not available from this repository"; not saved as evidence.]
- **Kalman pairs trading, with costs:** He, Wang, Liu and Huang (2023, Journal of Innovation & Knowledge) on minute
  data of 47 Chinese commodity futures: [quote removed: 28 words] (he_etal_2023_jik.html.txt). Treat with strong caution: a monthly Sharpe ratio of 18 out of sample
  is far outside any plausible range for a published, replicable futures strategy; I could not find the cost rate
  in the saved text by grep (searches for "commission", "slippage", "basis point", "bps" found nothing); and the
  reference list attaches Gatev et al. (1999) to a physiology paper ("Feedforward ankle strategy of balance during
  quiet stance in adults"), a sign of weak editing. It is not evidence I would rely on.
- **Kalman pairs trading, gross only:** Montana, Triantafyllopoulos and Tsagaris (FLS, closely related to the Kalman
  filter): [quote removed: 17 words] (montana_etal_0709_3884_fls.txt). The Palomar book chapter shows the method with no after-cost
  evidence.
- **Retail latency.** The filter itself costs microseconds per update. Latency matters only through what the feature
  predicts: any edge that lives in sub-second deviations of the filtered price from the mid is exactly what
  co-located firms trade first. From the operator's location (tens of milliseconds to Aurora) a d_t signal would arrive after the
  quote has already moved in most of the cases where it matters. I found no paper testing a Kalman-filtered price
  signal for passive execution at retail latency, with or without costs. That is a gap, not a finding.

---

##### 2. Extended and unscented Kalman filters (brief)

###### 2.1 Idea

When the state or observation equation is nonlinear, x_t = f(x_{t-1}) + w_t and z_t = h(x_t) + v_t, the Gaussian
algebra of section 1 no longer holds exactly. The **extended Kalman filter (EKF)** linearises f and h around the
current estimate with a first-order Taylor expansion and then runs the ordinary filter. Welch and Bishop: [quote removed: 26 words] and its weakness: "[quote removed: 45 words] (welch_bishop_kf_intro.txt). The **unscented Kalman filter (UKF)** instead pushes a small, fixed set of
"sigma points" through the nonlinear functions and recomputes mean and covariance from them. Wan and van der Merwe
(2000): [quote removed: 20 words] with "approximations that are accurate to the third order for Gaussian inputs
for all nonlinearities" (wan_vandermerwe_ukf.txt).

###### 2.2 Equations

EKF (standard form; Welch and Bishop Tables 2-1 and 2-2 give it with symbols that pdftotext mangles):

    x_{t|t-1} = f(x_{t-1|t-1}),          P_{t|t-1} = F_t P_{t-1|t-1} F_t' + Q,     F_t = df/dx at x_{t-1|t-1}
    K_t = P_{t|t-1} H_t' (H_t P_{t|t-1} H_t' + R)^{-1},                             H_t = dh/dx at x_{t|t-1}
    x_{t|t} = x_{t|t-1} + K_t (z_t - h(x_{t|t-1})),   P_{t|t} = (I - K_t H_t) P_{t|t-1}

- F_t and H_t are Jacobian matrices (matrices of first partial derivatives) evaluated at the current estimate.

UKF sigma points for an L-dimensional state with mean m and covariance P (Wan and van der Merwe eqs. 15 to 18; the
symbols are lost in the extracted text, so this is a restatement of the standard form they describe):

    lambda = alpha^2 (L + kappa) - L
    chi_0 = m,   chi_i = m + (sqrt((L + lambda) P))_i,   chi_{i+L} = m - (sqrt((L + lambda) P))_i,   i = 1..L
    weights:  W_0^m = lambda / (L + lambda),  W_0^c = lambda / (L + lambda) + (1 - alpha^2 + beta),
              W_i^m = W_i^c = 1 / (2 (L + lambda))
    mean of g(x):  sum_i W_i^m g(chi_i);   covariance: sum_i W_i^c (g(chi_i) - mean)(g(chi_i) - mean)'

- (sqrt(M))_i is the i-th row (or column) of a matrix square root such as the Cholesky factor.
- alpha sets the spread of the points (Wan and van der Merwe: "usually set to a small positive value (e.g., 1e-3)"),
  kappa is "a secondary scaling parameter which is usually set to 0", and beta encodes prior knowledge of the
  distribution ("for Gaussian distributions, [beta = 2] is optimal"; the symbol is lost in extraction).

###### 2.3 Data, estimates, worked example

- Data and estimates: the same as the model they filter. They matter only when the program needs a nonlinear
  state-space model, for example log volatility observed through returns (section 3), or a price observed through a
  rounding (tick-grid) function.
- **Worked example (C2F_examples.json, ukf).** Let x ~ N(0, 1) be log variance and ask for E[exp(x/2)], the mean
  volatility multiplier. Exact: exp(1/8) = 1.13315. EKF (linearise at the mean 0): exp(0) = 1.00000, a 12% error,
  because a first-order expansion ignores curvature. UT with L = 1, alpha = 1, kappa = 2, so lambda = 1 x (1 + 2) - 1
  = 2: sigma points 0 and +-sqrt(1 + 2) = +-1.7321, weights 2/3, 1/6, 1/6. Mean = (2/3) x exp(0) + (1/6) x
  (exp(0.8660) + exp(-0.8660)) = 0.66667 + (1/6) x (2.37744 + 0.42062) = 0.66667 + 0.46634 = 1.13301, within 0.012% of
  the exact value.
- A further caution for the canonical stochastic-volatility model (section 3): there y_t = beta exp(x_t / 2) W_t, so
  E[y_t | x_t] = 0 whatever x_t is, and an EKF on y_t gets no information about x_t from the mean. The usual fix is to
  observe log(y_t^2) instead, which is linear in x_t with non-Gaussian (log chi-square) noise; that is the basis of
  the Kim, Shephard and Chib (1998) mixture approach and of quasi-likelihood Kalman fitting.

###### 2.4 Hypothesis, compute, evidence

- Hypothesis: none of its own. An EKF or UKF is an implementation choice inside a model; choosing between them after
  seeing results would be a hidden trial. If a nonlinear filter is used, fix the variant in the pre-registration.
- Compute: a UKF costs 2L + 1 function evaluations per step; for L up to 5 on 1.87 million steps that is seconds to
  a minute in numpy on the laptop.
- Evidence: I found no trading evidence specific to EKF or UKF on intraday futures. Their value is in engineering
  (Wan and van der Merwe's examples are time-series estimation and neural-network training).

---

##### 3. Particle filters (sequential importance resampling) and stochastic volatility

###### 3.1 Idea

When the model is nonlinear or non-Gaussian, the filtering distribution p(x_t | y_1..y_t) has no closed form. A
particle filter represents it by N random samples ("particles") with weights. Each step: move every particle forward
with the state equation, weight it by how well it explains the new observation, and, when the weights become too
uneven, resample (copy heavy particles, drop light ones). Doucet and Johansen (2009/2011 tutorial): [quote removed: 58 words] (doucet_johansen_pf_tutorial.txt; [22] is Gordon, Salmond and Smith 1993).

###### 3.2 Equations

General model (Doucet and Johansen section 2): X_1 ~ mu(x), X_n | X_{n-1} ~ f(x_n | x_{n-1}), Y_n | X_n ~ g(y_n |
x_n). Sequential importance resampling (SIR) with proposal q (their "SMC for filtering" algorithm, symbols restated):

    n = 1:   sample X_1^i ~ q(x_1 | y_1);  weight w_1^i = mu(X_1^i) g(y_1 | X_1^i) / q(X_1^i | y_1);  W_1^i ∝ w_1^i
    n >= 2:  resample if needed; sample X_n^i ~ q(x_n | y_n, X_{n-1}^i);
             incremental weight alpha_n^i = g(y_n | X_n^i) f(X_n^i | X_{n-1}^i) / q(X_n^i | y_n, X_{n-1}^i);
             W_n^i ∝ W_{n-1}^i alpha_n^i (W_{n-1}^i = 1/N right after a resampling step)

Doucet and Johansen write the weight step as "[quote removed: 22 words]" (mangled by pdftotext; restated above). The **bootstrap filter** of Gordon, Salmond and Smith uses the
state equation itself as the proposal, q = f, so the weight is just the observation density g(y_n | X_n^i).

- **Filtering estimate:** E[phi(x_n) | y_1..y_n] ≈ sum_i W_n^i phi(X_n^i).
- **Likelihood estimate:** p(y_n | y_1..y_{n-1}) ≈ (1/N) sum_i alpha_n^i over the particles that entered step n with
  equal weight. The product over n estimates the likelihood L(theta) (section 0). It is noisy, so maximising it over
  theta needs care (smoothing the estimate across theta, or particle MCMC).
- **When to resample: the effective sample size.** "ESS = ( Σ (Wn^i)^2 )^{-1}" (restated); "[quote removed: 24 words]" (Doucet and Johansen).
- **Why resampling at all:** without it, "IS — and thus SIS — provides estimates whose variance increases,
  typically exponentially" with n (Doucet and Johansen). Resampling has its own cost: [quote removed: 33 words] filtering (only the current x_n matters) this is
  harmless; for smoothing and parameter estimation it is the central difficulty.
- **Parameter estimation is the weak point.** Doucet and Johansen: [quote removed: 22 words]

**Derivation summary.** Bayes' rule gives the exact recursion p(x_n | y_1..y_n) ∝ g(y_n | x_n) ∫ f(x_n | x_{n-1})
p(x_{n-1} | y_1..y_{n-1}) dx_{n-1}. Replacing p(x_{n-1} | ...) by its weighted particle approximation makes the
integral a finite mixture; drawing from the mixture with proposal q and correcting by importance weights gives the
algorithm. As N grows the estimates converge (for a fixed time n) at the Monte Carlo rate; Doucet and Johansen note
for importance sampling that [quote removed: 17 words] (for the variance of the estimate).

###### 3.3 The standard example: stochastic volatility

Doucet and Johansen, Example 4: "Xn = αXn−1 + σVn , Yn = β exp (Xn /2) Wn", with "Vn ∼ N (0, 1) and Wn ∼ N (0, 1)",
initial X_1 ~ N(0, sigma^2 / (1 - alpha^2)) (doucet_johansen_pf_tutorial.txt). Kim, Shephard and Chib (1998) call the
same model "The canonical model in this class for regularly spaced data" (ksc_1998_sv_wp.txt; equation symbols lost
in extraction).

- X_n: log variance (deviation from its mean), an AR(1) with persistence alpha (close to 1) and shock size sigma.
- Y_n: the return (mean-corrected), whose standard deviation is beta exp(X_n / 2).
- beta: the typical volatility level.
- The bootstrap weight for a particle with log variance x is the normal density N(y_n; 0, beta^2 exp(x)).

###### 3.4 Data, estimates

- Data: a return series. At intraday horizons that is the one-second or ten-second mid change, or trade-by-trade
  prices. Dahlhaus and Neddermeyer build a particle filter that [quote removed: 19 words] with "a nonlinear market
  microstructure noise model" and a decomposition of "spot volatility per transaction times the trading intensity"
  (arxiv_1006_1860_spotvol_pf.txt). For one CME contract, tbbo (every trade with the BBO before it) or mbp-10 (every
  book event in the top ten levels; databento_mbp10.html.txt: "MBP-10 (market by price) provides every order book
  event across the top ten price levels") over 4 to 12 months gives millions of observations: ample for a model
  with 3 to 6 parameters. mbo is not needed.
- Estimates: the filtered spot volatility at each event, its uncertainty, and the likelihood for model comparison.
  It decides nothing by itself; it is a state estimate that a gate or a sizing rule might use.

###### 3.5 Worked example: one bootstrap step with five particles (C2F_examples.json, particle)

Parameters alpha = 0.98, sigma = 0.15, beta = 1 (return in ticks). Previous particles x = (-0.4, -0.1, 0.0, 0.2,
0.6), equally weighted. Shocks drawn: (0.5, -1.0, 0.2, 1.2, -0.3).

1. Propagate: x' = 0.98 x + 0.15 shock. First particle: 0.98 x (-0.4) + 0.15 x 0.5 = -0.392 + 0.075 = -0.317. All
   five: (-0.317, -0.248, 0.030, 0.376, 0.543).
2. Observe y = 2.2 ticks. Weight = N(2.2; 0, exp(x')). First particle: variance exp(-0.317) = 0.7284, so w =
   exp(-0.5 x 4.84 / 0.7284) / sqrt(2 pi x 0.7284) = exp(-3.3224) / 2.1393 = 0.03606 / 2.1393 = 0.01686. All five:
   (0.01686, 0.02032, 0.03754, 0.06276, 0.07454). The large move favours high-volatility particles.
3. Normalise: sum = 0.21202; W = (0.0795, 0.0959, 0.1771, 0.2960, 0.3516).
4. Likelihood increment p(y | past) ≈ mean of w = 0.21202 / 5 = 0.0424.
5. ESS = 1 / (0.0795^2 + 0.0959^2 + 0.1771^2 + 0.2960^2 + 0.3516^2) = 1 / 0.2581 = 3.875. The threshold is N/2 =
   2.5 and 3.875 is above it, so the ESS rule would NOT resample at this step. For illustration only, systematic resampling with u = 0.37 uses
   points (0.37 + k) / 5 = 0.074, 0.274, 0.474, 0.674, 0.874 against the cumulative weights (0.0795, 0.1754, 0.3524,
   0.6484, 1.0): it keeps particles 1, 3, 4, 5, 5. Particle 2 is dropped and particle 5 is copied.
6. Filtered mean log variance: sum W x' = 0.0795 x (-0.317) + 0.0959 x (-0.248) + 0.1771 x 0.030 + 0.2960 x 0.376 +
   0.3516 x 0.543 = -0.0252 - 0.0238 + 0.0053 + 0.1113 + 0.1909 = 0.2585, up from the unweighted propagated mean
   0.384 / 5 = 0.077: one big return raises the volatility estimate.

###### 3.6 A testable hypothesis from the pilot

**H-PF1 (filtered spot volatility predicts fill quality).** At order placement, compute the filtered spot volatility
sigma_t from a bootstrap SV filter on one-second mid changes (parameters estimated on the training window and then
frozen). Hypothesis: passive fills placed when sigma_t is above its training-window median have a lower mean 10 s
markout than those placed below it.

- Test statistic: difference of mean 10 s markouts (ticks), day-clustered t, one-sided, bar t > 3.0.
- Sample: the same power table as H-KF1 (1,063 fills per group for d = 0.25 tick at sigma = 1.5 ticks; the pilot's
  measured markout dispersion replaces the assumption).
- Trial count: +1 if the model (SV with AR(1) log variance), sampling (1 s), particle count, parameters and median
  split are fixed in advance. A competing simpler feature (an EWMA of squared mid changes) is the honest baseline; if
  the lead wants the SV filter to beat it, that is a second test and +1 more.
- My expectation, stated before any data: an EWMA of squared changes will carry almost all the information the SV
  filter carries at one-second sampling over months, because the filtered SV estimate is itself close to an
  exponentially weighted average of log squared returns. The particle filter earns its cost only if the
  microstructure-noise model (Dahlhaus and Neddermeyer) or the per-transaction time change matters.

###### 3.7 Compute

Measured (C2F_bench_results.json): a numpy bootstrap filter with 1,000 particles ran 100,000 steps in 5.39 s on the
CPU (resampling at 1.2% of steps under the ESS < N/2 rule); a torch version on the RTX 3050 ran 10,000 steps with
100,000 particles in 2.26 s with 4 MB of GPU memory. Scaling: 1.87 million one-second steps x 1,000 particles is
about 100 s on the CPU. Filtering is cheap.

Parameter estimation is not. Particle MCMC with 10,000 iterations, each a full pass of about 100 s, would take about
11.6 days of CPU. Two cheaper routes exist: (a) fit the parameters by the Kim-Shephard-Chib MCMC on the regular grid
(Stroud and Johannes report that their C implementation [quote removed: 21 words] stroud_johannes_2014.txt; four months of
ten-second regular-hours returns is about 80 x 2,340 = 187,200 observations, so roughly 30 to 70 minutes at that
rate if the code were as efficient), then run the particle filter only for filtering; (b) quasi-likelihood on
log(y^2) with a Kalman filter. A cloud GPU would help only route (c), many particle-likelihood evaluations in
parallel: at RunPod's listed $0.89/hr for an RTX 4090 (runpod_pricing.html.txt), 100 GPU-hours would be $89. I see
no need for it in this program.

Software: particles 0.4 (PyPI, "Sequential Monte Carlo in Python", uploaded 2023-11-06; pypi_particles.json).

###### 3.8 Evidence

- **Intraday S&P futures volatility, out of sample: positive for forecasting.** Stroud and Johannes estimate "models
  of high frequency index futures returns using ‘around the clock’ 5-minute returns" with "multiple persistent
  stochastic volatility factors, jumps ... seasonal components ... and announcement effects", [quote removed: 17 words] and report
  that the "approach improves realized volatility forecasts by up to 50% over existing benchmarks"
  (stroud_johannes_2014.txt). Their Table 8 ("Out-of-sample VXX trading results, March 2009–March 2012") gives Sharpe
  ratios of 1.78 to 2.32 for the SV models' single-model rules; I found no mention of transaction costs in the saved
  text (grep for "transaction cost", "bid-ask", "commission" returns nothing), and the SV rules were short the VIX index (long the VXX, which the paper describes as inversely linked to the VIX) on
  396 to 551 of the days, a period in which being short volatility paid. This is a volatility forecasting
  result on 5-minute data, not evidence for a passive-order strategy.
- **Online spot volatility at transaction level:** Dahlhaus and Neddermeyer report that [quote removed: 27 words] (arxiv_1006_1860_spotvol_pf.txt). Feasible at retail latency; no trading test.
- **Null or negative evidence:** I found no out-of-sample, cost-inclusive trading result for a particle-filter
  signal at intraday horizons in futures. The method's known failure mode is parameter estimation (Doucet and
  Johansen's quote above), not filtering.

---

##### 4. Hidden Markov models and Hamilton (1989) regime switching

###### 4.1 Idea

The market is assumed to switch between a small number K of unobserved states ("regimes"), for example calm and
turbulent, or thick and thin book. The state follows a Markov chain: the chance of moving to state j depends only on
the current state. In each state the observations (returns, spreads, depth, trade counts) come from a different
distribution. The filter computes, after each observation, the probability of being in each state now. Hamilton
(1989): "[quote removed: 80 words]" (hamilton_1989.pdf, page 357,
read from the page image). In the engineering literature the same model is the hidden Markov model (HMM); Rabiner's
tutorial (1989) set out its "three fundamental problems" (rabiner_1989.pdf, page 257, page image): evaluating the
likelihood (forward algorithm), finding the most likely state sequence (Viterbi), and estimating the parameters
(Baum-Welch).

###### 4.2 Equations

**Model.** s_t in {1..K} is the regime. Transition probabilities, Hamilton (Palgrave) eq. 4: "[quote removed: 22 words]". Each row of the K x K matrix P = [p_ij] sums to 1. The
emission density in regime j is eta_jt = f(y_t | s_t = j, past; theta); for Hamilton's AR(1) example (eq. 7) it is
the normal density with mean c_j + phi y_{t-1} and variance sigma^2. For a volatility regime with zero mean it is
N(y_t; 0, sigma_j^2).

- theta: all parameters (p_ij, the emission means and variances).
- Expected time spent in regime j once entered: 1 / (1 - p_jj) steps (geometric duration; standard result).

**Forward filter (Hamilton filter), eqs. 5 to 12 of the Palgrave entry.** Input: the filtered probabilities from
t-1, "ξ i,t−1 = Pr(st−1 = i|Ωt−1 ; θ)". Then:

    predicted:   Pr(s_t = j | Omega_{t-1}) = sum_i p_ij xi_{i,t-1}
    density:     f(y_t | Omega_{t-1}) = sum_i sum_j p_ij xi_{i,t-1} eta_jt              (eq. 8)
    filtered:    xi_jt = sum_i p_ij xi_{i,t-1} eta_jt / f(y_t | Omega_{t-1})            (eq. 9)
    likelihood:  log f(y_1..y_T | y_0) = sum_t log f(y_t | Omega_{t-1})                 (eq. 10)

Start: [quote removed: 31 words] (two-state case; fraction restated). In matrix form for K regimes (eqs. 11 and 12):
the predicted vector is P' xi_{t-1|t-1}, multiplied element by element by the density vector eta_t, then
normalised by its sum. This is the forward algorithm of the HMM literature in its normalised form; Jurafsky and
Martin: [quote removed: 23 words] (jurafsky_martin_hmm_appendix.txt; N^2 T means states squared times length).

**Derivation summary.** By Bayes' rule, Pr(s_t = j | Omega_t) ∝ f(y_t | s_t = j, Omega_{t-1}) Pr(s_t = j | Omega_{t-1}),
and by the Markov property Pr(s_t = j | Omega_{t-1}) = sum_i p_ij Pr(s_{t-1} = i | Omega_{t-1}). The normalising
constant is the one-step predictive density, which is the likelihood contribution. Assumptions: the regime is
Markov of order one with constant transition probabilities (Hamilton notes they can depend on observable variables:
"[quote removed: 20 words]"); given the regime and the past, y_t has a known density.

**Backward pass and smoothing (training window only).** The backward recursion beta_t(i) = sum_j p_ij eta_{j,t+1}
beta_{t+1}(j), beta_T = 1, gives the smoothed probabilities gamma_t(i) = Pr(s_t = i | all data) ∝ alpha_t(i)
beta_t(i), with alpha_t the unnormalised forward quantity, and the expected transitions xi_t(i,j) = Pr(s_t = i,
s_{t+1} = j | all data) ∝ alpha_t(i) p_ij eta_{j,t+1} beta_{t+1}(j). These use future data.

**Baum-Welch (EM) estimation.** Jurafsky and Martin: [quote removed: 23 words] and [quote removed: 40 words] For Gaussian
emissions the M-step is (standard closed forms):

    p_ij      = sum_{t<T} xi_t(i,j) / sum_{t<T} gamma_t(i)
    mu_j      = sum_t gamma_t(j) y_t / sum_t gamma_t(j)
    sigma_j^2 = sum_t gamma_t(j) (y_t - mu_j)^2 / sum_t gamma_t(j)

Each iteration cannot lower the likelihood; it converges to a local maximum, so the starting values matter and must
be fixed in advance (or several fixed starts, keeping the highest training likelihood, by a stated rule).

**Viterbi.** The most likely whole path: Jurafsky and Martin eq. A.14, "vt ( j) = max vt−1 (i) ai j b j (ot )"
(a_ij = p_ij, b_j(o_t) = eta_jt), with back-pointers and a final backtrace. Bulla et al. use Viterbi paths for their
allocation rule (section 5). Viterbi uses all data up to the end of the sequence it is run on: run on data through t
only and keep only its last state, it is a causal (legal) rule; run on the whole sample, it looks ahead.

**Choosing K is not a standard test.** Hamilton: [quote removed: 29 words] so "the likelihood ratio test does not have the usual χ2 limiting distribution". For this program the
practical consequence is to fix K = 2 before seeing data rather than select it.

###### 4.3 Data

- For a volatility regime: a regular series of mid changes (1 s or 10 s). For a liquidity regime: the top-of-book
  spread, L1 depth, total depth in the top 10 levels, trade count per interval. For an order-flow regime: signed trade
  volume or order-flow imbalance per interval. mbp-10 supplies all of these; tbbo supplies trades and the BBO only
  [quote removed: 18 words]
  databento_tbbo.html.txt), which is enough for volatility and trade-flow regimes but not depth regimes. [quote removed: 26 words] databento_mbo.html.txt) is needed for queue position, not for an HMM.
- Is 4 to 12 months enough? For estimation, yes: four months of regular hours at 10 s is about 187,000 steps; with
  regimes lasting 20 to 100 steps there are thousands of regime episodes, more than enough for 2 to 10 parameters.
  For TESTING a gate, the binding sample is the number of fills, not the number of steps, and the effective sample
  is closer to the number of days (about 80 in four months) when regimes cluster by day (section 6).

###### 4.4 What it estimates or decides

The filtered probability of each regime at each step, the regime-specific parameters (volatility, spread, depth
levels), and the transition probabilities (how sticky each regime is). A gate turns the filtered probability into
an on/off decision for the passive strategy (section 6).

###### 4.5 Worked examples (C2F_examples.json)

**(a) Hamilton filter, two volatility regimes, 10-second mid changes in ticks.** Calm regime sigma_1 = 0.5 tick,
turbulent sigma_2 = 2 ticks, p_11 = 0.99 (expected duration 1 / 0.01 = 100 steps, about 17 minutes), p_22 = 0.95
(20 steps, about 3 minutes). Start at the ergodic probabilities: xi_10 = (1 - 0.95) / (2 - 0.99 - 0.95) = 0.05 / 0.06
= 0.83333, xi_20 = 0.16667. Densities: N(0; 0, 0.5^2) = 1 / (0.5 sqrt(2 pi)) = 0.79788; N(0; 0, 2^2) = 0.19947.

| t | y_t | predicted (calm, turb.) | eta (calm, turb.) | f(y_t \| past) | filtered (calm, turb.) |
|---|---|---|---|---|---|
| 1 | 0.0 | 0.83333, 0.16667 | 0.79788, 0.19947 | 0.83333 x 0.79788 + 0.16667 x 0.19947 = 0.69815 | 0.95238, 0.04762 |
| 2 | 2.0 | 0.95238 x 0.99 + 0.04762 x 0.05 = 0.94524, 0.05476 | 0.00027, 0.12099 | 0.00688 | 0.03678, 0.96322 |
| 3 | 1.0 | 0.08458, 0.91542 | 0.10798, 0.17603 | 0.17028 | 0.05363, 0.94637 |
| 4 | 0.0 | 0.10042, 0.89958 | 0.79788, 0.19947 | 0.25956 | 0.30868, 0.69132 |

One 2-tick move (a 4-sigma event under calm, 1 sigma under turbulent) flips the filter to 96% turbulent; one quiet
step afterwards only brings it back to 69% turbulent, because the regime is sticky.

**(b) Why smoothing and Viterbi look ahead.** Same model, observations (0, 0.25, 1.5, 0.25). Filtered turbulent
probabilities: 0.048, 0.016, 0.304, 0.106; Viterbi path: calm, calm, calm, calm. Now two more observations arrive,
2.5 and 3.0. The filtered probabilities for t = 1..4 do not change (they cannot: they use data to t only), and are
0.9997 and 1.0000 for t = 5, 6. But the Viterbi path for the six observations is turbulent at all six steps,
including t = 1..4. A backtest that used the Viterbi (or smoothed) label at t = 3 would have "known" at t = 3 that the
market was turbulent, which nobody trading at t = 3 could know.

**(c) Measured size of the bias.** On 200,000 synthetic steps from a two-state model (p_11 = 0.995, p_22 = 0.98,
sigma = 1 and 3), the share of steps whose regime was classified correctly (probability above 0.5) was 97.25% with
filtered probabilities and 98.98% with smoothed ones (C2F_bench_results.json). The 1.7 points are mostly the
regime changes the filter recognises late; those are the moments a volatility gate exists for, so the bias falls
where it matters most.

**(d) Baum-Welch recovers the parameters.** Ten EM iterations on those 200,000 steps from deliberately wrong starts
(p = 0.95/0.90, sigma = 0.5 sd and 2 sd of the data) returned p_11 = 0.99536, p_22 = 0.98036, sigma = 1.0029 and
3.0104 (true 0.995, 0.98, 1, 3); the log-likelihood rose from -343,389.1 to -332,005.96 and stopped changing after
iteration 8 (C2F_bench_results.json).

###### 4.6 A testable hypothesis from the pilot

**H-HMM1 (a volatility-regime gate improves the passive order's per-order outcome).** Fit a two-state Gaussian HMM
(zero means, regime variances) to 10-second mid changes on the training window. In the evaluation window, compute
the filtered turbulent probability xi_2t with the frozen parameters. Gate rule: post the passive 1-lot only when
xi_2t < 0.5 at the decision time; otherwise do not post (or cancel). Hypothesis: the mean per-order outcome of the
gated strategy exceeds that of the ungated strategy, where the per-order outcome is the 10 s markout plus the
half-spread captured if filled, and zero if not filled.

- Why per order and not per fill: a gate changes which orders fill. Comparing markouts conditional on fill would
  hide the lost spread capture of the orders not posted, and would reward any rule that simply fills less.
- Test statistic: difference of daily means of per-order outcomes (gated minus ungated, on the same days), a paired
  t-statistic over days, one-sided, bar t > 3.0. Pairing by day removes the day effect.
- Sample: with paired days, n days = (z_a + z_b)^2 s_D^2 / d^2, where s_D is the standard deviation of the daily
  difference. The pilot must measure s_D; with 80 days and t > 3.0 at power 0.8 the detectable daily difference is
  d = 3.84 s_D / sqrt(80) = 0.43 s_D. A per-fill comparison instead (gate-on fills versus gate-off fills) needs the
  per-group numbers of the H-KF1 table, about 1,000 fills per group for a quarter-tick effect at 1.5 ticks dispersion.
- Trial count: K = 2, the feature (10 s mid change), the emission family (Gaussian, zero mean), the threshold (0.5),
  the training window, the refit schedule (none inside the evaluation window, or a stated weekly refit), the EM
  starts and the stopping rule all fixed in advance: N + 1. A grid of K in {2, 3} x three feature sets (volatility,
  spread, trade count) x three thresholds (0.3, 0.5, 0.7) would be N + 18.

**H-HMM2 (liquidity regime and queue time).** Same structure with the observation vector (log spread, log L1 depth)
and the hypothesis that queue times are longer and 10 s markouts worse when the thin-book state is filtered above
0.5. Separately counted, N + 1.

###### 4.7 Compute

Measured (numpy, Python loop over time, C2F_bench_results.json): forward filter 200,000 steps in 0.72 s; backward
pass 2.0 s; ten Baum-Welch iterations 27.3 s. Scaling to 1.87 million one-second steps: about 4.5 minutes for ten
iterations. Everything fits on the laptop with a few hundred MB of memory. hmmlearn 0.3.3 (PyPI, uploaded
2024-10-31; "Hidden Markov Models in Python with scikit-learn like API") and statsmodels 0.15.0 (Markov-switching
regression) exist; neither is in the project environment, and a numpy version is short.

###### 4.8 Evidence

- **Intraday E-mini S&P futures, HMM momentum, 1-minute bars: pre-cost positive, one year, weak cost model.**
  Christensen, Godsill and Turner (arXiv 2006.08307): [quote removed: 34 words] and "Post-cost results reduce the Sharpe ratio of the HMM strategies by approximately 15%"
  (christensen_godsill_turner_2020_hmm_momentum.txt). I could not find the cost assumption in the saved text (grep
  for "commission", "slippage", "spread", "tick" finds only definitions). A 15% haircut for a one-minute strategy is
  far smaller than the program's measured round trip would imply (D.1b: robust patterns worth "about 0.1 tick per
  trade, against a 2.1-tick round-turn cost", quoted in C3_lead_draft.md). One year of data, no deflation for the
  model variants tried.
- **Daily equity indices, regime-based allocation: positive out of sample with stated costs.** Bulla et al. (2011):
  "transaction costs are fixed at 10 basis points (0.10%) for a one-way trade", and [quote removed: 35 words]
  (bulla_etal_2011_ms_allocation.txt). This is the clearest positive case: a regime model used as a GATE (stay out in
  the high-volatility state), not as a return forecaster. It is daily and slow, so it says nothing direct about
  10-second regimes.
- **Forecasting failure of regime models: negative.** Engel (1994), 18 [quote removed: 22 words]
  (engel_1994_ms_fx.txt). Bessec and Bouabdallah: "[quote removed: 16 words]" (bessec_bouabdallah_2005.txt). Dacco and Satchell (1999), "Why do
  regime-switching models forecast so badly?", argue that a small regime-classification error can erase the gain
  from knowing the true model [unverified: known from a search-result abstract only; full text paywalled].
- **Order-book regimes, statistical not trading:** Li, Xing and Chen (arXiv 1912.00764) find on NASDAQ that
  "inter-trade durations in ultra-high frequency have two modes", that [quote removed: 17 words] and that their two-state model
  with transition probabilities driven by lagged order-book factors "has good in-sample fitness and the superior
  out-of-sample performance" (arxiv_1912_00764.txt). One mode is "to the order of approximately 10−4 seconds": a
  regime that switches on the 100-microsecond scale is invisible to a trader with tens of milliseconds of latency.
- **Theory for market making under hidden regimes:** Campi and Zabaljauregui (arXiv 1902.01157): order "[quote removed: 21 words]
  (arxiv_1902_01157_mm_hmm.txt). Theory only; no empirical test.
- **Liquidity-regime delay of orders:** Brigida (2020, Applied Finance Letters) reportedly finds a four-state Markov
  switching model with a state of rapidly varying liquidity and proposes delaying orders in it [unverified: search
  snippet only; the download URL returned 22 bytes].

---

##### 5. Evidence on intraday futures, collected

What the fetched literature shows, sorted by how close it is to this program's question (a 1-lot passive order on
one CME contract, tens of milliseconds from the exchange, net of retail costs):

| Study | Market, horizon | Method | Out of sample? | Costs? | Result | Relevance |
|---|---|---|---|---|---|---|
| Christensen, Godsill, Turner (2020) | E-mini S&P, 1-min bars, 2011 | HMM / IOHMM momentum, forward algorithm | yes, within 2011 [quote removed: 21 words] | yes, assumption not found | pre-cost Sharpe > 2, post-cost about 15% lower | closest futures match; one year, no deflation, aggressive not passive |
| Stroud, Johannes (2014) | S&P futures, 5-min, 2007-2012 | SV with jumps and seasonality, MCMC + particle filter | yes, 2009-2012 | no costs in the VXX test | RV forecasts up to 50% better; VXX rule Sharpe about 2 | volatility forecasting only |
| He et al. (2023) | 47 Chinese commodity futures, minute | Kalman hedge ratio pairs | yes | claimed, rate not found | OOS monthly Sharpe 18 | implausible; weak editing; not relied on |
| Li, Xing, Chen (2019) | NASDAQ stocks, trade durations | 2-state regime switching with LOB-driven transitions | yes (statistical fit) | n/a | two regimes, one at about 1e-4 s | regimes partly at speeds retail cannot see |
| Dahlhaus, Neddermeyer (2013) | transaction data | particle filter spot vol with microstructure noise | n/a | n/a | few ms per update with 500 particles | feasibility only |
| Cartea, Karyampas (2009/2011) | equities, high frequency | Kalman efficient price | simulation and data | n/a | lower RMSE volatility | measurement only |
| Bulla et al. (2011) | equity indices, daily | 2-state HMM gate | yes | 10 bp one way | risk -41%, excess return 18.5 to 201.6 bp a year | positive gate evidence, but daily |
| Engel (1994); Bessec, Bouabdallah (2005) | FX quarterly; Monte Carlo | Markov switching forecasts | yes | n/a | no MSE gain; misclassification dominates | negative for regime forecasting |

What is missing, stated as a gap rather than a finding: I found no study that uses a Kalman filter, particle filter
or HMM to gate or time passive limit orders on a CME futures contract, out of sample, net of costs, at retail
latency. The closest evidence is either (a) the right market at the wrong horizon or side of the book (1-minute
aggressive momentum), (b) the right idea at the wrong frequency (daily HMM gates), or (c) estimation results with no
trading. The section 6 protocol is designed so that the pilot can produce such a test without the usual biases.

---

##### 6. How a regime model could gate a passive strategy without adding hidden trials

A gate is a rule "post the passive order only when the filtered state is X". It adds hidden trials in five ways. Each
has a countermeasure that can be written into a pre-registration. These are proposals for the lead; the selection
rules themselves are the lead's decision.

1. **Model choices made after seeing results.** K, the observation vector, the sampling interval, the emission
   family, the threshold, the training window, the refit schedule, the EM starting values and stopping rule are all
   researcher choices. Countermeasure: fix every one in the declaration, with its hash, before the evaluation data are
   touched. Every alternative actually run counts into N, including ones abandoned for bugs. A deterministic rule for
   multiple EM starts (for example 5 fixed seeds, keep the highest training likelihood) is one configuration, not
   five, because it selects on training likelihood only.
2. **Look-ahead through smoothing or Viterbi.** Section 4.5 shows the mechanism and its size. Countermeasure: the
   gate input is the filtered probability xi_{t|t} computed with parameters frozen from the training window; the
   code computes it with a forward pass only, and a unit test asserts that the gate value at t is unchanged when data
   after t are deleted (the test that example (b) passes for filtered probabilities and fails for Viterbi).
3. **Parameter leakage.** Parameters fitted on the whole sample carry information from the evaluation window even if
   the filter itself is causal. Countermeasure: fit on the training window only; leave an embargo between training
   and evaluation of at least one trading day (longer than the 60 s markout and than the slow regime's expected
   duration); if refits are allowed, use expanding or rolling windows that end before each evaluation day, by a
   schedule fixed in advance.
4. **Label switching.** An HMM's states have no names; "state 2" can be the calm one in one fit and the turbulent
   one in the next. Countermeasure: define the gated state by a property (the state with the larger emission
   variance), not by its index.
5. **Survivor accounting.** A gate that posts fewer orders can look better per fill while earning less per order.
   Countermeasure: the test statistic is per decision opportunity (per order the ungated strategy would have posted),
   with unposted and unfilled orders scored as zero, compared with the ungated baseline on the same days (paired by
   day). The fill rule must be TopstepX's trade-through rule, not touch fills.

Two further points that are about honesty rather than leakage:

- **The simple competitor.** A filtered HMM probability is, in practice, close to a smooth function of a recent
  realised-volatility estimate. If the HMM gate passes, the natural question is whether a fixed threshold on an
  EWMA of squared mid changes would have done as well. Testing both adds one trial. Declaring in advance that only
  the simple gate is tested is also a valid choice, and cheaper in N.
- **Regime models already tried.** C3_lead_draft.md item 4 notes that "[quote removed: 18 words]". Those earlier gates were on 1-minute bars
  for directional rules. A gate for passive orders on order-book data is a different hypothesis, but the lead should
  decide whether the earlier gate tests bear on its prior.

---

##### 7. Compute summary and cloud prices

| Method | Typical job on 4 months of one contract | Measured on the laptop (synthetic) | Needs a bigger machine? |
|---|---|---|---|
| Kalman local level | filter + MLE on 1.87 M one-second steps | 0.85 s per 1 M steps (loop); 0.074 s per 10 M (steady state); MLE 0.68 s on 1 M | no |
| Kalman hedge ratio | 2-state filter on two contracts | same order as above | no |
| EKF / UKF | 2L+1 evaluations per step | not measured; seconds to a minute by scaling | no |
| Particle filter (SV) | filtering, 1,000 particles | 5.39 s per 100 k steps CPU; GPU 2.26 s for 10 k steps x 100 k particles (4 MB) | no for filtering; particle MCMC estimation about 11.6 CPU-days at 10 k iterations, avoidable |
| HMM (2 states) | Baum-Welch, 10 iterations | 27.3 s on 200 k steps; about 4.5 min on 1.87 M | no |

Current cloud prices, for reference only (fetched 2026-10-21; pages saved): Lambda lists "NVIDIA A10 24 GB 30 226 GiB
1.3 TiB SSD $1.29" per GPU-hour and "NVIDIA A100 PCIe 40 GB ... $1.99" (lambda_pricing.html.txt); RunPod lists "RTX
4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr" and "RTX 3090 24 GB VRAM 125 GB RAM 16 vCPUs $ 0.5 /hr"
(runpod_pricing.html.txt); Hetzner lists dedicated-vCPU cloud servers "starting from max/mo. € 43.49 per month, excl.
VAT" (hetzner_cloud.html.txt). None of the methods in this section needs them. The one job that might, particle-MCMC
parameter estimation, is avoidable (section 3.7); if done anyway, 100 GPU-hours on the RunPod RTX 4090 would cost
about $89.

---

##### 8. Candidate hypotheses in one table (proposals; declarations and counts are the lead's)

| ID | Feature or gate | Outcome | Statistic | Sample (assumption: markout sd 1.5 ticks) | N added if fully fixed in advance |
|---|---|---|---|---|---|
| H-KF1 | sign of filtered efficient price minus mid at placement | 10 s markout of fills | difference of means, day-clustered t > 3.0 | about 1,063 fills per group for 0.25 tick | +1 (up to +12 with observation, sampling and horizon variants) |
| H-PF1 | filtered SV spot volatility above training median | 10 s markout of fills | difference of means, day-clustered t > 3.0 | as H-KF1 | +1 (+1 more for an EWMA competitor) |
| H-HMM1 | filtered turbulent probability < 0.5 gates posting | per-order outcome (markout + half-spread if filled, 0 if not) | paired-by-day t > 3.0, gated minus ungated | detects 0.43 s_D with 80 days | +1 (+18 for a K x feature x threshold grid) |
| H-HMM2 | filtered thin-book probability | queue time and 10 s markout | difference of means, day-clustered | as H-KF1 per group | +1 |
| (none) | dynamic hedge ratio | spread trade | n/a | needs a second contract | not testable on the one-contract pilot |

The power numbers use z = 3.0 (the program's t bar) and power 0.8: n per group = 2 x 3.8416^2 x (sigma/d)^2 =
29.52 (sigma/d)^2. The pilot's measured markout dispersion and the intraclass correlation of fills within a day must
replace the 1.5-tick assumption before any declaration.

---

##### 9. Verdicts (for this program)

| Method | Verdict | Reason |
|---|---|---|
| Kalman filter, local level (efficient price + noise) | maybe | Cheap and exact for its assumptions, and the q/r decomposition is a useful pilot measurement. As a signal it is an EWMA with a principled span; the sub-second deviations it could detect are what co-located firms trade first. Worth one pre-registered test (H-KF1) at most. |
| Kalman filter, dynamic hedge ratio | skip | Needs a second contract the pilot does not buy, pays two round trips, and the cost-inclusive evidence found is either gross-only (Montana et al.) or implausible (He et al.). |
| Extended / unscented Kalman | skip as a separate method | An implementation detail of a nonlinear model. If a nonlinear model is used, fix the variant in advance; never choose it on results. |
| Particle filter (SV) | skip for now | Filtering is cheap, but at one-second sampling it should add little over an EWMA of squared changes; parameter estimation is the hard, expensive part, and no cost-inclusive intraday trading evidence was found. Revisit only if the pilot shows that discreteness (tick-grid noise) dominates. |
| HMM / Hamilton regime switching as a gate | maybe (one pre-registered gate; worth one test, not evidence of an intraday effect) | The only method here with a clear role for a passive strategy: deciding when not to post. Positive out-of-sample, cost-inclusive evidence exists for HMM gates at daily frequency (Bulla et al.), and the computation is minutes on the laptop. The risks (look-ahead via smoothing or Viterbi, label switching, configuration grids) are controllable by the section 6 protocol. Expect a modest effect; the regime-forecasting literature (Engel; Bessec and Bouabdallah) warns that misclassification erodes gains. |
| HMM as a return forecaster (directional) | skip | The program's directional tests failed on cost; the one intraday futures HMM study found is pre-cost dominated, one year long, and aggressive. |

---

##### References

Saved files are under `reports/stage_e28_briefs/pages/C2_Filter/` (sha256 in `log.tsv`).

1. Kalman, R. E. (1960). A new approach to linear filtering and prediction problems. Transactions of the ASME,
   Journal of Basic Engineering 82 (Series D), 35-45. Copy: cs.yale.edu/homes/yry/readings/general/Kalman1960.pdf.
   File: kalman_1960.pdf/.txt.
2. Welch, G., Bishop, G. (2004 revision). An Introduction to the Kalman Filter. UNC-Chapel Hill TR 95-041.
   techreports.cs.unc.edu/papers/95-041.pdf. File: welch_bishop_kf_intro.pdf/.txt.
3. [quote removed: 20 words] 57(2), 357-384. Copy: users.ssc.wisc.edu/~bhansen/718/Hamilton1989.pdf (scanned). File:
   hamilton_1989.pdf.
4. Hamilton, J. D. (2005). Regime-Switching Models. Prepared for the Palgrave Dictionary of Economics.
   econweb.ucsd.edu/~jhamilto/palgrav1.pdf. File: hamilton_palgrave_regime.pdf/.txt.
5. [quote removed: 20 words] 77(2), 257-286. Copy: cs.ubc.ca/~murphyk/Bayes/rabiner.pdf (scanned). File:
   rabiner_1989.pdf.
6. Jurafsky, D., Martin, J. H. (draft of August 2026). Speech and Language Processing, Appendix A: Hidden Markov
   Models. web.stanford.edu/~jurafsky/slp3/A.pdf. File: jurafsky_martin_hmm_appendix.pdf/.txt.
7. Doucet, A., Johansen, A. M. (2011). A tutorial on particle filtering and smoothing: fifteen years later. In
   Handbook of Nonlinear Filtering, Oxford University Press. stats.ox.ac.uk/~doucet/doucet_johansen_tutorialPF2011.pdf.
   File: doucet_johansen_pf_tutorial.pdf/.txt.
8. Gordon, N. J., Salmond, D. J., Smith, A. F. M. (1993). Novel approach to nonlinear/non-Gaussian Bayesian state
   estimation. IEE Proceedings F 140(2). [not fetched; cited through Doucet and Johansen ref. 22]
9. Wan, E. A., van der Merwe, R. (2000). The unscented Kalman filter for nonlinear estimation. IEEE AS-SPCC.
   groups.seas.harvard.edu/courses/cs281/papers/unscented.pdf. File: wan_vandermerwe_ukf.pdf/.txt.
10. Kim, S., Shephard, N., [quote removed: 18 words] Working-paper copy: econwpa.ub.uni-muenchen.de/econ-wp/em/papers/
    9610/9610002.pdf. File: ksc_1998_sv_wp.pdf/.txt.
11. Cartea, A., Karyampas, D. (2009). Volatility and covariation of financial assets: a high-frequency analysis.
    UC3M Working Paper 09-76 (forthcoming Journal of Banking and Finance). e-archivo.uc3m.es/bitstream/10016/5904/1/
    wb097609.pdf. File: cartea_karyampas_2009.pdf/.txt.
12. Owens, J. P., Steigerwald, D. G. (2006). Noise reduced realized volatility: a Kalman filter approach. Advances in
    Econometrics 20. Copy: webarchive.ucr.edu/.../DougSteigerwald.pdf. File: owens_steigerwald.pdf/.txt.
13. Ho, M., Xin, J. [quote removed: 17 words] arXiv 1602.02185. File: ho_xin_2016_sparse_kf.pdf/.txt.
14. Mertens, L. P., Ciacci, A., Lillo, F., Livieri, G. (2022). Liquidity fluctuations and the latent dynamics of
    price impact. Quantitative Finance 22(1), 149-169. [unverified: repository landing page only, via WebFetch]
15. Palomar, D. P. Portfolio Optimization (online book), section 15.6 Kalman pairs trading.
    bookdown.org/palomar/portfoliooptimizationbook/15.6-kalman-pairs-trading.html. File: palomar_book_kalman_pairs.html.
16. Montana, G., Triantafyllopoulos, K., Tsagaris, T. (2009). Flexible least squares for temporal data mining and
    statistical arbitrage. arXiv 0709.3884. File: montana_etal_0709_3884_fls.pdf/.txt.
17. Triantafyllopoulos, K., Montana, G. (2011). Dynamic modeling of mean-reverting spreads for statistical
    arbitrage. arXiv 0808.1710. File: triantafyllopoulos_montana_0808_1710.pdf/.txt (fetched; not quoted).
18. He, C., Wang, T., Liu, X., Huang, K. (2023). An innovative high-frequency statistical arbitrage in Chinese
    futures market. Journal of Innovation & Knowledge 8(4), 100429. File: he_etal_2023_jik.html/.txt.
19. Stroud, J. R., Johannes, M. S. (2014). Bayesian modeling and forecasting of 24-hour high-frequency volatility.
    JASA 109, 1368-1384. arXiv 1211.2961. File: stroud_johannes_2014.pdf/.txt.
20. Dahlhaus, R., Neddermeyer, J. C. (2013). On-line spot volatility-estimation and decomposition with nonlinear
    market microstructure noise models. arXiv 1006.1860. File: arxiv_1006_1860_spotvol_pf.pdf/.txt.
21. Christensen, H. L., Godsill, S. J., Turner, R. E. (2020). Hidden Markov models applied to intraday momentum
    trading with side information. arXiv 2006.08307. File: christensen_godsill_turner_2020_hmm_momentum.pdf/.txt.
22. Bulla, J., Mergner, S., Bulla, I., Sesboüé, A., Chesneau, C. (2011). Markov-switching asset allocation: do
    profitable strategies exist? Journal of Asset Management 12(5). MPRA 21154. File: bulla_etal_2011_ms_allocation.pdf/.txt.
23. Engel, C. (1994). Can the Markov switching model forecast exchange rates? Journal of International Economics 36,
    151-165. File: engel_1994_ms_fx.pdf/.txt.
24. Bessec, M., Bouabdallah, O. (2005). What causes the forecasting failure of Markov-switching models? A Monte Carlo
    study. EconWPA 0503018 (later Studies in Nonlinear Dynamics & Econometrics). File: bessec_bouabdallah_2005.pdf/.txt.
25. Dacco, R., Satchell, S. (1999). Why do regime-switching models forecast so badly? Journal of Forecasting 18(1),
    1-16. [unverified: abstract via search result only]
26. Li, Z., Xing, H., Chen, X. (2019). A multifactor regime-switching model for inter-trade durations in the limit
    order market. arXiv 1912.00764. File: arxiv_1912_00764.pdf/.txt.
27. Campi, L., Zabaljauregui, D. (2020). Optimal market making under partial information with general intensities.
    Applied Mathematical Finance. arXiv 1902.01157. File: arxiv_1902_01157_mm_hmm.pdf/.txt.
28. Brigida, M. (2020). Applied Finance Letters, article 268. [unverified: search snippet only; download failed]
29. Chen, R., Feng, Y., Palomar, D. (2016). Forecasting intraday trading volume: a Kalman filter approach. SSRN
    3101695. [not fetched (SSRN blocks); the CRAN intradayModel manual that implements it is saved as
    cran_intradaymodel.pdf but not quoted]
30. Databento schema pages: mbp-10, tbbo, mbo (databento.com/docs/schemas-and-data-formats/...). Files:
    databento_mbp10.html, databento_tbbo.html, databento_mbo.html (+ .txt).
31. Price pages: lambda.ai/pricing, runpod.io/pricing, hetzner.com/cloud. Files: lambda_pricing.html,
    runpod_pricing.html, hetzner_cloud.html (+ .txt).
32. PyPI metadata: filterpy, pykalman, hmmlearn, statsmodels, particles. Files: pypi_<name>.json.

---

##### Evidence table (claim | source | verbatim quote | saved file)

| # | Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|---|
| E1 | Kalman's paper derives a recursion for the error covariance that yields the optimal filter | Kalman 1960 | [quote removed: 17 words] (bracket: letter clipped by pdftotext) | kalman_1960.txt |
| E2 | KF model and noise assumptions | Welch, Bishop | "They are assumed to be independent (of each other), white, and with normal probability distributions" | welch_bishop_kf_intro.txt |
| E3 | Gain minimises posterior error covariance | Welch, Bishop | "the gain or blending factor that minimizes the a posteriori error covariance" | welch_bishop_kf_intro.txt |
| E4 | Gain and covariance converge when Q, R constant | Welch, Bishop | [quote removed: 20 words] | welch_bishop_kf_intro.txt |
| E5 | EKF is an approximation that breaks normality | Welch, Bishop | [quote removed: 19 words] | welch_bishop_kf_intro.txt |
| E6 | UT accuracy | Wan, van der Merwe | "approximations that are accurate to the third order for Gaussian inputs for all nonlinearities" | wan_vandermerwe_ukf.txt |
| E7 | Efficient price plus noise decomposition by Kalman filter | Cartea, Karyampas | [quote removed: 21 words] | cartea_karyampas_2009.txt |
| E8 | Observation equation of the noise model | Cartea, Karyampas | [quote removed: 25 words] | cartea_karyampas_2009.txt |
| E9 | Kalman weights for realized volatility, shown in simulation | Owens, Steigerwald | [quote removed: 27 words] | owens_steigerwald.txt |
| E10 | Kalman-EM handles asynchrony and noise | Ho, Xin | "One technique for addressing both asynchronous returns and market microstructure is the Kalman-EM (KEM) algorithm" | ho_xin_2016_sparse_kf.txt |
| E11 | Kalman replaces rolling least squares for hedge ratios | Palomar book 15.6 | [quote removed: 33 words] | palomar_book_kalman_pairs.html.txt |
| E12 | Kalman pairs strategy claims OOS profit after costs (implausible) | He et al. 2023 | [quote removed: 18 words] | he_etal_2023_jik.html.txt |
| E13 | Reference-list error in He et al. | He et al. 2023 | [quote removed: 22 words] | he_etal_2023_jik.html.txt |
| E14 | FLS/Kalman stat-arb results are gross of costs | Montana et al. | [quote removed: 17 words] | montana_etal_0709_3884_fls.txt |
| E15 | Particle filters avoid local linearisation | Doucet, Johansen | [quote removed: 17 words] | doucet_johansen_pf_tutorial.txt |
| E16 | SV model used as the standard example | Doucet, Johansen | "[quote removed: 20 words]" (layout joined) | doucet_johansen_pf_tutorial.txt |
| E17 | Resampling rule by ESS | Doucet, Johansen | [quote removed: 23 words] | doucet_johansen_pf_tutorial.txt |
| E18 | Degeneracy is inevitable over many steps | Doucet, Johansen | "some degree of degeneracy is inevitable in all but trivial cases" | doucet_johansen_pf_tutorial.txt |
| E19 | Parameter estimation unsolved in general | Doucet, Johansen | [quote removed: 17 words] | doucet_johansen_pf_tutorial.txt |
| E20 | SV canonical model | Kim, Shephard, Chib | "The canonical model in this class for regularly spaced data is" | ksc_1998_sv_wp.txt |
| E21 | Particle filter for transaction-level spot vol, ms per update | Dahlhaus, Neddermeyer | [quote removed: 21 words] | arxiv_1006_1860_spotvol_pf.txt |
| E22 | SV with particle filters improves OOS RV forecasts on S&P futures | Stroud, Johannes | [quote removed: 16 words] | stroud_johannes_2014.txt |
| E23 | SV MCMC run time | Stroud, Johannes | [quote removed: 21 words] | stroud_johannes_2014.txt |
| E24 | Time-of-day seasonality in intraday futures volatility | Stroud, Johannes | "seasonal components capturing time of the day patterns" | stroud_johannes_2014.txt |
| E25 | Hamilton's filter and ML estimation | Hamilton 1989 | "[quote removed: 32 words]" | hamilton_1989.pdf (page 357, read from page image) |
| E26 | Markov transition probabilities | Hamilton 2005 | "[quote removed: 22 words]" | hamilton_palgrave_regime.txt |
| E27 | Filtered probability definition and data set | Hamilton 2005 | "[quote removed: 21 words]" | hamilton_palgrave_regime.txt |
| E28 | Smoothed probabilities use later data | Hamilton 2005 | [quote removed: 33 words] | hamilton_palgrave_regime.txt |
| E29 | ML by maximising the filter's likelihood | Hamilton 2005 | [quote removed: 17 words] | hamilton_palgrave_regime.txt |
| E30 | Number of regimes cannot be chosen by a standard LR test | Hamilton 2005 | "the likelihood ratio test does not have the usual χ2 limiting distribution" | hamilton_palgrave_regime.txt |
| E31 | HMM three problems | Rabiner 1989 | "three fundamental problems" (for HMM design) | rabiner_1989.pdf (page 257, read from page image) |
| E32 | Forward algorithm cost | Jurafsky, Martin | "we use an efficient O(N 2 T ) algorithm called the forward algorithm" | jurafsky_martin_hmm_appendix.txt |
| E33 | Baum-Welch is EM | Jurafsky, Martin | [quote removed: 23 words] (line breaks joined) | jurafsky_martin_hmm_appendix.txt |
| E34 | Viterbi recursion | Jurafsky, Martin | "vt ( j) = max vt−1 (i) ai j b j (ot )" | jurafsky_martin_hmm_appendix.txt |
| E35 | HMM on E-mini 1-min: pre-cost Sharpe > 2 | Christensen et al. | "it is shown that pre-cost the models have a Sharpe ratio in excess of 2.0" | christensen_godsill_turner_2020_hmm_momentum.txt |
| E36 | Costs cut that Sharpe by about 15% | Christensen et al. | "Post-cost results reduce the Sharpe ratio of the HMM strategies by approximately 15%" (hyphenation joined) | christensen_godsill_turner_2020_hmm_momentum.txt |
| E37 | HMM gate OOS with stated costs | Bulla et al. | "transaction costs are fixed at 10 basis points (0.10%) for a one-way trade" | bulla_etal_2011_ms_allocation.txt |
| E38 | HMM gate lowers risk and adds excess return (daily) | Bulla et al. | "Portfolio risk is lowered by an average of 41% for all markets under consideration" | bulla_etal_2011_ms_allocation.txt |
| E39 | Regime model no better than random walk (FX) | Engel 1994 | [quote removed: 20 words] | engel_1994_ms_fx.txt |
| E40 | Misclassification drives MS forecast failure | Bessec, Bouabdallah | "[quote removed: 16 words]" (ligature restored) | bessec_bouabdallah_2005.txt |
| E41 | Two duration regimes in NASDAQ LOB driven by HFT behaviour | Li, Xing, Chen | [quote removed: 17 words] | arxiv_1912_00764.txt |
| E42 | One regime is sub-millisecond | Li, Xing, Chen | [quote removed: 20 words] | arxiv_1912_00764.txt |
| E43 | Market making with hidden-Markov intensities (theory) | Campi, Zabaljauregui | "unobservable factors modelled by a hidden Markov chain" | arxiv_1902_01157_mm_hmm.txt |
| E44 | mbp-10 content | Databento | [quote removed: 18 words] | databento_mbp10.html.txt |
| E45 | tbbo content | Databento | [quote removed: 18 words] | databento_tbbo.html.txt |
| E46 | mbo content | Databento | [quote removed: 29 words] | databento_mbo.html.txt |
| E47 | GPU rental price | RunPod | "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr" | runpod_pricing.html.txt |
| E48 | GPU rental price | Lambda | "NVIDIA A10 24 GB 30 226 GiB 1.3 TiB SSD $1.29" | lambda_pricing.html.txt |
| E49 | CPU server price | Hetzner | "starting from max/mo. € 43.49 per month, excl. VAT" | hetzner_cloud.html.txt |
| E50 | Software versions | PyPI | pykalman "0.11.2", "An implementation of the Kalman Filter, Kalman Smoother, and EM algorithm in Python"; hmmlearn "0.3.3", "Hidden Markov Models in Python with scikit-learn like API"; particles "0.4", "Sequential Monte Carlo in Python" | pypi_pykalman.json, pypi_hmmlearn.json, pypi_particles.json |

Measured numbers (not quotes): C2F_bench_results.json and C2F_examples.json in work/C2_Filter/.

---

##### Gaps, failures and limits (log)

- No study found that tests a Kalman, particle-filter or HMM signal for timing or gating PASSIVE orders on CME
  futures, out of sample, net of costs, at retail latency. Reported as a gap, not as evidence against.
- Fetch failures: Aït-Sahalia, Mykland and Zhang (2005) Princeton copy (404); Ang and Timmermann regime survey
  (Columbia returned an HTML page); Brigida (2020) download (22 bytes); Mertens et al. (2022) full text not in the
  LSE repository (abstract only via WebFetch, not saved); Chen, Feng and Palomar (2016) is on SSRN, which blocks this
  machine; Dacco and Satchell (1999) paywalled. Each is marked [unverified] or not used.
- Scanned PDFs: Hamilton (1989) and Rabiner (1989) have no text layer and no OCR tool is installed; one page of each
  was read from its image for the quotes in E25 and E31. Their equations are cited through Hamilton (2005, text) and
  Jurafsky and Martin (text) instead.
- pdftotext dropped most symbols from Wan and van der Merwe's UKF equations (15) to (18) and mangled Doucet and
  Johansen's formulas; the equations in sections 2.2 and 3.2 are restatements in standard notation, labelled as such.
- The 1.5-tick markout standard deviation in the power calculations is an assumption, not a measurement; the pilot
  replaces it. The design effect of day clustering was not estimated.
- He et al. (2023): I could not locate the transaction-cost rate in the saved HTML by grep; the paper is flagged, not
  relied on.
- WebSearch calls used: 17 of the 60 budgeted. No budget notice was received. Firecrawl and Scrapling were not
  needed (no terms checks were required).
- No market data was read; all measured numbers are on synthetic data. No Databento, broker, TopstepX or ProjectX
  call; no keys read.

##### Corrections after review (Stage E.28, MathReviewer G1)

- MG1-14: Stroud-Johannes summary corrected: the SV rules were short the VIX index (long the VXX) on 396 to 551 of the days; the Sharpe range and conclusion are unchanged.
- MG1-15: H-KF1 parenthetical replaced so the sign condition is unambiguous (efficient price on the order's own side of the mid, fill more likely adverse).
- MG1-16: "within 0.01%" changed to "within 0.012%".
- MG1-17: "exactly the regime changes" changed to "mostly the regime changes".
- MG1-19: likelihood description now notes steady-state K and F, exact only asymptotically.
- Not applied: MG1-18 (needs lead, verdict wording). See reports/stage_e28_briefs/R_fix_G1.md.


### 2.6 Random-matrix cleaning, Bayesian shrinkage, information theory

Source file: reports/stage_e28_briefs/C2_StatsRMT.md.

#### E.28 methods brief, Part C2: random-matrix covariance cleaning, Bayesian shrinkage, information theory

Worker: C2_StatsRMT (MethodReader, opus). Written 2026-10-21 PDT, starting 02:44. Pages:
`reports/stage_e28_briefs/pages/C2_StatsRMT/` (log: `log.tsv`, one row per fetch, including failed fetches).
Scripts and outputs: `reports/stage_e28_briefs/work/C2_StatsRMT/` (`C2_StatsRMT_examples.py`, its output
`C2_StatsRMT_examples.json` (sha256 7eaf690d...6a), run log `C2_StatsRMT_examples.log`, and the fetch helper
`C2_StatsRMT_fetch.sh`). Every number marked "measured" comes from that JSON. The script uses synthetic data only,
with a fixed seed (20261021). No market data was read, nothing was registered, and N stays 538.

How to read this section. Section 0 ties these methods to the statistics the program already uses (DSR, PBO,
Holm, N). Part I (sections 1 to 4) covers random-matrix theory (RMT) and covariance shrinkage. Part II (sections 5
to 8) covers James-Stein, empirical Bayes, hierarchical models and Bayesian model averaging. Part III (sections 9
to 13) covers entropy, Lempel-Ziv, approximate entropy, mutual information and transfer entropy. Each method has
the eight items the brief asks for: (1) idea, (2) equations, (3) data, (4) what it estimates, (5) worked example,
(6) pilot hypothesis, (7) compute, (8) evidence. Section 14 summarizes compute and price, section 15 collects the
candidate hypotheses, section 16 gives verdicts, then come references, the evidence table and the gaps log.

Quotes are verbatim from saved text files (pdftotext output of the saved PDFs, or de-tagged HTML/XML). pdftotext
mangles some symbols (Greek letters, fraction bars, sums). Where a quoted line is mangled I say so and restate the
equation in clean notation beside it. Candidate hypotheses in this file are inputs for the lead. They are not
declarations, and the trial-count figures are what each would add if the lead chose to register it.

The short version. For a one-contract order-book program, RMT covariance cleaning has almost nothing to clean: with
40 book fields and about 2 million one-second snapshots, q = N/T is 2e-5 and the Marchenko-Pastur noise band
collapses to [0.991, 1.009] (measured, section 1). RMT and shrinkage matter on the multiple-testing side: the
matrix of the program's trial returns (538 trials by about 1,250 days) has q = 0.43, and empirical-Bayes shrinkage
is a direct alternative or complement to the DSR. The information-theory tools are usable as features and
lead-lag screens on one contract. The published evidence says predictability measured this way does not by itself
pay the spread.

---

##### 0. Where these methods meet the program's existing statistics

The verdict code computes the DSR from each trial's Sharpe ratio, its sample length, skew and kurtosis, the trial
count N and the cross-sectional variance of the trials' Sharpe ratios (`screening/stage_e_verdict.py`, `dsr_table`:
"the Sharpe variance over ``variance_over`` (population variance)"). The deflation benchmark is the expected
maximum Sharpe ratio of N independent null trials (Bailey and López de Prado 2014, eq. 1 (restated under eq. 2) and Appendix 1, file
`bailey_lopezdeprado_2014_dsr.txt`):

    E[max SR] ~ sqrt(V) * [ (1 - g) * PhiInv(1 - 1/N) + g * PhiInv(1 - 1/(N e)) ]

where V is the variance of the estimated Sharpe ratios across trials, g = 0.5772 is the Euler-Mascheroni constant,
PhiInv is the standard normal quantile function and e = 2.718. The DSR is then the probabilistic Sharpe ratio
evaluated against that benchmark:

    DSR = Phi( (SR_hat - SR0) * sqrt(T - 1) / sqrt(1 - skew * SR_hat + (kurt - 1)/4 * SR_hat^2) ),  SR0 = E[max SR]

with SR_hat the selected trial's per-period Sharpe ratio, T its number of returns, skew and kurt its sample
skewness and (non-excess) kurtosis, and Phi the standard normal distribution function. The paper's text is mangled
in extraction at the equation itself; the surrounding sentence reads "[quote removed: 16 words]" and it names the inputs: "the number of independent trials
carried out (N); ii) the variance of the backtest results".

Three places where Part I to III methods touch this machinery:

1. **N is "independent" trials.** The paper says so explicitly: [quote removed: 32 words] Random-matrix tools (section 1, item 6) and entropy of the eigenvalue spectrum (section 9)
   give estimates of an effective N from the correlation matrix of trial returns. The program's rule counts every
   configuration into N. Section 1 measures how much that rule overstates the benchmark (about 8% in one design).
2. **Shrinkage is the Bayesian answer to the winner's curse that DSR answers by deflation.** The DSR paper itself
   frames it that way: [quote removed: 23 words] Sections 5 to 7 give the shrinkage versions.
3. **PBO/CSCV and Holm are model-free.** Bayesian model averaging (section 8) and hierarchical models (section 7)
   replace "pick the best and correct" with "average or pool and report the posterior". They change what is
   selected, so under V43 the pooling rule itself must be frozen before data and every configuration it pools still
   counts into N.

---

#### Part I. Random-matrix theory and covariance shrinkage

##### 1. Marchenko-Pastur law and eigenvalue clipping (Laloux, Cizeau, Bouchaud and Potters 1999)

**(1) Idea.** Estimate a correlation matrix from T observations of N series. Even if the true correlation is the
identity (no correlation at all), the sample eigenvalues spread out over a band whose width depends only on
q = N/T. The Marchenko-Pastur (MP) law gives that band. Sample eigenvalues inside the band cannot be told apart from
noise; eigenvalues above it carry information (market factor, sectors). "Clipping" keeps the eigenvalues above the
band and replaces those inside it by their average.

**(2) Equations.** Let X be a T x N matrix of returns, each column demeaned and scaled to unit variance, and
E = X'X / T the sample correlation matrix with eigenvalues lambda_1 >= ... >= lambda_N. If the entries of X are
i.i.d. with variance sigma^2 and N, T -> infinity with q = N/T fixed in (0, 1], the empirical density of the
eigenvalues converges to

    rho(lambda) = sqrt( (lambda_+ - lambda)(lambda - lambda_-) ) / (2 pi q sigma^2 lambda),  lambda in [lambda_-, lambda_+]
    lambda_+-  = sigma^2 (1 +- sqrt(q))^2

Laloux et al. write it with Q = T/N (file `laloux_1999_noise_dressing.txt`, eq. 3; the line reads, mangled,
"λmax min = σ 2 (1 + 1/Q ± 2 1/Q)", which is sigma^2 (1 + 1/Q +- 2 sqrt(1/Q)), the same expression since
(1 +- sqrt(q))^2 = 1 + q +- 2 sqrt(q)). Assumptions: independent, identically distributed entries with finite
variance; no autocorrelation; stationarity. Derivation summary: the Stieltjes transform g(z) = (1/N) tr (zI - E)^-1
of a Wishart matrix satisfies a quadratic equation in the large-N limit (the "fundamental equation" of RMT);
solving it and taking the imaginary part of g just below the real axis gives rho. Bun et al. (2017) derive it in
their chapter 3.

Clipping (Bun et al. 2017, eq. 7.55, file `bun_bouchaud_potters_2017_cleaning.txt`):

    Xi_clip = sum_i xi_i u_i u_i',   xi_i = lambda_i if lambda_i >= (1 + sqrt(q))^2, else lambda_bar

where u_i are the sample eigenvectors (kept unchanged) and lambda_bar is chosen so that the trace is preserved
(Tr Xi_clip = Tr E = N). Bun et al.: [quote removed: 33 words] (the sqrt is lost in extraction: lambda_+ = (1 + sqrt(q))^2).

Why it matters for portfolios. For a minimum-variance portfolio built from E, the realized out-of-sample risk
exceeds the true optimal risk by about 1/(1 - q): Bun et al. state [quote removed: 38 words]

**(3) Data.** Many series observed over the same times: N assets (or N strategies, or N features) by T periods.
One CME contract's mbp-10/mbo/tbbo data gives one price series. The method applies only if N is formed some other
way: (a) N order-book fields (10 bid and 10 ask prices and sizes = 40) at T snapshots, or (b) N candidate
strategy configurations at T days. For (a) four months are far more than enough, so cleaning has nothing to do.
For (b) the data is the program's own trial-return matrix, not Databento data.

**(4) Estimates / decides.** A cleaned correlation (or covariance) matrix; the number of eigenvalues above the
noise band (the number of "factors"); a null test of "no correlation structure".

**(5) Worked examples (measured, part A of the script; arithmetic shown).**

| Setting | N | T | q = N/T | lambda_- = (1 - sqrt q)^2 | lambda_+ = (1 + sqrt q)^2 |
|---|---|---|---|---|---|
| Laloux et al. S&P 500 (check) | 406 | 1309 | 0.310 | (1 - 0.557)^2 = 0.196 | (1 + 0.557)^2 = 2.424 |
| 45 CME roots, 4 years daily | 45 | 1000 | 0.045 | (1 - 0.212)^2 = 0.621 | (1 + 0.212)^2 = 1.469 |
| 538 trials, 5 years daily | 538 | 1250 | 0.430 | (1 - 0.656)^2 = 0.118 | (1 + 0.656)^2 = 2.742 |
| one contract, 40 book fields, 1 s, 84 days x 6.5 h | 40 | 1,965,600 | 2.0e-5 | 0.991 | 1.009 |

Laloux et al. found the largest S&P eigenvalue "25 times larger than the predicted λmax" and that the MP fit
[quote removed: 19 words] For the one-contract case the band is 1 +- 0.009: any book-field correlation that matters
is far outside it, so the MP law has nothing to say. That is the honest core of this section.

**Item 6 below uses the trial matrix, where q is large.** Measured, part B: 200 null trials (true Sharpe 0) in 5
clusters of 40, correlation 0.6 inside a cluster and 0.1 across, T = 750 days, 400 Monte Carlo repetitions.

| Quantity | Value |
|---|---|
| Monte Carlo mean of the maximum daily Sharpe among 200 trials | 0.0849 |
| DSR formula with N = M = 200 (all trials counted) | 0.0913 (+7.6%) |
| N that makes the DSR formula match the Monte Carlo | 112 |
| Bailey-López de Prado N_hat = rho_bar + (1 - rho_bar) M, rho_bar = 0.198 | 160.7, giving 0.0890 |
| Exponential of the Shannon entropy of normalized eigenvalues ("effective rank") | 37.4, giving 0.0714 |
| Participation ratio (sum lambda)^2 / sum lambda^2 | 11.9, giving 0.0549 |
| Number of eigenvalues above the MP edge (2.30) | 5, giving 0.0394 |

Reading: the MP count finds the 5 clusters (the true top eigenvalues are 40.4, 20.4 x 4), but the number of
factors is not the number of independent trials. Trials correlated at 0.6 are far from duplicates, and using N = 5
would understate the selection benchmark by more than half: an anti-conservative error. Counting every trial
(N = M) overstates the benchmark by about 7% here (0.7 points of it is the formula's asymptotic approximation and the rest is the correlation), a conservative error. The Bailey-López de Prado interpolation (their
eq. 9, mangled in extraction; restated here) came closest without going below the Monte Carlo value. This is one
synthetic design; the ordering may change with other correlation structures.

**(6) Pilot hypothesis.** The pilot (fill rates, queue times, 1/10/60 s markouts of a 1-lot passive order on one
contract) has no cross-section for RMT to clean. Two uses remain, both on the multiple-testing side:
- *Candidate R1 (reporting, not a trading hypothesis):* "[quote removed: 26 words]"
  Statistic: the three estimates from the daily markout-P&L matrix of the K configurations. Sample: needs T well
  above K (q < 0.5); with 84 trading days, K <= 40. Adds 0 to N: it is a diagnostic. It must never lower the N used
  in a verdict unless the lead registers that change in advance.
- If a later purchase covers several contracts (for example the 45-root universe at 1-minute bars, already owned),
  clipping becomes usable for a multi-contract passive-order book allocation. That is outside the pilot.

**(7) Compute.** Measured: eigendecomposition of a 538 x 538 correlation matrix 0.025 s, of 2000 x 2000 0.62 s;
covariance of a 1,000,000 x 40 array 0.25 s (part H). Clipping on p = 100 took 1.16 ms per estimate (part C). Laptop
is ample; no cloud needed.

**(8) Evidence.** Laloux et al. (1999) and Plerou et al. (2002; file `plerou_2002_rmt.txt`: [quote removed: 23 words] are
in-sample spectral facts, not trading results. Out-of-sample evidence is about risk, not returns: Bun et al. (2017,
Tables 4 and 5) report that [quote removed: 27 words] on US, Japanese and
European stock panels. Bun et al. list clipping's weakness: "[quote removed: 24 words]",
because of autocorrelation and fat tails. Negative/mixed: Pantaleo et al. (2011; `pantaleo_2011_covariance.txt`):
[quote removed: 25 words] No retail-scale, one-contract or latency-related evidence exists for this
method because it is not a single-instrument method.

---

##### 2. Rotationally invariant estimators, RIE (Bun, Bouchaud and Potters 2017)

**(1) Idea.** Keep the sample eigenvectors (we cannot do better without a prior on directions) and choose new
eigenvalues to minimize the distance to the true matrix. The best such eigenvalues ("oracle") involve the unknown
truth, but in the large-N limit they converge to a formula that uses only the sample eigenvalues. Clipping is a
crude special case; RIE shrinks each eigenvalue by its own amount.

**(2) Equations.** The oracle within the class of estimators that share E's eigenvectors u_i is
xi_i^ora = u_i' C u_i (the true variance along the sample direction). Bun et al. derive (eq. 6.5, the
Ledoit-Péché formula; file `bun_bouchaud_potters_2017_cleaning.txt`):

    xi_hat(lambda) = lambda / | 1 - q + q lambda lim_{eta -> 0+} g_E(lambda - i eta) |^2,
    g_E(z) = (1/N) sum_j 1/(z - lambda_j)

where g_E is the sample Stieltjes transform, i is the imaginary unit, |.| the complex modulus. Quote: [quote removed: 31 words] Practical version: evaluate at finite eta and rescale to preserve the trace. I used eta = N^-1/2, as in
Bun et al.'s own numerical check of g_E (their Figure caption: [quote removed: 18 words] Assumptions: N and T large
with q fixed; returns i.i.d. over time (the same as MP); rotational invariance (no preferred eigenvector basis).
Bun et al. note that for small N the raw formula is biased for small eigenvalues and propose a regularized "hRie"
(their section 8.1); I implemented the plain form only.

**(3) Data.** As in section 1: a cross-section. Not applicable to a single price series.

**(4) Estimates.** A cleaned covariance matrix; it is optimal for the out-of-sample risk of Markowitz portfolios
under the stated assumptions (Bun et al.: "the optimal RIE (6.5) actually minimizes the out-of-sample risk").

**(5) Worked example (measured, part C).** p = 100 assets, n = 200 observations (q = 0.5), population eigenvalues
80 x 1, 15 x 3, 5 x 10 in a random basis, 60 repetitions. Out-of-sample variance of the global minimum-variance
portfolio divided by the oracle variance:

| Estimator | OOS variance / oracle | s.e. | ms per estimate |
|---|---|---|---|
| sample covariance | 1.967 | 0.025 | 0.08 |
| MP clipping | 1.283 | 0.004 | 1.16 |
| Ledoit-Wolf linear (sklearn) | 1.228 | 0.005 | 3.01 |
| RIE, plain eq. 6.5 form | 1.181 | 0.005 | 1.18 |
| Ledoit-Wolf analytical nonlinear | 1.127 | 0.003 | 1.41 |

The sample-covariance figure matches the theory: 1/(1 - q) = 1/(1 - 0.5) = 2.0. RIE and nonlinear shrinkage target the same
oracle: Bun et al. call eq. 6.5 "the final Ledoit-Péché formula", and Ledoit and Wolf (2020) say their oracle
"was first discovered by Ledoit and Péché (2011, Theorem 3)". The gap here comes from how each estimates the
spectral density (my unregularized complex-shift RIE versus their kernel), not from different targets.

**(6) Pilot hypothesis.** None on one contract. Same reporting use as R1 if the lead wants a cleaned
correlation of configurations; RIE adds nothing to N.

**(7) Compute.** O(N^3) for the eigendecomposition plus O(N^2) for the transform; 1.18 ms at N = 100. Laptop.

**(8) Evidence.** Bun et al. (2017, Table 4): the regularized RIE gave the lowest out-of-sample volatility [quote removed: 16 words] That is a risk result
on stock panels with N >= 100, not a return or one-contract result. No negative-result paper was found in this
search budget for RIE specifically; Pantaleo et al. (section 1) is the general caution.

---

##### 3. Ledoit-Wolf linear shrinkage (2004)

**(1) Idea.** Replace the sample covariance S by a weighted average of S and a simple target (a multiple of the
identity). Choose the weight that minimizes expected squared error; it has a closed form, estimated from the data.

**(2) Equations** (Ledoit and Wolf 2004, JMVA; file `ledoit_wolf_2004_jmva.txt`). The norm is the scaled
Frobenius norm ||A||^2 = tr(A A')/p. Define mu = tr(Sigma)/p (average true variance), alpha^2 = ||Sigma - mu I||^2
(how far the truth is from the target), beta^2 = E||S - Sigma||^2 (estimation error of S), delta^2 = E||S - mu I||^2.
Lemma 2.1: alpha^2 + beta^2 = delta^2. Among Sigma* = rho nu I + (1 - rho) S the optimum is nu = mu and

    rho* = beta^2 / delta^2,   Sigma* = (beta^2/delta^2) mu I + (alpha^2/delta^2) S

Derivation (quoted, from the paper's proof): [quote removed: 45 words]" The bona fide estimator replaces the
four scalars by sample versions (Lemmas 3.2 to 3.5, eq. 14):

    m = tr(S)/p,   d^2 = ||S - m I||^2,   b_bar^2 = (1/n^2) sum_k ||x_k x_k' - S||^2,
    b^2 = min(b_bar^2, d^2),   a^2 = d^2 - b^2,   S* = (b^2/d^2) m I + (a^2/d^2) S

where x_k is the k-th (demeaned) observation vector and n the sample size. Assumptions: i.i.d. observations with
finite fourth moments; p and n may both grow. Note b_bar^2 measures how much the individual outer products scatter
around their average: the noisier, the more shrinkage.

**(3) Data.** A cross-section again. On one contract, the natural use is regularizing a feature covariance (for
example the 40 book fields or a 64-feature library) inside a linear model. Ridge regression is the same idea
applied to the regression coefficients; the program already uses ridge.

**(4) Estimates.** A well-conditioned covariance matrix and the shrinkage intensity rho*.

**(5) Worked example (measured, part C).** On p = 100, n = 200 the sklearn estimator chose rho* = 0.287 on the last
repetition and cut the GMV out-of-sample variance from 1.97x to 1.23x the oracle (table in section 2). Hand
illustration of the formula: if b^2 = 0.30 and d^2 = 1.05 (scaled units), then rho* = 0.30/1.05 = 0.286, so
S* = 0.286 m I + 0.714 S.

**(6) Pilot hypothesis.** No standalone hypothesis. If the lead's frozen pipeline fits a linear markout model on
many book features, linear shrinkage of the feature covariance is a pipeline choice to freeze, not a trial.

**(7) Compute.** O(n p^2); 3.01 ms at p = 100, n = 200 (measured). Laptop.

**(8) Evidence.** Ledoit and Wolf (2004, "Honey"; file `ledoit_wolf_2004_honey.txt`): "nobody should be using the
sample covariance matrix for the purpose of portfolio optimization" and [quote removed: 21 words]
These are equity-portfolio results with N in the hundreds. Pantaleo et al. (2011) is the mixed result (long-only,
T > N: no gain in realized risk).

---

##### 4. Ledoit-Wolf nonlinear shrinkage (2017 RFS; analytical version 2020)

**(1) Idea.** Linear shrinkage pulls every eigenvalue toward the grand mean by the same fraction. Nonlinear
shrinkage moves each eigenvalue toward its own neighbours, by an amount read off the density of the other
eigenvalues. It is the RIE of section 2, estimated with a kernel.

**(2) Equations** (Ledoit and Wolf, UZH WP 264, "Analytical nonlinear shrinkage"; file
`ledoit_wolf_analytical_nls.txt`). With c = p/n, f the limiting density of sample eigenvalues and Hf its Hilbert
transform (Hf(x) = (1/pi) p.v. integral f(t)/(t - x) dt), the oracle shrunk eigenvalue is (their eq. 3.6 with
estimates plugged in):

    d_i = lambda_i / ( [pi c lambda_i f(lambda_i)]^2 + [1 - c - pi c lambda_i Hf(lambda_i)]^2 )

Feasible version: estimate f and Hf with an Epanechnikov kernel of bandwidth h_i = lambda_i n^(-1/3) (eq. 4.9: "[quote removed: 19 words]"). The paper's interpretation of eq. 3.5: [quote removed: 34 words] Assumptions: as in section 2, plus
regularity of the limiting spectrum; the p > n case is covered separately in the paper (I implemented p <= n).

**(3) Data.** Cross-section; same remarks as sections 1 to 3.

**(4) Estimates.** A covariance matrix with p free parameters (one per eigenvalue): the "Goldilocks" number in the
RFS paper's title.

**(5) Worked example (measured, part C).** Best of the five in the race: 1.127x the oracle variance, 1.41 ms per
estimate at p = 100 (implementation in `C2_StatsRMT_examples.py`, function `analytic_nls`, written from the
paper's equations 3.6, 4.5 to 4.9).

**(6) Pilot hypothesis.** None on one contract.

**(7) Compute.** O(p^2) after the eigendecomposition; the paper: [quote removed: 18 words] Laptop.

**(8) Evidence.** RFS 2017 (file `ledoit_wolf_2017_goldilocks.txt`): [quote removed: 20 words] These are
portfolio-variance results on stocks, not returns and not single-instrument trading.

**Part I bottom line for this program.** One contract has no cross-section; RMT cleaning does not apply to the
pilot. The only live use is the trial matrix (effective N, section 1 item 6), where the measured design says
counting every configuration is mildly conservative and the MP factor count is badly anti-conservative.

---
#### Part II. James-Stein, empirical Bayes, hierarchical models, model averaging

Common setting for sections 5 to 7. K strategies or configurations; for each an estimate z_i (a Sharpe ratio, a
mean markout, an alpha) with sampling standard error s_i, and an unknown true value mu_i:

    z_i | mu_i ~ N(mu_i, s_i^2),   i = 1..K

The winner's curse: the largest z_i are, on average, too large, because they were selected for being large.
Efron (2011; file `efron_2011_tweedie.txt`): [quote removed: 28 words]

##### 5. James-Stein estimation

**(1) Idea.** With three or more means to estimate at once, the obvious estimate (each z_i on its own) is beaten,
in total squared error, by pulling every z_i toward a common point by a data-chosen fraction. The fraction is large
when the z_i are no more spread out than noise alone would make them, and small when they are much more spread
out.

**(2) Equations.** Equal known variance s^2 (set s = 1 by rescaling). Shrinking toward 0 (Efron 2011, eq. 3.9,
derived from Tweedie's formula under a normal prior mu ~ N(0, A)):

    mu_hat_i = (1 - (K - 2) / sum_j z_j^2) z_i

Derivation summary (Efron 2011, eqs. 3.7 to 3.9, quoted): [quote removed: 54 words] and "The James–Stein rule substitutes the unbiased
estimator (N − 2)/ [sum] zj^2 for 1/V" (sum sign mangled in extraction). So James-Stein is the empirical-Bayes
posterior mean with the prior variance estimated from the data. Shrinking toward the grand mean z_bar instead of
0 costs one more degree of freedom:

    mu_hat_i = z_bar + (1 - B)(z_i - z_bar),   B = min(1, (K - 3) s^2 / sum_j (z_j - z_bar)^2)

(the positive-part, grand-mean version used by Efron and Morris; [unverified] in fetched text: the Efron-Morris
1977 Scientific American file `efron_morris_1977_sciam.pdf` is a scanned image with no text layer, and the James
and Stein 1961 paper was blocked by Project Euclid's bot wall). Assumptions: independent normal z_i, known common
s^2, K >= 3 (K >= 4 for the grand-mean version), squared-error loss summed over all K.

**(3) Data.** One estimate and its standard error per configuration. On one contract: per-configuration mean
markouts or daily P&L Sharpe ratios from the pilot. Four months is enough to compute it; whether it is enough to
learn anything is the worked example's point.

**(4) Estimates.** Shrunk estimates of every configuration's true performance; B is the fraction of the observed
spread that is noise.

**(5) Worked example (measured, part D; arithmetic shown).** Twelve configurations with observed annualized Sharpe
ratios z = (1.9, 1.2, 0.8, 0.5, 0.3, 0.1, -0.2, -0.4, -0.6, -0.9, -1.1, -1.5) (illustrative numbers, not data).
z_bar = 0.0083; sum (z - z_bar)^2 = 10.869. Under i.i.d. normal daily returns the standard error of an annualized
Sharpe ratio from T daily returns is about sqrt(252/T) (the SE of a daily Sharpe is about 1/sqrt(T) when the
Sharpe is small; annualizing multiplies by sqrt(252)).

- T = 84 days (four months): s = sqrt(252/84) = sqrt(3) = 1.732, s^2 = 3. B = 9 x 3 / 10.869 = 2.48, capped at 1.
  Every configuration is shrunk all the way to 0.008: the observed spread is smaller than noise alone would give
  (the expected sum of squares under pure noise is (K - 1) s^2 = 33). The 1.9 "winner" carries no information.
- T = 1000 days: s^2 = 0.252. B = 9 x 0.252 / 10.869 = 0.209. The winner becomes 0.0083 + 0.791 x 1.892 = 1.505.
- For comparison, the DSR benchmark for K = 12 null trials with V = s^2 = 3 (annualized units):
  sqrt(3) x [0.4228 x PhiInv(1 - 1/12) + 0.5772 x PhiInv(1 - 1/(12e))] = 1.732 x [0.4228 x 1.383 + 0.5772 x 1.871]
  = 1.732 x 1.665 = 2.88. With four months of data, the best of twelve null configurations is expected to show an
  annualized Sharpe ratio near 2.9. With T = 1000 the benchmark is 0.84.

**(6) Pilot hypothesis.** James-Stein is the simplest form of the empirical-Bayes candidate in section 6 (E1); it
adds no configurations of its own.

**(7) Compute.** Closed form; microseconds.

**(8) Evidence.** Efron (2011) shows the empirical-Bayes correction working on simulated and genomics data ("the
empirical Bayes bias correction lˆi0 was quite effective in both groups"). In finance, the closest out-of-sample
test is the empirical-Bayes work in section 6. James-Stein's dominance is a theorem about total squared error over
all K; it does not promise that the selected best is estimated well, which is the question the program cares about
(see Andrews, Kitagawa and McCloskey in section 6).

---

##### 6. Empirical-Bayes shrinkage of many strategies' Sharpe ratios, and how it relates to DSR, Holm and FDR

**(1) Idea.** Treat the K true performances mu_i as draws from a common distribution g. Estimate g from all K
estimates at once (that is the "empirical" part), then report each strategy's posterior mean E[mu_i | z_i]. The
posterior is immune to selection: picking the largest posterior mean does not bias it, because the posterior
already accounts for luck. This replaces "select the best, then deflate" (DSR) with "shrink all, then select".

**(2) Equations.**

*Normal prior (Jensen, Kelly and Pedersen 2021; file `jensen_kelly_pedersen_2021_replication.txt`, eqs. 4 to 6).*
With prior alpha ~ N(0, tau^2) and OLS estimate alpha_hat with sampling variance sigma^2/T:

    E(alpha | alpha_hat) = kappa alpha_hat,   kappa = tau^2 / (tau^2 + sigma^2/T) = 1 / (1 + sigma^2/(tau^2 T))
    Var(alpha | alpha_hat) = kappa sigma^2 / T

Quote: [quote removed: 36 words] The empirical-Bayes step
estimates tau^2 from the cross-section, for example by the method of moments:
tau_hat^2 = max(0, sample variance of z - mean of s_i^2).

*General prior: Tweedie's formula (Efron 2011, eqs. 1.4 and 1.5).* For z | mu ~ N(mu, s^2) and any prior g,

    E[mu | z] = z + s^2 l'(z),   l(z) = log f(z),   f(z) = integral phi_s(z - mu) g(mu) dmu

where f is the marginal density of the z's and phi_s the N(0, s^2) density. Quote: [quote removed: 28 words] In practice l is fitted to the histogram of the K estimates
(Efron uses Poisson regression on binned counts). It needs K in the hundreds or more; with K = 12 only the normal
prior is estimable.

*Relation to the program's controls.*
- DSR deflates only the selected strategy, by the expected maximum of N null trials. Empirical Bayes shrinks every
  strategy by an amount learned from the cross-section; if the cross-section looks like pure noise (tau_hat = 0),
  everything is shrunk to the prior mean, which is the Bayesian version of "nothing passed".
- Holm controls the family-wise error rate (any false rejection). Benjamini-Hochberg controls the false discovery
  rate. Efron (2011) relates Tweedie's formula to Benjamini-Hochberg in his section 6 (abstract keyword list:
  "false discovery rates"). Jensen et al.: [quote removed: 35 words]
- Selective inference is the frequentist answer to the same question. Andrews, Kitagawa and McCloskey (file
  `andrews_kitagawa_mccloskey_2018_winners.txt`) give confidence sets valid "conditional on the parameter selected",
  naming "the best-performing investment strategy based on historical data" as a case where "conventional estimates
  are biased and conventional confidence intervals are unreliable".

**(3) Data.** One estimate z_i and standard error s_i per configuration; the more configurations, the better g is
estimated. Correlated estimates (overlapping configurations on the same days) break the independence that the
simple formulas assume; Jensen et al.'s hierarchical model handles correlation explicitly (section 7). One
contract's four months give K configurations with large s_i (worked example in section 5).

**(4) Estimates.** Posterior means and intervals for every configuration; tau^2 (the true dispersion of
performance across configurations); a Bayesian false discovery rate.

**(5) Worked example (measured, part D).** Same twelve Sharpe ratios as section 5.
- T = 84: tau_hat^2 = max(0, 10.869/11 - 3) = max(0, 0.988 - 3) = 0, kappa = 0. All posteriors equal z_bar = 0.008.
- T = 1000: tau_hat^2 = 0.988 - 0.252 = 0.736; kappa = 0.736 / (0.736 + 0.252) = 0.745. The 1.9 winner becomes
  0.0083 + 0.745 x 1.892 = 1.418 (slightly more shrinkage than James-Stein's 1.505 because the moment estimator uses
  K - 1 rather than K - 3).

**(6) Pilot hypothesis (candidate E1).**
- Name: "[quote removed: 18 words]" The configurations would be the grid the lead defines (for example order side x time-of-day bucket x
  queue position at entry).
- Statistic: (a) tau_hat^2 with a parametric-bootstrap p-value against tau^2 = 0 (is there any real dispersion in
  configuration quality?); (b) for the configuration with the highest posterior mean, the posterior probability
  that its net markout is above zero; (c) a calibration check on held-out months, in the style of Chen and Dim
  (2025): the out-of-sample mean of the top configuration lies within 2 standard errors of its EB prediction.
- Sample: per-configuration standard error s = sd/sqrt(fills). With a 60-s markout sd of 1.5 ticks (an assumption,
  not a measurement) and 500 fills per configuration, s = 0.067 tick; detecting tau = 0.1 tick of true dispersion
  needs s comparable to tau or smaller, so several hundred fills per configuration. Part H of the script: detecting
  a 0.1-tick mean at 80% power needs 1,766 fills for one test, 3,092 under a Bonferroni split over K = 12, 3,842
  over K = 50.
- Trial count: the K configurations count into N whether or not shrinkage is used (V43: every configuration
  counted). EB is a selection and reporting rule; it must be declared with the grid. The lead decides whether a
  DSR gate still applies on top (my reading: keep both; they answer different questions).

**(7) Compute.** Normal-prior EB is closed form. Tweedie with a spline or Poisson fit: milliseconds for K in the
thousands. Chen and Dim ran 136,000 strategies; that is still a laptop-sized job.

**(8) Evidence (all cross-sectional equities; none at retail order-book scale).**
- Chen and Zimmermann (file `chen_zimmermann_pubbias_eb.txt`): [quote removed: 40 words] This is for published
  predictors with t-statistics well above 2, the opposite of a pilot with four months of data.
- Chen and Dim (file `chen_dim_high_throughput.txt`): EB-selected top 1% of 136,000 data-mined strategies "earns
  out-of-sample returns of 5.7% per year over the 1983-2020 sample". The negative part: "[quote removed: 17 words]" A text search (grep -a) of the full
  text for "cost" finds no transaction-cost adjustment (only accounting variable names and one reference title), so these are gross
  long-short portfolio returns. They also report: "Multiple testing methods popular in finance fail to identify
  most out-of-sample performers."
- Jensen, Kelly and Pedersen: factors "work out-of-sample in a new large data set covering 93 countries".
- Chen (2024, file `chen_tstat_hurdles.txt`): raised t-hurdles are weakly identified from published data, whereas
  [quote removed: 18 words]
- Harvey and Liu (2015, file `harvey_liu_2015_backtesting.txt`), the frequentist haircut the program's t > 3.0 rule
  comes from: [quote removed: 22 words]

---

##### 7. Hierarchical (multilevel) models for many configurations

**(1) Idea.** Configurations come in families: the same rule with different parameters, the same signal on
different sessions. A hierarchical model shrinks each configuration toward its family mean, and each family mean
toward an overall prior. A family where most members do badly drags down its one lucky member.

**(2) Equations.** Two levels, normal throughout:

    z_ij | mu_ij ~ N(mu_ij, s^2)          configuration j in family i
    mu_ij | theta_i ~ N(theta_i, tau_w^2)  within-family dispersion
    theta_i ~ N(0, tau_b^2)                between-family dispersion, prior mean 0

Posterior means (known variances): theta_i shrinks the family average z_i. toward 0 with
kappa_b = tau_b^2 / (tau_b^2 + s^2/J) (J members per family), and each mu_ij shrinks toward the posterior family
mean with kappa_w = tau_w^2 / (tau_w^2 + s^2). (This is the conditional-on-variances version; full Bayes puts
priors on tau_w and tau_b and integrates them out by MCMC.) Jensen et al. (Proposition 4) give the multi-level
posterior with correlated factors and clusters; quote on the mechanism: [quote removed: 55 words] Assumptions: exchangeability within each
family (no configuration known in advance to be better), normal errors, independence or a modelled correlation.

**(3) Data.** As section 6, plus a family label for every configuration, fixed before data.

**(4) Estimates.** Posterior configuration and family means; the share of variance between versus within families.

**(5) Worked example (measured, part D two-level; method of moments).** Three families of four markout means
(ticks): A = (0.30, 0.22, 0.18, 0.10), B = (0.05, 0.02, -0.04, -0.08), C = (-0.10, -0.12, -0.20, -0.25), common
s = 0.08. Within-family sum of squares = 0.0458 over 9 degrees of freedom = 0.0051 < s^2 = 0.0064, so
tau_w^2 = 0 and kappa_w = 0: within a family the differences are noise, and every member gets the family mean.
Family means 0.200, -0.013, -0.168 with standard error s/2 = 0.04; the mean of their squares (0.0227, prior mean 0) minus 0.0016 gives
tau_b^2 = 0.0211, kappa_b = 0.0211/(0.0211 + 0.0016) = 0.930. Posteriors: 0.186 for all of A, -0.012 for B, -0.156
for C. The "best" configuration (0.30) is reported as 0.19, and the choice among A's four members is declared
uninformative.

**(6) Pilot hypothesis (candidate E2).** "[quote removed: 18 words]" Statistic: posterior probability P(theta_i > 0 | data) for each
family, with the family structure and priors frozen in advance; out-of-sample check as in E1. Sample: as E1, and
at least 3 families for tau_b to be estimable. Trial count: every configuration in every family counts into N.
The lead decides whether family-level selection reduces the count used in a DSR gate (it should not, under the
current rule).

**(7) Compute.** Closed form for the normal model; MCMC (PyMC or Stan) for full Bayes with unknown variances and
fat-tailed errors: seconds to minutes for K in the hundreds on the laptop CPU. No GPU needed.

**(8) Evidence.** Jensen et al. is the main finance test (cross-sectional factors, 93 countries, out-of-sample).
Their result runs against a "replication crisis" reading, and their hierarchical shrinkage produces more
discoveries, not fewer: [quote removed: 18 words] That cuts both ways for this program: a hierarchical model is
less conservative than Holm when families are strong, so it must be frozen before data.

---

##### 8. Bayesian model averaging (BMA)

**(1) Idea.** Instead of choosing one model (one feature set, one specification), weight every candidate model by
its posterior probability and average their predictions. The uncertainty about which model is right then shows up
in the forecast's spread instead of being thrown away at the selection step.

**(2) Equations** (Hoeting, Madigan, Raftery and Volinsky 1999; file `hoeting_1999_bma.txt`, eqs. 1 to 3 and 13;
the equation glyphs are partly lost in extraction and restated here). For a quantity of interest Delta, data D and
models M_1..M_K:

    pr(Delta | D) = sum_k pr(Delta | M_k, D) pr(M_k | D)
    pr(M_k | D) = pr(D | M_k) pr(M_k) / sum_l pr(D | M_l) pr(M_l),   pr(D | M_k) = integral pr(D | theta_k, M_k) pr(theta_k | M_k) dtheta_k
    E[Delta | D] = sum_k Delta_hat_k pr(M_k | D)
    Var[Delta | D] = sum_k (Var[Delta | D, M_k] + Delta_hat_k^2) pr(M_k | D) - E[Delta | D]^2

where pr(D | M_k) is the integrated (marginal) likelihood, theta_k model k's parameters. BIC approximation (their
eq. 13: "log prD  Mk  ≈ log prD  β̂k  Mk  − dk log n", the factor 1/2 lost in extraction): log pr(D | M_k) is
about log-likelihood minus (d_k/2) log n, so with equal model priors w_k is proportional to exp(-BIC_k/2), with
BIC_k = n log(RSS_k/n) + d_k log n for Gaussian regression. The variance formula is the law of total variance: the
second term adds between-model disagreement. Assumptions: the true model is in the set ("All probabilities are
implicitly conditional on [the set of models]"), sensible priors, and for BIC large n.

**(3) Data.** Whatever the candidate models need. On one contract: for example K regressions of the 10-s or 60-s
markout of filled passive orders on different subsets of book features at entry.

**(4) Estimates.** Model-averaged predictions and coefficients, posterior model probabilities, posterior inclusion
probability of each feature.

**(5) Worked example (measured, part E).** n = 2000 synthetic fills; 60-s markout y = -0.15 x imbalance + noise
(sd 1.5 ticks). Models: M0 constant, M1 constant + imbalance, M2 constant + imbalance + spread. BIC = 1667.64,
1664.57, 1672.17. Differences from the best: 3.07 and 7.60; exp(-3.07/2) = 0.2155, exp(-7.60/2) = 0.0224; weights
= 1, 0.2155, 0.0224 divided by 1.2379 = 0.808 (M1), 0.174 (M0), 0.018 (M2). The averaged imbalance coefficient is
0.808 x (-0.1945) + 0.018 x (-0.1945) + 0.174 x 0 = -0.161, closer to the true -0.15 than M1 alone (-0.194),
because it keeps 17% weight on "no effect". One draw; not a general result.

**(6) Pilot hypothesis (candidate E3).** "[quote removed: 20 words]" Statistic: Spearman correlation on held-out days,
day-block bootstrap p-value. Sample: thousands of fills (as E1); the out-of-sample segment must be one test on
data that never selected anything (V43). Trial count: the whole model space is one frozen pipeline; whether it
counts as 1 or as K configurations is the lead's call. A conservative reading counts every model in the space.

**(7) Compute.** Enumerating 2^p subsets is feasible to p of about 20 (one million least-squares fits: minutes on
the laptop); beyond that, MCMC model composition or Occam's window (Hoeting et al. section 3). CPU only.

**(8) Evidence.** Hoeting et al.: "In these examples, BMA provides improved out-ofsample predictive performance."
(non-finance examples). Avramov (2002 JFE; file `avramov_2002_bma_draft.txt`, a 2001 draft hosted on a forum site,
so the wording may differ from the published version): "the out-of-sample performance of the Bayesian approach is
superior to that of model selection criteria" for monthly stock-return predictability. These are monthly
macro-predictor results, not order-book, not cost-inclusive. No order-book BMA study was found in this search
budget.

---
#### Part III. Information theory: entropy, Lempel-Ziv, approximate entropy, mutual information, transfer entropy

Common setting for sections 9 to 13. Discretize the price path of one contract into symbols. The natural choice for
MES at a fixed clock (say 1 s) is the sign of the mid-price change: s_t in {down, flat, up} = {0, 1, 2}. Most
seconds are flat. Other choices: tick-time symbols (each mid change, up or down only), quantile bins of returns
(Fiedor 2014 uses quartiles, so the maximum entropy is log2 4 = 2 bits), trade-sign sequences (buyer- or
seller-initiated, from tbbo or mbo), or the sign of top-of-book imbalance. Every discretization choice is a
configuration if it is tried against the data.

##### 9. Shannon entropy of discretized price changes (and the entropy rate)

**(1) Idea.** Entropy measures how unpredictable the next symbol is. If price changes were a fair coin, nothing
about the past would help; low entropy means the symbols are concentrated (mostly flat) or patterned. The quantity
that matters for prediction is the entropy rate: the uncertainty of the next symbol given the whole past. The gap
between the marginal entropy and the entropy rate is the information the past carries about the next step.

**(2) Equations.** Shannon (1948; file `shannon_1948.txt`, Theorem 2): "[quote removed: 19 words]" (the minus sign extracts as a comma). With K = 1 and log base 2 the
unit is bits. For a stationary process define block entropies over words of length k,

    H_k = - sum_{w in A^k} p(w) log2 p(w),   h = lim_{k -> inf} (H_{k+1} - H_k) = lim H_k / k

where A is the alphabet (size m) and p(w) the probability of word w. Schreiber (2000, eq. 3) writes the order-k
conditional form, [quote removed: 36 words]" (indices mangled in
extraction). For a first-order Markov chain with transition matrix P and stationary distribution pi,
h = - sum_i pi_i sum_j P_ij log2 P_ij exactly. Estimation: plug-in frequencies. The plug-in estimator is biased low;
the standard first-order (Miller-Madow) correction adds (number of occupied cells - 1)/(2n) nats ([unverified]:
Miller 1955 not fetched; the formula is in the script for orientation only). The bias explodes when m^(k+1) is not
small compared with n.

**(3) Data.** One symbol sequence. One contract's mbp-10, mbo or tbbo data for 4 months is plenty for small k: about
84 days x 23,400 regular-hours seconds = 1.97 million one-second symbols, or several million tick-time events.
Trailing-window features (entropy over the last 5 minutes = 300 one-second symbols) are a different matter: k must
be 1 or 2 there.

**(4) Estimates.** Marginal entropy, entropy rate, and their gap (the predictable part, in bits per step).

**(5) Worked examples (measured, part F).**
- i.i.d. symbols with p = (0.1, 0.8, 0.1): H = -(2 x 0.1 x log2 0.1 + 0.8 x log2 0.8) = 2 x 0.1 x 3.3219 + 0.8 x
  0.3219 = 0.6644 + 0.2575 = 0.922 bits (maximum for three symbols: log2 3 = 1.585).
- A "bid-ask bounce" Markov chain: after a down move, P(up) = 0.20, P(down) = 0.05; after an up move the mirror;
  after flat (0.1, 0.8, 0.1). Stationary distribution (0.105, 0.789, 0.105). Marginal entropy 0.953 bits; true
  entropy rate 0.937 bits. The past is worth 0.016 bits per second: real but tiny.
- Estimates of that 0.937 by sample size n: block rate with k = 4: 0.917 (n = 2,000), 0.932 (20,000), 0.937
  (200,000). With k = 8 the plug-in collapses: 0.683 (2,000), 0.841 (20,000), 0.917 (200,000), because 3^9 = 19,683
  cells cannot be filled. The plug-in rate at k = 4 is biased low by 0.020 bits at n = 2,000 in this run (0.005 at
  20,000), the same size as the 0.016-bit effect; the first-order bias scale for the rate is
  (3^5 - 3^4)/(2n ln 2) = 0.058 bits at n = 2,000.

**(6) Pilot hypothesis (candidate I1).**
- Name: "Fills during low-entropy (patterned) seconds are more toxic." The 60-s markout of filled 1-lot passive
  orders is more adverse when the trailing 5-minute entropy rate (k = 1) of 1-s mid-change signs, measured at the
  fill time, is in its bottom tercile than when it is in its top tercile.
- Statistic: difference of mean 60-s markouts (ticks) between the two terciles, with a day-clustered (or day-block
  bootstrap) standard error. Terciles defined on a training month, applied unchanged to the rest.
- Sample: two-sample comparison of 0.1 tick with markout sd 1.5 ticks (assumed) at 80% power and 5% two-sided
  needs 2 x (2.80 x 1.5/0.1)^2 = about 3,530 fills per tercile, so about 10,600 fills in all. Whether a 1-lot
  passive order on one contract gets that many fills in four months is exactly what the pilot measures.
- Trial count: 1 if one window, one discretization and one horizon are fixed in advance; 3 if all three markout
  horizons are tested; multiply by every window length or symbol scheme tried.

**(7) Compute.** Counting words is O(n). Measured: block entropies on 200,000 symbols in well under a second; the
whole part F (dominated by the Lempel-Ziv runs) took 164 s. Two million symbols: seconds. Laptop.

**(8) Evidence.** Fiedor (2014; file `fiedor_2014_frequency_predictability.txt`), NYSE 100 stocks, quartile
symbols: [quote removed: 56 words] The measured gaps are 0 to 0.10 bits out of 2, and one estimate exceeds the maximum (2.04 against 2), which shows the size of estimation error at that scale. Fiedor is explicit that predictability is not
profitability: "We propose that predictability is a prerequisite for profitability" and [quote removed: 19 words] No cost-inclusive trading
result built on entropy features was found in this search budget.

---

##### 10. Lempel-Ziv complexity and entropy-rate estimation

**(1) Idea.** Read the sequence left to right and count how often you meet a pattern you have not seen before. A
random sequence keeps producing new patterns; a regular one keeps repeating old ones. Turned into a rate, this gives
an entropy-rate estimate that adapts to any memory length without choosing k.

**(2) Equations.** Fiedor (2014, eq. 5), following Kontoyiannis (1998):

    H_lz = n log2 n / sum_{i=1}^{n} Lambda_i

where n is the sequence length and, quoting, [quote removed: 51 words]". Intuition: if the
process has entropy rate h, the longest match back into a past of length i grows like log2(i)/h, so the average
Lambda is about log2(n)/h and the ratio recovers h. Fiedor's example of the parsing: [quote removed: 26 words]". The Lempel-Ziv 1976/1977 originals were not fetched ([unverified] beyond
Fiedor's description). Assumptions: stationarity and ergodicity; convergence is slow (logarithmic).

**(3) Data.** As section 9. Needs long sequences: the estimator's bias decays slowly in n.

**(4) Estimates.** The entropy rate, with no block length to choose.

**(5) Worked example (measured, part F).** Bounce chain, true rate 0.937 bits: H_lz = 0.929 (n = 2,000), 0.893
(20,000), 0.906 (200,000). i.i.d. check, true 0.922: H_lz = 0.890 (n = 200,000) against block k = 4 at 0.921. So
on these processes Lempel-Ziv is 3% low at n = 200,000, larger than the 0.016-bit effect it would be asked to
detect, and the block estimator with short k is more accurate when the memory really is short.

**(6) Pilot hypothesis.** Same as I1 with a different estimator. Using both estimators is 2 configurations. My
reading: for windows of a few hundred symbols, Lempel-Ziv is too biased to be useful; for whole-day entropy rates
(a daily regime variable) it is usable.

**(7) Compute.** My implementation (Python with `bytes.find`, O(n^2) worst case) took 0.02 s at 2,000, 1.37 s at
20,000 and 81 s at 200,000 symbols (measured). Two million symbols would take hours this way; a suffix-tree or
suffix-array implementation is O(n) or O(n log n) and would take seconds. Laptop either way, after a rewrite.

**(8) Evidence.** Fiedor (2014), above: Lempel-Ziv and CTW agree ("both used algorithms are indeed highly
correlated"), and both say stock price changes are close to maximal entropy. No profitability evidence.

---

##### 11. Approximate entropy (ApEn) and sample entropy (SampEn)

**(1) Idea.** For real-valued series: take every run of m consecutive values, count how many other runs are within
a tolerance r of it, then see how many of those matches still match when extended to m + 1 values. If close
patterns stay close, the series is regular (low ApEn); if they diverge, it is irregular (high ApEn).

**(2) Equations** (Delgado-Bonal and Marshak 2019 tutorial, file `delgado_bonal_2019_apen_sampen.txt`, eqs. 25 to
29; spaces inside symbols are from the XML extraction). With template vectors x_m(i) = (x_i, ..., x_{i+m-1}),
distance d = max absolute difference, and C_i^m(r) the fraction of templates within r of x_m(i) (self-match
included):

    Phi^m(r) = (1/(N - m + 1)) sum_i log C_i^m(r),   ApEn(m, r, N) = Phi^m(r) - Phi^{m+1}(r)
    SampEn(m, r, N) = - log [ (number of pairs i != j matching for m + 1 points) / (number of pairs matching for m points) ]

Quote of eq. 27's structure: [quote removed: 88 words]". The differences: "SampEn does not allow self-counting while ApEn does". Parameters: m = 2 and
r = 0.2 standard deviations are the usual defaults; the tutorial warns the ranking of series can flip with r
[quote removed: 32 words] Pincus (1991, abstract only, file `pincus_1991_apen_pmc.html.txt`): ApEn "can
classify complex systems, given at least 1000 data values". Assumptions: stationarity within the window; r
relative to the window's own standard deviation.

**(3) Data.** A real-valued series, for example 1-s returns or order-flow imbalance. Windows need about 1,000 points
or more, so a trailing ApEn of 1-s data covers at least 17 minutes.

**(4) Estimates.** A regularity index; it is not a calibrated entropy rate in bits.

**(5) Worked example (measured, part F, m = 2, r = 0.2 sd).** i.i.d. normal: ApEn 1.897 (n = 2,000) but 2.256
(n = 20,000); SampEn 2.171 and 2.189. AR(1) with coefficient 0.5: ApEn 1.862 and 2.132; SampEn 2.087 and 2.053.
ApEn moved by 0.36 with sample size alone, ten times the iid-versus-AR(1) difference at n = 2,000 (0.035). SampEn
is stable in n and separates the two processes by 0.08 to 0.14. The tutorial's "Due to its theoretical definition,
ApEn is a biased statistic" is visible here.

**(6) Pilot hypothesis.** A variant of I1 with SampEn of 1-s returns over a trailing 20-minute window. It adds one
configuration per (m, r, window) tried. Prefer SampEn to ApEn.

**(7) Compute.** O(n^2) naive, O(n log n) with a k-d tree; measured 1.2 to 1.3 s per window of 20,000 points with
scipy's cKDTree. A rolling window recomputed every second over four months is millions of windows; recompute every
minute instead (about 33,000 windows of 1,200 points, minutes of CPU). Laptop.

**(8) Evidence.** The tutorial is methodological (physiology and climate examples). No finance out-of-sample or
cost-inclusive result was found in this search budget.

---

##### 12. Mutual information (MI)

**(1) Idea.** MI measures how much knowing X reduces uncertainty about Y, in any form, linear or not. It is zero
exactly when X and Y are independent. As a feature screen it asks: does this book variable at order entry carry any
information about the later markout?

**(2) Equations.** Schreiber (2000): [quote removed: 29 words] For continuous variables the Kraskov, Stögbauer and
Grassberger (2004; file `kraskov_2004_mi.txt`) estimator 1 is (their eq. 8):

    I(X, Y) = psi(k) - < psi(n_x + 1) + psi(n_y + 1) > + psi(N)

where psi is the digamma function, N the sample size, eps_i the max-norm distance from point i to its k-th nearest
neighbour in the joint (x, y) space, n_x(i) and n_y(i) the numbers of points strictly within eps_i of point i in the
x and y marginals, and <.> the average over i. Quote: "[quote removed: 19 words]". For jointly Gaussian X, Y with correlation rho,
I = -(1/2) ln(1 - rho^2) nats.

**(3) Data.** Pairs (feature at entry, outcome) for every fill or every second. One contract, four months: enough
for single features; MI between high-dimensional feature sets needs far more.

**(4) Estimates.** Dependence strength in nats or bits, including nonlinear dependence that a correlation misses.

**(5) Worked example (measured, part G).** Gaussian rho = 0.3: true MI = -0.5 ln(1 - 0.09) = 0.0472 nats. KSG
(k = 3): 0.076 (n = 2,000), 0.0472 (20,000), 0.0500 (100,000). One draw each; the n = 2,000 value shows how noisy a
small sample is.

**(6) Pilot hypothesis.** MI is a screening tool, not a hypothesis. If the frozen pipeline uses an MI screen to pick
features, every feature screened is a configuration that selection touched, and counts into N. A cleaner design:
fix the features in advance and use MI only as a reported diagnostic.

**(7) Compute.** k-d tree, roughly O(N log N): measured 1.1 s at 20,000 and 12.3 s at 100,000 (single thread). Two
million points per feature: minutes. Laptop.

**(8) Evidence.** Kraskov et al. test on synthetic data and ICA. No finance trading result with MI features was
found in this search budget.

---

##### 13. Transfer entropy (Schreiber 2000) and lead-lag tests

**(1) Idea.** Transfer entropy from J to I asks: once I know I's own past, does J's past still help predict I's next
step? It is a directional, nonlinear version of Granger causality. For lead-lag (does ES lead MES; does order flow
lead price), it measures the information that flows from the leader to the follower.

**(2) Equations.** Schreiber (2000; file `schreiber_2000_transfer_entropy.txt`, eq. 4):

    T_{J->I} = sum p(i_{n+1}, i_n^(k), j_n^(l)) log [ p(i_{n+1} | i_n^(k), j_n^(l)) / p(i_{n+1} | i_n^(k)) ]

where i_n^(k) = (i_n, ..., i_{n-k+1}) is I's last k states and j_n^(l) J's last l states. Quote: [quote removed: 45 words] and [quote removed: 20 words] Equivalently T = H(I_{n+1} | I past) - H(I_{n+1} | I past, J past) (Bongiorno and Challet 2022, eq. 1;
file `te_leadlag_pvalues_2022.txt`).

Inference, three routes:
- *Asymptotic chi-square* (Bongiorno and Challet 2022, eq. 6): 2 T TE -> chi^2(nu) under the null (T here is the
  sample length and TE in nats), with nu = (n_A - 1) n_A (n_B - 1) for k = l = 1 and alphabet sizes n_A, n_B
  (the extracted line reads "ν = nA nA − 1 nB − 1"; I read it as (n_A - 1) n_A^k (n_B^l - 1), which reduces to the
  same at k = l = 1). Quote: [quote removed: 26 words]
- *Gaussian case*: Barnett, Barrett and Seth (2009; file `barnett_2009_granger_te.txt`, eq. 13): [quote removed: 32 words]" So a linear Granger test is TE's baseline; TE adds only nonlinearity.
- *Bootstrap*: Dimpfl and Peter (2012 working paper of their 2013 SNDE article; file `dimpfl_peter_2012_te.txt`)
  criticize shuffling ("shuffling the data destroys the dependencies within the univariate time series as well")
  and "[quote removed: 24 words]

Assumptions: stationarity, a finite Markov order, and for chi-square a large sample relative to the number of
cells.

**(3) Data.** Two aligned symbol sequences. On one contract: trade-sign sequence (tbbo or mbo) or top-of-book
imbalance sign as J, mid-change sign as I. Lead-lag across instruments (ES to MES, or MES to MNQ) needs a second
contract in the same schema and time window: Part B buys one, so that test needs a later purchase. Asynchronous
event times need care (Bongiorno and Challet section on asynchronous series; Huth and Abergel use Hayashi-Yoshida
style cross-correlations).

**(4) Estimates.** Directional information flow in bits or nats per step; the lag at which it peaks (Bongiorno and
Challet's time-shifted TE "allows to measure the timescale at which information transfer is maximal and vanishes").

**(5) Worked example (measured, part G).** Three-symbol leader with p = (0.1, 0.8, 0.1); the follower copies the
leader's previous symbol with probability c, else draws fresh noise.
- n = 20,000, c = 0.05: TE(leader -> follower) = 0.00259 nats; 2(n - 1) TE = 103.7 against chi^2(12), p < 1e-15.
  Reverse direction: 0.00047 nats, p = 0.09. Shuffle null mean 0.00030 = nu/(2n) = 12/40,000, as the chi-square
  theory predicts for the plug-in bias.
- n = 200,000, c = 0.02: TE = 0.00044 nats, statistic 176, p < 1e-15; reverse p = 0.15.
- Sample size for 80% power at 5% (noncentral chi-square, noncentrality 2 n TE): binary symbols (nu = 2) need 4,818
  steps for TE = 0.001 nats and 48,174 for 0.0001; three symbols (nu = 12) need 8,668 and 86,680. One regular
  trading session has 23,400 one-second steps: statistical detection of a weak lead is cheap. Economic value is the
  binding constraint.

**(6) Pilot hypothesis (candidate I2).**
- Name: "Order flow leads the mid beyond our latency." TE from the 1-s sign of top-of-book imbalance (or net
  aggressor volume) over [t - 1 s, t) to the sign of the mid change over [t + 0.1 s, t + 1.1 s), the 0.1 s gap
  covering the tens of milliseconds of order latency from the operator's location to Aurora with margin, is above a
  Markov-bootstrap null; and conditioning the passive order's placement on that sign improves the 10-s markout.
- Statistic: TE with the Dimpfl-Peter Markov bootstrap p-value, then the difference in mean 10-s markout of fills
  when the signal agrees versus disagrees with the order's side (day-clustered t).
- Sample: detection needs thousands of seconds (above); the markout comparison needs the fill counts of I1.
- Trial count: each (source variable, k, l, lag gap, symbol scheme) combination tried is a configuration. A single
  pre-declared combination adds 1; a lag scan over 5 gaps adds 5.
- With a later two-contract purchase: TE from ES to MES mid changes at gaps beyond latency, same statistic.

**(7) Compute.** Plug-in TE is counting: measured 15 s for part G including 200 shuffle surrogates of 20,000 and
200,000 steps. A Markov bootstrap with 1,000 replicates on 2 million steps: minutes. Laptop.

**(8) Evidence.**
- Huth and Abergel (2014; file `huth_abergel_2014_leadlag.txt`), equities and equity index futures, tick data:
  [quote removed: 43 words] Their conclusion keeps a door open that matters for a passive program:
  [quote removed: 26 words] They also find [quote removed: 21 words] which is above this program's latency but not by much.
- Bongiorno and Challet (2022): statistically validated lead-lag networks on "tick-by-tick price changes of several
  hundreds of stocks"; no trading results.
- Dimpfl and Peter: CDS versus bond markets and VIX versus iTraxx, a price-discovery study; no trading results.
- No cost-inclusive, out-of-sample trading result using TE was found in this search budget.

---

##### 14. Compute and price summary

Every method in this brief runs on the ThinkPad (20 logical CPUs, 14 GB RAM, RTX 3050 4 GB). None needs a GPU.
Measured costs come from `C2_StatsRMT_examples.json`. The rest are order-of-magnitude estimates.

| Method | Pilot-scale job | Measured or estimated cost | Machine |
|---|---|---|---|
| MP clipping, effective N | 538 x 1,250 trial matrix; 40-field book covariance | 0.025 s eigendecomposition (538); 0.25 s covariance of 1,000,000 x 40 (measured) | laptop |
| RIE, LW linear, LW nonlinear | p = 100 race | 1.16 to 3.01 ms per estimate (measured) | laptop |
| James-Stein, normal EB | K up to thousands | closed form, microseconds to milliseconds | laptop |
| Tweedie EB (Efron) | K in the thousands | milliseconds | laptop |
| Hierarchical model, MCMC | K in the hundreds | seconds to minutes (estimate) | laptop CPU |
| BMA, full enumeration | p up to about 20 | minutes (estimate) | laptop CPU |
| Block entropy, entropy rate | 2 million 1-s symbols | seconds (measured scale: under 1 s at 200,000) | laptop |
| Lempel-Ziv (my Python) | 200,000 symbols | 81 s (measured); hours at 2 million unless rewritten with a suffix array | laptop after rewrite |
| ApEn/SampEn | 33,000 windows of 1,200 points | 1.2 to 1.3 s per 20,000-point window (measured); minutes in all | laptop |
| MI (KSG) | 2 million points per feature | 12.3 s at 100,000 (measured); minutes | laptop |
| TE plus Markov bootstrap | 2 million steps, 1,000 replicates | 15 s for part G (measured); minutes | laptop |

**Cloud price check (pages fetched 2026-10-21 02:50 PDT; files `runpod_pricing.html`, `lambda_pricing.html`).**
RunPod on-demand: "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr", "A100 PCIe 80 GB VRAM 117 GB RAM 8 vCPUs $ 1.79
/hr", "H100 PCIe 80 GB VRAM 188 GB RAM 16 vCPUs $ 2.89 /hr". Lambda (table headed "PRICE/GPU/HR*", with "* plus
applicable sales tax/VAT/GST"): "NVIDIA A100 PCIe 40 GB 120 900 GiB 1 TiB SSD $1.99" per GPU-hour.

What it would cost if the lead moved any of this off the laptop anyway. The largest job above is a hierarchical
MCMC fit or a TE bootstrap sweep, under an hour of CPU. A 4-hour RunPod RTX 4090 session is 4 x 0.89 = $3.56; a
4-hour A100 PCIe 80 GB session is 4 x 1.79 = $7.16; on Lambda, 4 x 1.99 = $7.96 per A100 40 GB GPU before tax.
None of these methods uses a GPU, so the real speed-up from a cloud box would come from more CPU cores, not from the
card. The cheaper fix in every case is better code on the laptop (a suffix-array Lempel-Ziv; vectorized counting
for TE). My recommendation: no cloud spend for anything in this brief.

---

##### 15. Candidate hypotheses for the lead (inputs, not declarations)

All markout figures are in ticks, net of fees, for a 1-lot passive order on one contract. The sample sizes assume
a 60-s markout standard deviation of 1.5 ticks. That is an assumption, not a measurement; the pilot measures it.
The "Adds to N" column gives what each would add to the trial count if registered as written. Where a range is
given, the lead picks the grid.

| ID | Hypothesis | Test statistic | Sample needed | Adds to N |
|---|---|---|---|---|
| R1 | Effective number of independent configurations in the pilot grid is below the raw count (Bailey-López de Prado N_hat, MP count, entropy rank) | the three estimates from the daily markout-P&L matrix | T well above K (q < 0.5): K <= 40 with 84 days | 0 (diagnostic; never lowers the N used in a verdict unless pre-registered) |
| E1 | Empirical-Bayes posterior of the 60-s net markout across the K grid configurations; the top configuration's posterior P(theta > 0) | tau_hat^2 with parametric-bootstrap p; posterior P(theta_top > 0); held-out calibration within 2 SE | several hundred fills per configuration; 1,766 fills for one 0.1-tick test at 80% power, 3,092 at K = 12 (Bonferroni), 3,842 at K = 50 (measured) | K (every configuration counts) |
| E2 | Partial pooling across families gives a positive posterior net markout for at least one family | posterior P(theta_family > 0), out-of-sample check as E1 | as E1, and >= 3 families | every configuration in every family |
| E3 | BMA forecast of the 60-s markout from entry features ranks realized markouts out of sample | Spearman correlation on held-out days, day-block bootstrap p | thousands of fills | 1 (frozen pipeline) to every model in the space (conservative); lead's call |
| I1 | Fills in low-entropy (bottom tercile, 5-min entropy rate of 1-s mid-change signs) seconds have worse 60-s markouts than top-tercile fills | difference in mean markouts, day-clustered SE; terciles fixed on a training month | about 3,530 fills per tercile, about 10,600 in all, for a 0.1-tick gap | 1 (one window, one horizon); 3 for three horizons; times each window or symbol scheme |
| I1-LZ | As I1 with the Lempel-Ziv entropy estimator | as I1 | as I1 | +1 per estimator |
| I1-SE | As I1 with SampEn of 1-s returns over a 20-min window | as I1 | as I1 | +1 per (m, r, window) |
| I2 | Order-flow sign leads the mid beyond latency (gap 0.1 s); conditioning placement on it improves the 10-s markout | TE with Dimpfl-Peter Markov-bootstrap p; then the 10-s markout difference agree versus disagree, day-clustered t | thousands of seconds for TE detection; fill counts as I1 for the markout step | 1 if one (source, k, l, gap, symbols) is fixed; 5 for a five-gap scan |
| (MI) | No hypothesis: MI only as a reported diagnostic on pre-fixed features | - | - | 0 if diagnostic; every screened feature if MI selects features |

The two that most directly use the pilot's own outputs are E1 (a selection rule for the pilot grid) and I2 (a
placement signal tied to latency). I1 is cheap but the published effect sizes for entropy are tiny (section 9).

---

##### 16. Verdicts per method (for this program)

| Method | Verdict | Reason |
|---|---|---|
| Marchenko-Pastur law, eigenvalue clipping | skip for the pilot; maybe as a diagnostic on the trial matrix | One contract has no cross-section: with 40 book fields and about 2 million 1-s snapshots the noise band is 1 +- 0.009 (section 1). On the trial matrix it gives an effective-N diagnostic (R1), but the MP factor count is badly anti-conservative as N (5 against a Monte Carlo-matched 112 in the measured design) and must never stand in for N. |
| Rotationally invariant estimator (Bun, Bouchaud and Potters 2017) | skip | Same reason: needs many assets. Evidence is out-of-sample portfolio risk on stock panels with N >= 100, not returns. Revisit only if a multi-contract passive-order allocation is ever built. |
| Ledoit-Wolf linear shrinkage | maybe (as a default regularizer, not a hypothesis) | Useful only if the frozen pipeline fits a linear markout model on many features with a few thousand fills; there q = p/n is small (for example 64/5,000 = 0.013) and the gain is modest. Cheap and standard. Adds no hypothesis and no trials if fixed in advance. |
| Ledoit-Wolf nonlinear shrinkage | skip | Built for large p/n; no cross-section here. Evidence is stock-portfolio variance. |
| James-Stein | use (as the simplest form of E1) | Closed form; directly shrinks the grid's per-configuration markouts toward the grand mean. It is a theorem about total squared error, not about the selected best (Andrews et al.), so it complements the DSR rather than replacing it. |
| Empirical-Bayes shrinkage of many strategies' Sharpe ratios or markouts | use | The Bayesian answer to the winner's curse that the DSR answers by deflation. The finance evidence is cross-sectional equities: shrinkage of published anomalies is small (Chen and Zimmermann), EB-selected data-mined strategies held up out of sample before 2004 and weakened after (Chen and Dim, gross of costs). Must be declared with the grid; every configuration still counts into N; the lead decides whether a DSR gate stays on top (my reading: keep both). |
| Hierarchical (multilevel) models | maybe | Needs at least 3 families and several hundred fills per configuration. Jensen, Kelly and Pedersen show joint estimation increases discoveries, so it is less conservative than Holm when families are strong. Use only with the family structure and priors frozen before data. |
| Bayesian model averaging | maybe, leaning skip | Relevant only if the traded model is a linear markout regression with model uncertainty. Evidence is non-finance examples and monthly stock-return predictability (Avramov), not order-book data and not cost-inclusive. Under V43 the whole averaged model space is one frozen pipeline, and counting it as 1 trial is the lead's call. |
| Shannon entropy and entropy rate of discretized price changes | maybe (one pre-declared feature, I1) | Cheap and well defined. Published estimates put stock price changes within 0 to 0.10 bits of maximal entropy (Fiedor), close to estimation error. Fiedor states that predictability is not profitability. No cost-inclusive trading result was found. |
| Lempel-Ziv complexity | skip | Biased in short windows; highly correlated with CTW (Fiedor); in the worked example it is biased low where the block estimator is not, so it adds nothing over I1 but a trial. Usable only as a whole-day regime variable. |
| Approximate entropy (ApEn) | skip | Biased by self-matches (Delgado-Bonal and Marshak); rankings flip with the tolerance r. |
| Sample entropy (SampEn) | maybe, as a variant only | Better than ApEn, but it adds a configuration per (m, r, window) and has no finance evidence. Prefer one entropy feature (I1) to several. |
| Mutual information (KSG estimator) | use as a diagnostic only | Good nonlinear dependence measure, low bias (Kraskov et al.). Used to select features, every screened feature counts into N; used as a report on pre-fixed features, it adds nothing. No finance trading evidence. |
| Transfer entropy (Schreiber 2000) and lead-lag tests | maybe, leaning use (I2) | The only information-theory tool tied to the latency question. Huth and Abergel find 60% accuracy for lead-lag on tick data but no profit with market orders, and leave market making open; the response time (about 1 s) is above this program's tens of milliseconds, but not by much. For Gaussian data TE equals Granger causality up to a factor of 2 (Barnett et al.), so a linear Granger test is the baseline. No cost-inclusive out-of-sample TE trading result was found. |

**Overall.** For a one-contract order-book program, RMT does not apply to the trading side. Its live uses are a
diagnostic effective N for the trial matrix and Ledoit-Wolf as a routine regularizer. The Bayesian part (James-Stein,
empirical Bayes, hierarchical pooling) matters most, and it matters on the multiple-testing side: it estimates how
good the selected pilot configuration really is, which the DSR and Holm only gate. The information-theory part
offers one cheap feature test (I1) and one latency-linked lead-lag test (I2). The published evidence says
predictability measured this way does not by itself pay the spread.

---

##### 17. References

Bibliographic details (journal, volume, pages) are given from the saved files' title pages where those show them.
Where a saved file is a preprint or working paper, I name both. Volume and page numbers marked (vp) come from my
own knowledge and were not checked against a publisher page in this session.

1. Andrews, I., Kitagawa, T. and McCloskey, A. (2018). Inference on winners. CeMMAP working paper CWP73/18
   (published version: Quarterly Journal of Economics 139(1), 2024 (vp)). File `andrews_kitagawa_mccloskey_2018_winners.pdf`.
2. Avramov, D. (2002). Stock return predictability and model uncertainty. Journal of Financial Economics 64(3),
   423-458 (vp). File `avramov_2002_bma_draft.pdf` (a 2001 draft on a forum host; weak provenance).
3. Bailey, D. H. and [quote removed: 23 words] (vp). File
   `bailey_lopezdeprado_2014_dsr.pdf`.
4. Bailey, D. H., Borwein, J. M., López de Prado, M. and Zhu, Q. J. (2017). The probability of backtest overfitting.
   Journal of Computational Finance 20(4), 39-69 (vp). File `bailey_etal_pbo.pdf`.
5. Barnett, L., Barrett, A. B. and Seth, A. K. (2009). Granger causality and transfer entropy are equivalent for
   Gaussian variables. Physical Review Letters 103, 238701 (vp). arXiv 0910.4514. File `barnett_2009_granger_te.pdf`.
6. Bongiorno, C. and Challet, D. (2022). Statistical inference of lead-lag at various timescales between
   asynchronous time series from p-values of transfer entropy. arXiv 2206.10173. File `te_leadlag_pvalues_2022.pdf`.
7. Bun, J., Bouchaud, J.-P. and Potters, M. (2017). Cleaning large correlation matrices: tools from random matrix
   theory. Physics Reports 666, 1-109 (vp). arXiv 1610.08104. File `bun_bouchaud_potters_2017_cleaning.pdf`.
8. Chen, A. Y. (2024). Do t-stat hurdles need to be raised? Identification of publication bias in the cross-section
   of stock returns. arXiv 2204.10275. File `chen_tstat_hurdles.pdf`.
9. Chen, A. Y. and Dim, C. High-throughput asset pricing. arXiv 2311.10685v3. File `chen_dim_high_throughput.pdf`.
10. Chen, A. Y. and Zimmermann, T. Publication bias in asset pricing research. arXiv 2209.13623. File
    `chen_zimmermann_pubbias_eb.pdf`.
11. Delgado-Bonal, A. and Marshak, A. (2019). Approximate entropy and sample entropy: a comprehensive tutorial.
    Entropy 21(6), 541. File `delgado_bonal_2019_apen_sampen.xml` (Europe PMC full text, PMC7515030).
12. Dimpfl, T. and Peter, F. J. (2012). Using transfer entropy to measure information flows between financial
    markets. SFB 649 discussion paper 2012-051, Humboldt University Berlin (published in Studies in Nonlinear
    Dynamics and Econometrics 17(1), 2013 (vp)). File `dimpfl_peter_2012_te.pdf`.
13. [quote removed: 16 words] (vp). File `efron_2011_tweedie.pdf`.
14. Efron, B. and Morris, C. (1977). Stein's paradox in statistics. Scientific American 236(5), 119-127 (vp). File
    `efron_morris_1977_sciam.pdf` (scanned image, no text layer; not quoted).
15. Fiedor, P. (2014). Frequency effects on predictability of stock returns. arXiv 1310.5540. File
    `fiedor_2014_frequency_predictability.pdf`.
16. Harvey, C. R. and Liu, Y. (2015). Backtesting. Journal of Portfolio Management 42(1), 13-28 (vp). File
    `harvey_liu_2015_backtesting.pdf`.
17. [quote removed: 18 words]
    Statistical Science 14(4), 382-417 (vp). File `hoeting_1999_bma.pdf`.
18. Huth, N. and Abergel, F. (2014). High frequency lead/lag relationships: empirical facts. Journal of Empirical
    Finance 26, 41-58 (vp). arXiv 1111.7103. File `huth_abergel_2014_leadlag.pdf`.
19. James, W. and Stein, C. (1961). Estimation with quadratic loss. Proceedings of the Fourth Berkeley Symposium on
    Mathematical Statistics and Probability, vol. 1, 361-379 (vp). [Not fetched: Project Euclid returned a bot
    page.]
20. Jensen, T. I., Kelly, B. and Pedersen, L. H. (2021 working paper, 2021-01-28 version). Is there a replication
    crisis in finance? (published in Journal of Finance 78(5), 2023 (vp)). File
    `jensen_kelly_pedersen_2021_replication.pdf`.
21. Kontoyiannis, I. (1998), cited through Fiedor (2014) for the Lempel-Ziv entropy-rate estimator. [unverified: not
    fetched.]
22. Kraskov, A., Stögbauer, H. and Grassberger, P. (2004). Estimating mutual information. Physical Review E 69,
    066138 (vp). arXiv cond-mat/0305641. File `kraskov_2004_mi.pdf`.
23. Laloux, L., Cizeau, P., Bouchaud, J.-P. and Potters, M. (1999). Noise dressing of financial correlation
    matrices. Physical Review Letters 83(7), 1467-1470 (vp). arXiv cond-mat/9810255. File
    `laloux_1999_noise_dressing.pdf`.
24. Ledoit, O. and Péché, S. (2011), cited through Ledoit and Wolf (2020) for the oracle nonlinear shrinkage formula.
    [unverified: not fetched.]
25. Ledoit, O. and Wolf, M. (2004a). Honey, I shrunk the sample covariance matrix. Journal of Portfolio Management
    30(4), 110-119 (vp). File `ledoit_wolf_2004_honey.pdf`.
26. Ledoit, O. and Wolf, M. (2004b). A well-conditioned estimator for large-dimensional covariance matrices. Journal
    of Multivariate Analysis 88(2), 365-411 (vp). File `ledoit_wolf_2004_jmva.pdf`.
27. Ledoit, O. and Wolf, M. (2017). [quote removed: 16 words] 30(12), 4349-4388 (vp). File `ledoit_wolf_2017_goldilocks.pdf`.
28. Ledoit, O. and Wolf, M. (2020). Analytical nonlinear shrinkage of large-dimensional covariance matrices. Annals
    of Statistics 48(5) (vp). University of Zurich working paper 264. File `ledoit_wolf_analytical_nls.pdf`.
29. Lempel, A. and Ziv, J. (1976). On the complexity of finite sequences. IEEE Transactions on Information Theory 22(1)
    (vp). [unverified: not fetched; used only through Fiedor (2014).]
30. Miller, G. A. (1955), the Miller-Madow bias correction. [unverified: not fetched.]
31. Pantaleo, E., Tumminello, M., Lillo, F. and Mantegna, R. N. (2011). [quote removed: 18 words] 11(7), 1067-1080 (vp). arXiv 1004.4272. File `pantaleo_2011_covariance.pdf`.
32. Pincus, S. M. (1991). Approximate entropy as a measure of system complexity. Proceedings of the National Academy
    of Sciences 88(6), 2297-2301 (vp). File `pincus_1991_apen_pmc.html` (abstract page only; the PDF fetches
    returned bot pages).
33. Plerou, V., Gopikrishnan, P., Rosenow, B., Amaral, L. A. N., Guhr, T. and Stanley, H. E. (2002). Random matrix
    approach to cross correlations in financial data. Physical Review E 65, 066126 (vp). arXiv cond-mat/0108023.
    File `plerou_2002_rmt.pdf`.
34. Schreiber, T. (2000). Measuring information transfer. Physical Review Letters 85(2), 461-464 (vp). arXiv
    nlin/0001042. File `schreiber_2000_transfer_entropy.pdf`.
35. Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal 27, 379-423 and
    623-656 (vp). File `shannon_1948.pdf`.
36. RunPod. GPU cloud pricing page, https://www.runpod.io/pricing, fetched 2026-10-21 09:50:34 UTC. File
    `runpod_pricing.html`.
37. Lambda. GPU cloud pricing page, https://lambda.ai/pricing, fetched 2026-10-21 09:50:36 UTC. File
    `lambda_pricing.html`.
38. Program code: `screening/stage_e_verdict.py` (`dsr_table`), read for how the program computes the DSR.

---

##### 18. Evidence table

Every quote below was machine-checked against the saved file named in its row (letters and digits only, case
folded, so pdftotext line breaks and hyphenation do not block a match). Script:
`work/C2_StatsRMT/C2_StatsRMT_evidence.py`; result: 58 rows, 0 failures (run 2026-10-21 05:15 PDT, from the output file's mtime). Files are
under `reports/stage_e28_briefs/pages/C2_StatsRMT/` except the program code row. Where a `.txt` file is named, the
`.raw.txt` reading-order version beside it was also searched, because the layout `.txt` splits two-column pages.

| # | Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|---|
| 1 | DSR deflates by the number of independent trials and the variance of trial results | Bailey and López de Prado 2014 | "the number of independent trials carried out (N); ii) the variance of the backtest results" | `bailey_lopezdeprado_2014_dsr.txt` |
| 2 | DSR's N means independent trials, not raw trials | Bailey and López de Prado 2014 | "It is critical to understand that the N used to compute" | `bailey_lopezdeprado_2014_dsr.txt` |
| 3 | DSR paper links its correction to shrinkage and regression to the mean | Bailey and López de Prado 2014 | "regression to the mean" | `bailey_lopezdeprado_2014_dsr.txt` |
| 4 | Program's DSR uses the population variance of trial Sharpe ratios | repo code | "the Sharpe variance over ``variance_over`` (population variance)" | `screening/stage_e_verdict.py` |
| 5 | Top S&P eigenvalue far above the MP edge | Laloux et al. 1999 | "25 times larger than the predicted" | `laloux_1999_noise_dressing.txt` |
| 6 | MP fits most of the S&P spectrum; top 6% exceed the edge | Laloux et al. 1999 | [quote removed: 19 words] | `laloux_1999_noise_dressing.txt` |
| 7 | Most US stock correlation eigenvalues lie in the RMT band | Plerou et al. 2002 | "a majority of the eigenvalues of C fall within the RMT bounds" | `plerou_2002_rmt.txt` |
| 8 | Cleaning lowers out-of-sample risk on stock panels | Bun, Bouchaud and Potters 2017 | "it is always better to use a cleaned correlation matrix" | `bun_bouchaud_potters_2017_cleaning.txt` |
| 9 | Effective q differs from N/T in financial data | Bun, Bouchaud and Potters 2017 | "one often observes empirically, especially with financial data, that the value of q = N/T" | `bun_bouchaud_potters_2017_cleaning.txt` |
| 10 | RIE best in all but one case; LW linear wins once | Bun, Bouchaud and Potters 2017 | [quote removed: 16 words] | `bun_bouchaud_potters_2017_cleaning.txt` |
| 11 | Negative: no estimator beats sample covariance long-only with T > N | Pantaleo et al. 2011 | [quote removed: 25 words] | `pantaleo_2011_covariance.txt` |
| 12 | Sample covariance should not be used for optimization | Ledoit and Wolf 2004 (JPM) | "nobody should be using the sample covariance matrix for the purpose of portfolio optimization" | `ledoit_wolf_2004_honey.txt` |
| 13 | Shrinkage cuts tracking error, raises information ratio | Ledoit and Wolf 2004 (JPM) | [quote removed: 21 words] | `ledoit_wolf_2004_honey.txt` |
| 14 | Optimal shrinkage intensity derivation (first-order condition) | Ledoit and Wolf 2004 (JMVA) | "The first order condition is" | `ledoit_wolf_2004_jmva.txt` |
| 15 | Nonlinear shrinkage dominates linear in stock backtests | Ledoit and Wolf 2017 | [quote removed: 20 words] | `ledoit_wolf_2017_goldilocks.txt` |
| 16 | Analytical NLS is fast and scales to p = 10,000 | Ledoit and Wolf 2020 | [quote removed: 18 words] | `ledoit_wolf_analytical_nls.txt` |
| 17 | Oracle nonlinear formula is due to Ledoit and Péché | Ledoit and Wolf 2020 | "was first discovered by Ledoit and Péché (2011, Theorem 3)" | `ledoit_wolf_analytical_nls.txt` |
| 18 | Largest estimates overstate their means (selection bias) | Efron 2011 | [quote removed: 28 words] | `efron_2011_tweedie.txt` |
| 19 | Normal prior gives Tweedie posterior mean (1 - 1/V) z | Efron 2011 | "Tweedie’s formula becomes E{µ/z} = (1 − 1/V )z." | `efron_2011_tweedie.txt` |
| 20 | James-Stein replaces 1/V by an unbiased estimate | Efron 2011 | "substitutes the unbiased estimator" | `efron_2011_tweedie.txt` |
| 21 | EB bias correction worked in Efron's examples | Efron 2011 | "the empirical Bayes bias correction lˆi0 was quite effective in both groups" | `efron_2011_tweedie.txt` |
| 22 | Shrinkage toward the prior is what removes false discoveries | Jensen, Kelly and Pedersen 2021 (WP) | "Reduction of false discoveries is achieved first by shrinking estimates toward the prior." | `jensen_kelly_pedersen_2021_replication.txt` |
| 23 | Hierarchical model shrinks toward cluster means | Jensen, Kelly and Pedersen 2021 (WP) | [quote removed: 22 words] | `jensen_kelly_pedersen_2021_replication.txt` |
| 24 | Joint estimation increases discoveries | Jensen, Kelly and Pedersen 2021 (WP) | [quote removed: 18 words] | `jensen_kelly_pedersen_2021_replication.txt` |
| 25 | Factors replicate out-of-sample internationally | Jensen, Kelly and Pedersen 2021 (WP) | "covering 93 countries" | `jensen_kelly_pedersen_2021_replication.txt` |
| 26 | Naive inference on the selected best is biased | Andrews, Kitagawa and McCloskey 2018 (WP) | "conventional estimates are biased and conventional confidence intervals are unreliable" | `andrews_kitagawa_mccloskey_2018_winners.txt` |
| 27 | Winners problem covers the best backtested strategy | Andrews, Kitagawa and McCloskey 2018 (WP) | "the best-performing investment strategy based on historical data" | `andrews_kitagawa_mccloskey_2018_winners.txt` |
| 28 | EB shrinkage of published anomalies is only 10-15% | Chen and Zimmermann (arXiv 2209.13623) | "the average correction (shrinkage) accounts for only 10 to 15 percent of in-sample mean returns" | `chen_zimmermann_pubbias_eb.txt` |
| 29 | EB-selected data-mined strategies earn out of sample (gross) | Chen and Dim (arXiv 2311.10685v3) | "earns out-of-sample returns of 5.7% per year over the 1983-2020 sample" | `chen_dim_high_throughput.txt` |
| 30 | Negative: EB accuracy worse post-2004 | Chen and Dim (arXiv 2311.10685v3) | "Post-2004, EB has more difficulty with accuracy" | `chen_dim_high_throughput.txt` |
| 31 | Popular multiple-testing methods miss OOS performers | Chen and Dim (arXiv 2311.10685v3) | "Multiple testing methods popular in finance fail to identify most out-of-sample performers" | `chen_dim_high_throughput.txt` |
| 32 | EB and FDR are strongly identified from published data | Chen (arXiv 2204.10275) | "empirical Bayes shrinkage and the FDR) can be strongly identified" | `chen_tstat_hurdles.txt` |
| 33 | Multiple-testing haircut is nonlinear | Harvey and Liu 2015 | [quote removed: 22 words] | `harvey_liu_2015_backtesting.txt` |
| 34 | BMA improves out-of-sample prediction (non-finance) | Hoeting et al. 1999 | "In these examples, BMA provides improved out-ofsample predictive performance." | `hoeting_1999_bma.txt` |
| 35 | BMA beats model selection for stock-return predictability | Avramov 2002 (2001 draft) | "the out-of-sample performance of the Bayesian approach is superior to that of model selection criteria" | `avramov_2002_bma_draft.txt` |
| 36 | Shannon's uniqueness theorem for H | Shannon 1948 | "three above assumptions is of the form" | `shannon_1948.txt` |
| 37 | Stock price changes near maximal entropy | Fiedor 2014 | [quote removed: 24 words] | `fiedor_2014_frequency_predictability.txt` |
| 38 | Predictability is not profitability | Fiedor 2014 | "We propose that predictability is a prerequisite for profitability" | `fiedor_2014_frequency_predictability.txt` |
| 39 | LZ and CTW estimates agree | Fiedor 2014 | "both used algorithms are indeed highly correlated" | `fiedor_2014_frequency_predictability.txt` |
| 40 | LZ estimator definition | Fiedor 2014 | [quote removed: 21 words] | `fiedor_2014_frequency_predictability.txt` |
| 41 | ApEn needs about 1000 points | Pincus 1991 (abstract only) | "can classify complex systems, given at least 1000 data values" | `pincus_1991_apen_pmc.html.txt` |
| 42 | ApEn is biased | Delgado-Bonal and Marshak 2019 | "Due to its theoretical definition, ApEn is a biased statistic" | `delgado_bonal_2019_apen_sampen.txt` |
| 43 | SampEn excludes self-matches | Delgado-Bonal and Marshak 2019 | "SampEn does not allow self-counting while ApEn does" | `delgado_bonal_2019_apen_sampen.txt` |
| 44 | ApEn/SampEn rankings flip with tolerance r | Delgado-Bonal and Marshak 2019 | [quote removed: 19 words] | `delgado_bonal_2019_apen_sampen.txt` |
| 45 | KSG MI estimator is data efficient and low bias | Kraskov, Stögbauer and Grassberger 2004 | "adaptive (the resolution is higher where data are more numerous), and have minimal bias" | `kraskov_2004_mi.txt` |
| 46 | MI has no direction | Schreiber 2000 | [quote removed: 16 words] | `schreiber_2000_transfer_entropy.txt` |
| 47 | TE is directional | Schreiber 2000 | [quote removed: 19 words] | `schreiber_2000_transfer_entropy.txt` |
| 48 | Gaussian TE equals Granger causality up to factor 2 | Barnett, Barrett and Seth 2009 | "Granger causality and transfer entropy are equivalent up to a factor of 2" | `barnett_2009_granger_te.txt` |
| 49 | Markov bootstrap null for TE | Dimpfl and Peter 2012 (WP) | [quote removed: 18 words] | `dimpfl_peter_2012_te.txt` |
| 50 | TE p-values give the lead-lag timescale | Bongiorno and Challet 2022 (arXiv 2206.10173) | "allows to measure the timescale at which information transfer is maximal and vanishes" | `te_leadlag_pvalues_2022.txt` |
| 51 | Lead-lag predicts 60% of lagger moves | Huth and Abergel 2014 | [quote removed: 22 words] | `huth_abergel_2014_leadlag.txt` |
| 52 | Negative: lead-lag does not pay the spread with market orders | Huth and Abergel 2014 | [quote removed: 19 words] | `huth_abergel_2014_leadlag.txt` |
| 53 | Lead-lag may still help market making | Huth and Abergel 2014 | "it could be used for other trading purposes such as market-making or best execution" | `huth_abergel_2014_leadlag.txt` |
| 54 | Stock response to index-future move about 1 s | Huth and Abergel 2014 | [quote removed: 21 words] | `huth_abergel_2014_leadlag.txt` |
| 55 | Cloud GPU price: RTX 4090 | RunPod pricing page (fetched 2026-10-21) | "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr" | `runpod_pricing.html.txt` |
| 56 | Cloud GPU price: A100 PCIe 80 GB | RunPod pricing page (fetched 2026-10-21) | "A100 PCIe 80 GB VRAM 117 GB RAM 8 vCPUs $ 1.79 /hr" | `runpod_pricing.html.txt` |
| 57 | Cloud GPU price: H100 PCIe | RunPod pricing page (fetched 2026-10-21) | "H100 PCIe 80 GB VRAM 188 GB RAM 16 vCPUs $ 2.89 /hr" | `runpod_pricing.html.txt` |
| 58 | Cloud GPU price: A100 PCIe 40 GB per GPU-hour | Lambda pricing page (fetched 2026-10-21) | "NVIDIA A100 PCIe 40 GB 120 900 GiB 1 TiB SSD $1.99" | `lambda_pricing.html.txt` |

---

##### 19. Gaps, failures and open items

- **Not fetched or blocked:** James and Stein (1961; Project Euclid bot page), Efron and Hastie CASI and Efron LSI
  (404 at every author URL tried), the Pincus (1991) PDF (bot pages from PMC and Europe PMC; only the abstract page
  is used), the Lempel-Ziv (1976/1977) originals, Kontoyiannis (1998), Ledoit and Péché (2011), Miller (1955). Each
  claim resting on these is marked [unverified] or cited through a fetched paper that quotes it.
- **Scanned, not quoted:** Efron and Morris (1977) has no text layer and no OCR tool is installed.
- **Weak provenance:** the Avramov (2002) text is a 2001 draft hosted on a forum site; wording may differ from the
  published version.
- **Gross, not net:** the Chen and Dim EB out-of-sample returns carry no transaction-cost adjustment (a text search (grep -a) for "cost" finds only accounting variable names and one reference title).
- **No evidence at this program's scale.** In this search budget I found no out-of-sample, cost-inclusive result at
  retail latency for any method here on a single futures contract. The finance evidence is equity cross-sections
  (RMT, shrinkage, EB, hierarchical), monthly predictability (BMA), and tick-data lead-lag without profit from
  market orders (Huth and Abergel). Treat this as an absence of evidence within the budget, not as proof that the
  methods fail.
- **Assumed, not measured:** the 1.5-tick standard deviation of the 60-s markout behind every sample-size figure.
  The pilot measures it.
- **Synthetic design:** the effective-N comparison (section 1) is one synthetic correlation structure (5 clusters,
  0.6 within, 0.1 across). The ordering of the estimators may change with other structures.
- **Code:** my Lempel-Ziv implementation is O(n^2) and too slow for 2 million symbols without a rewrite.
- **Searches:** 15 of 60 WebSearch calls used; no budget notice was seen. This resumption (05:16 PDT) made no new
  web calls. It wrote sections 14 to 19 from pages already saved.
- **Decisions left to the lead:** whether a frozen BMA or hierarchical pipeline counts as 1 trial or as every model
  it contains; whether a DSR gate stays on top of an EB selection rule; whether R1 is reported at all; which of
  E1, E2, E3, I1 and I2 (if any) enter a registration.

##### Corrections after review (Stage E.28, MathReviewer G4)

- MG4-10: two-level example kept at prior mean 0: tau_b^2 = 0.0211 (mean of squared family means 0.0227 minus 0.0016), kappa_b = 0.930, posteriors 0.186 / -0.012 / -0.156. The script's part D still computes the grand-mean version; see R_fix_G4.md.
- MG4-11: the k = 4 entropy-rate bias claim replaced by the measured 0.020 bits at n = 2,000 (0.005 at 20,000), the same size as the 0.016-bit effect, with the first-order scale 0.058 bits.
- MG4-12: printed timings changed to the saved JSON values (clip 1.16, LW 3.01, RIE 1.18, NLS 1.41 ms) in the compute lines, the race table and the cost table.
- MG4-14: Fiedor gaps restated as 0 to 0.10 bits, with one estimate above the maximum (section 10).
- MG4-15: citation changed to "eq. 1 (restated under eq. 2) and Appendix 1".
- MG4-16: the Chen-Dim cost search now says "grep -a" and names the one reference title (both places).
- MG4-17: the Lempel-Ziv verdict row now cites correlation with CTW only and the worked-example bias.
- MG4-18: the +7.6% overstatement is described as about 7%, of which 0.7 points is the formula's approximation.
- Not applied (style NOTE): MG4-13.

Lead note (Stage E.28, after MathReviewer G4): the examples script part_d and its JSON still hold the grand-mean values;
the text above uses the review's prior-mean-0 option (MG4-10), and the script output is superseded for that example.


### 2.7 Fractional differencing, meta-labeling, purged CV, wavelets and spectral methods

Source file: reports/stage_e28_briefs/C2_AFML.md.

#### E.28 methods brief, Part C2: fractional differencing, labels and validation (AFML), wavelets and spectral methods

Worker: C2_AFML (MethodReader, opus). Written 2026-10-21 PDT, starting 02:44. Pages:
`reports/stage_e28_briefs/pages/C2_AFML/` (log: `log.tsv`). Scripts and outputs:
`reports/stage_e28_briefs/work/C2_AFML/` (`C2_AFML_examples.py` with `C2_AFML_examples.json`;
`C2_AFML_lgb_probe.py` with `C2_AFML_lgb_probe.json`). Every number marked "measured" or "computed" comes from those
files, which use synthetic data only. No market data was read, nothing is registered, and N stays 538.

How to read this section. Section 0 says what the pilot will measure and why these methods matter for it. Sections 1
to 10 take each method in turn and answer the brief's eight items: (1) idea, (2) equations, (3) data, (4) what it
estimates or decides, (5) worked example, (6) pilot hypothesis, (7) compute, (8) evidence. Section 11 sums up compute,
section 12 lists the candidate hypotheses in one table, and section 13 gives verdicts. The references, the evidence
table and the gaps log come after that.

Source caveat, stated once. *Advances in Financial Machine Learning* (AFML, Lopez de Prado 2018, Wiley) is a paid
book, and I did not fetch it. Its methods are quoted here from the author's own summary paper, which states them with
the same equations and points to the book chapters: Lopez de Prado (2018), "The 10 Reasons Most Machine Learning
Funds Fail", *Journal of Portfolio Management* 44(6) (file `lopezdeprado_2018_10reasons_jpm.txt`). The
fixed-width-window details come from the open-source mlfinpy documentation, which quotes chapter 5
(`mlfinpy_fracdiff.txt`). Hosking (1981), Andersen and Bollerslev (1997), Gencay, Selcuk and Whitcher (2002, book;
2001, paper) and Arian et al. (2024) are paywalled. For those I cite open full-text secondary sources, and claims
taken from abstracts or citing papers are marked [unverified]. pdftotext garbles some math symbols. Where a quote is
garbled I say so and restate the equation in clean notation.

---

##### 0. What the pilot gives these methods to work with

Part B buys one schema for one CME contract for about 4 months. For a simulated 1-lot passive order it measures:

- a fill indicator F_i in {0, 1} for each order i;
- a queue time Q_i, the seconds from posting to fill (censored when the order is cancelled or never fills);
- markouts M_i(h) = s_i (m_{t_i + h} - p_i) / tick, for h in {1, 10, 60} seconds. Here s_i = +1 for a filled buy
  and -1 for a filled sell, p_i is the fill price and m is the mid price.

Three features of this data shape the rest of this section:

1. **The labels look forward and overlap.** M_i(60) depends on the 60 seconds after the fill. If orders are posted
   every few seconds, neighbouring labels share most of their future path. This is exactly the situation that
   AFML's uniqueness weights (section 4), purging and embargo (section 5) and CPCV (section 6) were built for.
2. **The features are not stationary.** Price levels, cumulative order-flow imbalance and queue depth drift and
   trend. Fractional differencing (section 1) claims to make such series stationary while keeping their memory.
3. **The data has strong time-of-day structure.** Fill rates, spreads, depth and volatility all depend on the time
   of day, including the Globex open, the 08:30 ET data releases, the cash open and close, and the 16:00 to 17:00 CT
   maintenance halt. Spectral and periodicity methods (sections 9 and 10) measure and remove that structure.
   Wavelets (sections 7 and 8) split a series by time scale.

None of these methods is a strategy by itself. They are preprocessing, labelling and validation tools. Their value
here depends on two things: whether they make the single honest test of a frozen pipeline (V43) more powerful, and
how many configurations they add to N.

---

##### 1. Fractional differencing (Hosking 1981; AFML ch. 5, fixed-width window, minimum d passing ADF)

###### 1.1 Idea

Taking returns (the first difference of log prices) makes a price series stationary, but it throws away the level.
Every value of a return series "forgets" where the price was. The opposite choice keeps the full level but is
non-stationary, and most estimators assume stationarity. Fractional differencing takes a non-integer amount d
between 0 and 1 of differencing. The output is a weighted sum of the current and past values, with weights that
decay slowly. Lopez de Prado proposes the smallest d whose output passes a unit-root test, on the argument that this
keeps "as much memory as possible" (`lopezdeprado_2018_10reasons_jpm.txt`, line 259). In his words: [quote removed: 17 words] (`lopezdeprado_2018_10reasons_jpm.txt`, lines
282-283).

Hosking (1981) introduced the operator in time-series modelling as ARIMA(0, d, 0), "fractionally differenced"
noise. A history paper puts it this way: Hosking "proposed to reverse this order of operations, i.e discretising
first, then fractionally differencing", and the result "for 0 < d < 1/2 is stationary and possesses long memory"
(`graves_etal_2014_long_memory_history.txt`, lines 1065-1071). I did not obtain Hosking (1981) itself. Its theorems
are cited through Graves et al. (2014) and Hurvich's NYU handout.

###### 1.2 Equations

**The operator.** Let B be the backshift operator, B x_t = x_{t-1}. For real d, the binomial series gives

    (1 - B)^d = sum_{k=0}^{inf} w_k B^k,   w_0 = 1,   w_k = -w_{k-1} (d - k + 1) / k.

The output is x~_t = sum_k w_k x_{t-k}. The AFML summary gives exactly this recursion, 𝜔𝑘 = −𝜔𝑘−1 (𝑑−𝑘+1)/𝑘, with "𝜔0 = 1"
(`lopezdeprado_2018_10reasons_jpm.txt`, lines 283-288; the recursion is restated because pdftotext splits the
fraction over three lines). The closed form is w_k = (-1)^k C(d, k), where C(d, k) = d(d-1)...(d-k+1)/k! is the generalised binomial
coefficient. Equivalently, w_k = Gamma(k - d) / (Gamma(k + 1) Gamma(-d)). Hurvich writes the same coefficients
(his π_j) as Gamma(j - d) / (Gamma(j + 1) Gamma(-d)), a fraction split over lines 81-83 in the extraction, and notes that "π j ∼ j −d −1/Γ(−d ) as j → ∞"
(`hurvich_farima_handout.txt`, line 119; the exponent is -d-1).

*Derivation summary.* Expand (1 - z)^d = sum_k C(d, k)(-z)^k, which is valid for |z| < 1. Then
w_k / w_{k-1} = -(d - k + 1)/k, which is the recursion above. Stirling's formula gives
|w_k| ~ k^{-d-1} / |Gamma(-d)|, so the weights decay as a power law, not exponentially. That slow decay is the "long
memory."

**Special cases.** For d = 0 the weights are (1, 0, 0, ...), so the output equals the input. For d = 1 they are
(1, -1, 0, ...), which is ordinary returns. For 0 < d < 1, "all weights after 𝜔0 = 1 are negative and greater than
-1" (`lopezdeprado_2018_10reasons_jpm.txt`, lines 293-299).

**Stationarity (Hosking's model).** If x_t = (1 - B)^{-d} e_t with e_t white noise, then x_t is weakly stationary for
d in (-0.5, 0.5). Its spectral density is

    f(lambda) = (sigma^2 / 2 pi) |2 sin(lambda / 2)|^{-2d},   so   f(lambda) ~ (sigma^2 / 2 pi) lambda^{-2d} as lambda -> 0.

Hurvich: "If d ∈ (−.5 , .5), then {xt } is weakly stationary" and "the ARIMA (0,d ,0) process will not be stationary
if d ≥ .5" (`hurvich_farima_handout.txt`, lines 121 and 151). The spectral density appears at lines 158-169, with
garbled symbols. Its autocorrelation decays as k^{2d-1}, a standard result I did not verify against Hosking's own
text, so it is marked [unverified]. The application to prices follows from this. If the log price is I(1)
(integrated of order 1), then (1 - B)^d applied to it is I(1 - d). That output is stationary only when 1 - d < 0.5,
that is d > 0.5, in the infinite-window theory.

**Expanding versus fixed-width window (FFD).** A sample of length T only supplies the first t weights at time t.
Early outputs therefore use fewer weights than late ones (an "expanding window"), and AFML shows this gives the output
a drift. The fixed-width fix keeps only the weights larger than a threshold tau and applies that same window at every
t:

    l* = largest k with |w_k| >= tau;   x~_t = sum_{k=0}^{l*} w_k x_{t-k}   for t > l*.

The mlfinpy documentation quotes chapter 5: [quote removed: 28 words]
(`mlfinpy_fracdiff.txt`, lines 66-67). Its function signature describes `thresh` as the "Threshold for minimum weight"
(line 92). The weight-loss ratio lambda_l that the docs define (lines 58-63) belongs to the expanding-window variant.

**Choosing d.** Compute FFD for d on a grid (for example 0, 0.05, ..., 1). Run an augmented Dickey-Fuller (ADF) test
on each output and pick the smallest d whose ADF statistic is below the 5% critical value. The ADF regression is

    Delta y_t = a + b y_{t-1} + sum_{i=1}^{p} c_i Delta y_{t-i} + e_t,   H0: b = 0 (unit root),   statistic = b_hat / se(b_hat).

The statistic is compared with Dickey-Fuller critical values, not normal ones (about -2.86 at 5% with a constant).
mlfinpy: [quote removed: 16 words]
(`mlfinpy_fracdiff.txt`, lines 123-124).

**A property the sources do not state (my derivation, checked numerically).** The FFD weights do not sum to zero.
Partial sums of binomial coefficients satisfy

    S(l) = sum_{k=0}^{l} w_k = prod_{k=1}^{l} (1 - d/k) = Gamma(l + 1 - d) / (Gamma(1 - d) Gamma(l + 1)) ~ l^{-d} / Gamma(1 - d).

Write x_{t-k} = x_t - (r_t + ... + r_{t-k+1}), with r the returns. Then

    x~_t = S(l*) x_t  -  sum_{k=1}^{l*} w_k (r_t + ... + r_{t-k+1}).

So the FFD output is a small multiple S(l*) of the price level plus a finite moving average of returns. If the price
has a unit root, the FFD output still has one, scaled by S(l*): about 0.070 for d = 0.4 and tau = 1e-4, a window of
282 weights (computed; `C2_AFML_examples.json`, key `ffd_weights`; the asymptotic formula gives 0.0703). With p = 1 the ADF
regression cannot absorb the long negative moving average in Delta x~_t (the weights after w_0 sum to S(l*) - 1, about
-0.87 at d = 0.3), so the test over-rejects (Schwert 1989). With Schwert's lag rule the rejection at d = 0.3 to 0.4 is
borderline or absent (`REV_G6_math_checks.json`). The output still carries a unit root scaled by S(l*). This does not
mean the series is stationary. It also means that a high correlation between the FFD output and the price level comes
mostly from that scaled level component. It is not evidence of predictive memory.

###### 1.3 Data needed, and whether one contract for 4 to 12 months is enough

FFD needs one time series sampled on a regular clock, an event clock or volume bars. The candidates are a mid-price
series, cumulative signed volume, cumulative OFI (order-flow imbalance) or queue depth. Any of the three schemas
(mbp-10, mbo, tbbo) supply mid prices and trades. Cumulative OFI and depth features need mbp-10 (depth) or mbo.
Length is not a constraint. Four months of 1-second bars is about 7.0 million points (84 x 23 x 3600 = 6,955,200; the
timing runs used 7.2 million). An FFD window of 282 to 1,458 points uses up less than 0.03% of that. What 4 months cannot do is tell a
real long-memory effect from a finite-sample artefact. The selected d* changes with the sample (section 1.5).

###### 1.4 What it estimates or decides

FFD decides a feature transform. The "minimum d" rule picks a single number d* from a unit-root test. It estimates
no relation to returns and makes no forecast. In the time-series literature, d is a parameter of a long-memory model
and is estimated by MLE or log-periodogram regression. AFML's d* is a different object: a preprocessing setting
chosen by a test threshold.

###### 1.5 Worked example (computed; `C2_AFML_examples.py`)

**Weights for d = 0.4.** The recursion gives w_0 = 1. Then w_1 = -1 (0.4 - 0)/1 = -0.4,
w_2 = -(-0.4)(0.4 - 1)/2 = 0.4 * (-0.6)/2 = -0.12, w_3 = -(-0.12)(0.4 - 2)/3 = 0.12 * (-1.6)/3 = -0.064,
w_4 = -0.0416 and w_5 = -0.029952. These match the script's output exactly. The window length and the weight sum
depend on tau:

| d | tau | window l*+1 | S = sum of weights | l^{-d}/Gamma(1-d) |
|---|---|---|---|---|
| 0.2 | 1e-4 | 497 | 0.248 | 0.248 |
| 0.4 | 1e-3 | 55 | 0.136 | 0.135 |
| 0.4 | 1e-4 | 282 | 0.070 | 0.070 |
| 0.4 | 1e-5 | 1,458 | 0.036 | 0.036 |
| 0.6 | 1e-4 | 140 | 0.023 | 0.023 |

**A pure random walk passes the "minimum d" test.** I simulated T = 200,000 i.i.d. normal log returns (sd 1e-4), so
nothing is predictable by construction, and applied FFD with tau = 1e-4. ADF was run on every 10th point, with one lagged difference (p = 1), the
setting AFML's own fixed-width-window snippet uses [unverified: book not fetched]:

| d | ADF t | corr(FFD, level) | corr(FFD_t, r_{t+1}) |
|---|---|---|---|
| 0.0 | -0.92 | 1.000 | -0.002 |
| 0.2 | -2.12 | 0.999 | -0.002 |
| 0.3 | -3.29 | 0.998 | -0.002 |
| 0.4 | -4.98 | 0.996 | -0.002 |
| 0.6 | -11.81 | 0.979 | -0.003 |
| 1.0 | -98.99 | 0.002 | -0.005 |

This reproduces the pattern Lopez de Prado reports for E-mini log prices: "[quote removed: 42 words]
(`lopezdeprado_2018_10reasons_jpm.txt`, lines 302-308). On a series with no memory to preserve, d = 0.3 already
passes ADF with a 0.998 correlation to the level, and FFD has zero correlation with the next return at every d. The
selected d* also moves with the sample: 0.35 on the first half, 0.15 on the second half and 0.30 on the full sample
(key `ffd_dstar_by_segment`). On this evidence, "passes ADF while correlated with the level" cannot by itself tell a
useful feature from a useless one.

###### 1.6 Pilot use: a testable hypothesis

- **H-FD1 (feature value).** In a frozen classifier for "adverse fill" (M_i(10) < 0, or M_i(60) below minus the
  per-side fee), replace the integer-differenced version of one drifting input (cumulative OFI or the mid price)
  with its FFD version. Fix tau = 1e-4 and choose d* inside each training fold by the ADF rule. H0: out-of-sample log
  loss is unchanged.
- **Statistic.** The mean per-fill difference in log loss between the two models over purged and embargoed test
  folds, with a Newey-West (HAC) t, or a block bootstrap over days.
- **Sample.** At least several thousand fills. The section 12 power formula is unit-free, so delta and sigma must be in the
  statistic's units (log loss per fill). With placeholders delta = 0.005 and sigma = 0.3 per fill it gives about 28,000
  independent fills; H-FD1's sample is set by the log-loss sd measured in the pilot. The tick-denominated example
  belongs to H-TB1 and H-ML1, not here. Overlapping 60-second labels reduce the effective sample
  (section 4).
- **Trial count.** 1 configuration if d* is set by the rule inside folds and tau is frozen. A grid of fixed d values
  adds one configuration per value (for example 5 for d in {0.2, 0.4, 0.6, 0.8, 1.0}).

###### 1.7 Compute

FFD is one convolution. On the laptop it took 0.55 s for 7.2 million points (d = 0.4, tau = 1e-5, window 1,458; FFT
convolution; measured, key `timing_ffd_7.2M_d0.4_tau1e-5_s`). The ADF grid over 20 values of d, run on a 1-in-10
subsample, takes seconds. No GPU or cloud machine is needed.

###### 1.8 Evidence that it works out of sample, at retail scale and latency

- **Original claim (in sample, no predictive test).** The E-mini example above reports ADF statistics and
  correlations only. It does not show a forecast improving. The paper's broader claim is: "Without memory, series
  will not be predictive" (`lopezdeprado_2018_10reasons_jpm.txt`, line 321). The simulation in section 1.5 shows
  that a high correlation with the level appears even when there is nothing to predict.
- **Gajda and Walasek (2020), Warsaw WP 32/2020.** Four stock indices, an ANN, judged by RMSE and [quote removed: 17 words] (`wne_wp338.txt`,
  abstract). This is a forecast-error comparison with no trading costs. It does not settle whether the target was
  made comparable across the two transforms. An RMSE on fractionally differenced targets is not a return forecast.
- **Slepaczuk and Bieganowski (2024, ICAIF; arXiv 2411.12753).** Crypto, supervised autoencoders. The method picks d*
  inside a walk-forward ("Fractional differencing will be applied to features using a walk-", line 83), charges a
  0.05% cost per trade ("Transaction cost for all assets amounts to 0.05%", line 327), and admits "research does not
  take into account slippage" (line 453). I found no ablation that removes FFD while keeping everything else, so the
  paper cannot isolate what FFD contributes.
- **Andersen and Bollerslev (1996, NBER w5752).** The established use of fractional differencing on high-frequency
  data is to model long memory in volatility, through absolute returns. It is not used to forecast price direction.
  This paper fractionally differences 5-minute absolute DM-dollar returns to study volatility persistence (see the
  "the fractionally difference five-minute" absolute returns at line 882, and the filter gain at line 848).
- **Independent critiques.** I found no peer-reviewed paper that tests AFML's FFD rule out of sample against plain
  returns at intraday frequency. My search on 2026-10-21 found applications and tutorials only. The critique here is
  my own derivation and simulation in sections 1.2 and 1.5, not a published result. *Retail latency:* FFD costs
  nothing to compute in real time (one dot product of about 300 weights per update), so latency is not the issue.
  Whether it adds information is.

**Assessment.** FFD is a cheap and harmless transform. Its signature claim, keeping memory while passing ADF, can be
reproduced on pure noise with a one-lag ADF, and the cited evidence for it is in sample or lacks an ablation. Treat it as one optional
feature variant, counted in N, never as a source of edge.

---

##### 2. The triple-barrier labelling method (AFML ch. 3)

###### 2.1 Idea

A fixed-horizon label ("did the price go up over the next h seconds?") ignores what happened along the way. A
position stopped out at minus 4 ticks and a position that ends at plus 1 tick count as opposite outcomes, even if the
first would have been closed long before the horizon. The triple-barrier method labels each event by which of three
exits it reaches first: a profit-taking level (upper), a stop-loss level (lower), or a time limit (vertical). In the
source's words: [quote removed: 49 words] (`lopezdeprado_2018_10reasons_jpm.txt`, lines 360-363).

###### 2.2 Equations

For event i, starting at time t_{i,0} with price p_{i,0}, a volatility estimate sigma_i (for example an EWMA of
recent returns), multipliers (u, l) and a vertical horizon h:

    upper_i = p_{i,0} (1 + u sigma_i),   lower_i = p_{i,0} (1 - l sigma_i),
    tau_up  = inf{ t in (t_{i,0}, t_{i,0} + h] : p_t >= upper_i },   tau_dn = inf{ t : p_t <= lower_i },
    t_{i,1} = min(tau_up, tau_dn, t_{i,0} + h),
    y_i = +1 if t_{i,1} = tau_up;  -1 if t_{i,1} = tau_dn;  sign(p_{t_{i,0}+h} - p_{i,0}) (or 0) otherwise.

The source states the timing conditions: [quote removed: 41 words] (lines 367-371). It also says the barriers scale with volatility: "a dynamic
function of estimated volatility (whether realized or implied)" (line 357). The interval [t_{i,0}, t_{i,1}] is the
label's span. Sections 4 to 6 use it.

**A fact the method leans on.** If the price is a driftless random walk and the barriers are symmetric, the
probability of hitting the upper barrier first is 1/2 (by the optional stopping theorem applied to the martingale
p_t). With asymmetric barriers at distances a above and b below, and no drift, P(up first) = b / (a + b). (Standard
gambler's-ruin result, ignoring the vertical barrier. My statement, not from the fetched sources.) So a model that
predicts "+1" more often than b/(a + b) of the time is claiming drift or path structure.

###### 2.3 Data, and whether one contract for 4 to 12 months is enough

The method needs a price path after each event at the resolution of the barriers. For a passive-order pilot, the
natural version is defined *after a fill*: a profit target k_u ticks better than the fill price, a stop k_l ticks
worse, and a vertical barrier at 10 s or 60 s. Trades and the best bid and offer are enough to compute it, so tbbo
suffices and mbp-10 is more than enough. With barriers of 1 to 4 MES ticks and a horizon of 60 s, four months yields
as many labels as there are simulated fills, typically thousands. Barrier hits within one second need event-time
(not 1-second bar) resolution, which all three schemas provide.

###### 2.4 What it estimates or decides

It defines the label (the target). It estimates nothing. Its parameters, (u, l, h) or (k_u, k_l, h), are design
choices, and each choice is a configuration counted in N.

###### 2.5 Worked example (computed by hand)

MES ticks are 0.25 index points. Event at p_0 = 100.00 (a toy price), barriers ±0.50 (2 ticks), vertical barrier
after 6 updates. Path: 100.25, 100.00, 99.75, 100.25, 100.50, 100.75.
- Update 1: 100.25 < 100.50 and > 99.50, no touch. Update 2: 100.00, no touch. Update 3: 99.75 > 99.50, no touch.
  Update 4: 100.25, no touch. Update 5: 100.50 >= 100.50, upper touched. So t_1 = update 5, y = +1, and the
  realised return is +0.50 = +2 ticks.
- With ±0.75 barriers instead, no barrier is touched before update 6. At update 6 the price is 100.75, which equals
  the upper barrier, so y = +1 at t_1 = 6, the same time as the vertical barrier. A barrier exactly on the last
  update shows that ties need a declared rule.
- A fixed-horizon label at update 3 would have been -1 (99.75 < 100). That is the path dependence the method exists
  to handle.

###### 2.6 Pilot use: a testable hypothesis

- **H-TB1 (conditional fill quality).** For filled 1-lot passive orders, define the triple-barrier outcome with
  k_u = k_l = 2 ticks and h = 60 s. Score the outcome in ticks: +k_u, -k_l, or the 60-s markout if the vertical
  barrier comes first. Subtract the per-side fee in ticks. H0: the mean is <= 0. H1: it is > 0 in a pre-declared
  subset, for example when the queue ahead at posting is below its median.
- **Statistic.** A one-sided HAC t on the per-fill net outcome, clustered by day. The fills are not independent
  because their spans overlap (section 4).
- **Sample.** 2,000 or more fills is a minimum guide. The power numbers are in section 12.
- **Trial count.** 1 per barrier and horizon pair. A small declared grid such as (k_u = k_l) in {1, 2, 4} times
  h in {10, 60} s adds 6. The Korean-stocks study below *optimised* its barriers. That practice inflates N and must
  be counted.

###### 2.7 Compute

Labelling is a single forward scan per event. With a vectorised first-passage search it is O(events x horizon
updates). For 10^5 fills and about 10^3 book updates per 60 s, that is about 10^8 comparisons, seconds on the
laptop. No GPU is needed.

###### 2.8 Evidence

- **Primary source.** The method is a definition. Its only stated advantage is realism of the target. The summary
  paper offers no out-of-sample test of triple-barrier labels against fixed-horizon labels.
- **Korean stocks (arXiv 2504.02249, 2025).** "we optimize the triple barrier labeling" (line 26) and arrive at a
  "29-day window and 9% barriers" chosen to "ensure balanced label" (lines 29 and 40-41). The results are
  classification metrics. The barrier search is itself a multiple-testing step.
- **Crypto (arXiv 2411.12753).** Uses triple-barrier labels with walk-forward and a 0.05% cost, but ignores slippage
  (quoted in section 1.8). There is no fixed-horizon control.
- **Hudson and Thames on E-mini (Singh and Joubert, about 2019).** Uses triple-barrier labels inside meta-labeling.
  See section 3.8.
- **No independent head-to-head found.** I found no peer-reviewed comparison of triple-barrier against
  fixed-horizon labels with cost-inclusive out-of-sample P&L. Classification accuracy on a triple-barrier label is
  not P&L. The label is only as good as its barrier choice, and those choices add trials.

**Assessment.** For the passive-order pilot, the triple-barrier outcome after a fill is a natural, pre-registerable
target. It is the realistic P&L of a "post, then exit at ±k ticks or at 60 s" rule. Its value is in defining the
measured quantity honestly, not in any predictive gain.

---

##### 3. Meta-labeling (AFML ch. 3; Joubert 2022 and later papers)

###### 3.1 Idea

Split the decision in two. A *primary* model (a rule, a fundamental view, or the simple rule "always join the best
bid") chooses the side. A *secondary* model learns when the primary model is right, and so decides whether to act
and how large to bet. The AFML summary puts it this way: [quote removed: 31 words]
(`lopezdeprado_2018_10reasons_jpm.txt`, lines 389-391). Also: [quote removed: 18 words] (lines 411-412). The intended trade-off is a primary model with
high recall and low precision, whose false positives the secondary model filters out (lines 403-409).

###### 3.2 Equations

- Primary side s_i in {-1, +1} for event i. The label comes from section 2 (or a fixed horizon): y_i in {-1, 0, +1}.
- **Meta-label:** z_i = 1 if s_i y_i > 0 (the primary model was right), else 0. Many implementations instead use
  z_i = 1[s_i r_i > 0], where r_i is the return over the label span.
- **Secondary model:** p_i = P(z_i = 1 | X_i), from any probabilistic classifier. The features X_i can include the
  primary model's own state. Act if p_i > c, a declared threshold, and optionally size the bet m_i = g(p_i).
- **Classification metrics.** The fetched text defines precision as "the number of true positives relative to the
  total number of predicted positives" and recall as "the number of true positives relative to the total number of
  positives" (lines 397-399). The F1 score is "the harmonic average between precision and recall" (lines 403-404):
  F1 = 2 P R / (P + R).
- **Link from precision to P&L (my derivation).** Suppose an accepted trade wins +a (net of costs) when z = 1 and
  loses -b when z = 0. Then the expected P&L per accepted trade is pi(c) a - (1 - pi(c)) b, where pi(c) is the
  precision at threshold c. It is positive exactly when pi(c) > b / (a + b). Joubert (2022) says the "relationships
  between binary classification metrics and strategy performance are explained" (abstract only, see 3.8), so this is
  presumably covered there. I could not verify that.
- **Bet sizing.** AFML ch. 10 maps p to a size through a test statistic, z = (p - 1/2) / sqrt(p (1 - p)), with
  m = 2 Phi(z) - 1. [unverified: chapter 10 not fetched. Meyer, Barziy and Joubert (2023) study calibration before
  sizing (`ht_metalabeling_repo_readme.md`).]

###### 3.3 Data, and whether one contract for 4 to 12 months is enough

Meta-labeling needs a primary rule's event list, a label per event, and features known at decision time. It needs
enough *primary events* to train a classifier and still test it once. For a passive-order pilot, the primary rule is
"post at the best bid or offer whenever condition A holds." Every posted order is an event, and the meta-label is
"this fill was non-toxic" (net 60-s markout > 0). Four months of one contract gives thousands to tens of thousands
of such events. Features such as queue position, depth imbalance and recent trade signs need mbp-10 (depth). Exact
queue position needs mbo. tbbo lacks depth beyond level 1.

**Pitfall specific to passive orders.** The meta-label exists only for orders that fill, and the fill itself depends
on the decision to keep the order resting. A secondary model trained on fills of an "always post" policy learns
P(non-toxic | filled, X). At deployment it decides *before* the fill, which changes which orders fill. If a model
cancels orders whose queue position was good, the remaining fills are a different population. The test has to
simulate the whole policy (post or cancel, then the fill model, then the markout). It cannot simply re-score the old
fills. This is a selection effect, and the sources do not discuss it for passive execution.

###### 3.4 What it estimates or decides

It estimates P(primary is right | X) and decides to act or pass, and possibly the size. It does not choose the side.

###### 3.5 Worked example (computed by hand)

A primary "always join" rule produces 1,000 fills. 45% of them are non-toxic, each worth a = +1.0 tick net. The
other 55% are toxic, each costing b = 1.2 ticks net (after fees).
- Primary alone: 0.45 x 1.0 - 0.55 x 1.2 = 0.45 - 0.66 = -0.21 ticks per fill, or -210 ticks in total.
- Break-even precision: b / (a + b) = 1.2 / 2.2 = 0.545.
- A secondary model at threshold c accepts 400 fills with precision 0.55: 0.55 x 1.0 - 0.45 x 1.2 = 0.55 - 0.54 =
  +0.01 ticks per fill, or +4 ticks in total. That is a 0.5-percentage-point precision margin over break-even (0.55 vs 0.545). With 400 fills
  and a per-fill sd near 1.1 ticks, the standard error is 1.1 / sqrt(400) = 0.055 ticks, so +0.01 is 0.18 standard
  errors. That is indistinguishable from zero. A meta-labeling gain that looks large in precision terms (0.45 to
  0.55) can still be untestable in P&L terms.
- Recall here is 220 / 450 = 0.49 (true positives accepted over all non-toxic fills), and F1 = 2(0.55)(0.49) /
  (0.55 + 0.49) = 0.52.

###### 3.6 Pilot use: a testable hypothesis

- **H-ML1 (fill-toxicity filter).** Primary rule: join the best bid or offer whenever the spread is 1 tick. The
  secondary model is a frozen gradient-boosted classifier on decision-time features: queue ahead, level-1 and
  level-5 depth imbalance, last-5 trade signs, and seconds since the last price change. A declared threshold c sets
  a ceiling on the cancel rate. H0: the mean net 60-s markout per filled order under the filtered policy is less
  than or equal to that under the unfiltered policy.
- **Statistic.** The difference in mean net markout per posted order (not per fill, so cancelled orders count as
  zero), estimated by a policy simulation on held-out days. Use a HAC t or a day-block bootstrap. Report precision
  and recall as diagnostics only.
- **Sample.** The test set must hold enough accepted fills. For a 0.25-tick difference at sd 2 ticks, about 1,000 accepted
  fills per arm for an unpaired comparison, or about 500 paired differences (same days, same posted orders) (section 12). One test on data that never selected the model (V43).
- **Trial count.** 1 model x the number of thresholds c declared (for example 2) x feature-set variants (keep to 1).
  So 2 configurations, plus any primary-rule variants.

###### 3.7 Compute

One LightGBM fit on 10^6 rows x 30 features with 200 trees took 5.6 s on 8 threads (measured,
`C2_AFML_lgb_probe.json`). A 45-split CPCV of one configuration takes about 4 minutes, and 100 configurations about
7 hours. Laptop-feasible. No GPU is needed.

###### 3.8 Evidence

- **Lopez de Prado (2018).** [quote removed: 17 words] (lines 430-431). This is an experience claim, not a test.
- **Joubert (2022), JFDS 4(3): 31-44, "Meta-Labeling: Theory and Framework".** From the abstract only (journal page,
  `joubert_2022_jfds_landing.html`): [quote removed: 22 words] [unverified beyond the
  abstract; the full text is paywalled. A search snippet suggests the experiments use synthetic data, also
  unverified.]
- **Meyer, Joubert and Alfeus (2022), "Meta-Labeling Architecture"; Thumm, Barucca and Joubert (2023), "Ensemble
  Meta-Labeling"; Meyer, Barziy and Joubert (2023), "Calibration and Position Sizing".** Abstracts only. For example,
  [quote removed: 17 words] (`thumm_barucca_joubert_2023_ensemble_landing.html`). All are from the same group, which sells the
  mlfinlab library. That is not independent evidence.
- **Singh and Joubert, "Does Meta-Labeling Add to Signal Efficacy?" (Hudson and Thames PDF, about 2019).** E-mini
  tick data from 2011 to 2019 [unverified: the saved text gives only the out-of-sample table captions, 2018-2019]. Out of sample, for mean reversion, "The precision jumps from 0.17 to 0.20 and the
  accuracy from 17% to 63%". For trend following, "The precision increases from 0.48 to 0.54"
  (`singh_joubert_metalabeling_efficacy.txt`, lines 601-602 and 687-688). The authors also state: "we manually
  tuned a few parameters to ensure that we have sufficient data points" and "We used up-sampling to balance these
  classes" (lines 505-511). The out-of-sample window is about one year per strategy (Tables 1 and 2, 2018-2019). The
  text gives no trading costs, no significance test and no count of trials. A precision of 0.20 on a mean-reversion
  strategy whose payoff structure is not shown says nothing about net P&L.
- **Man and Chan (2020, arXiv 2005.12483).** 464 trades of one strategy from 2013 to 2019, with a test set from
  Jan 2018 to Oct 2019. Table 4 gives "Sharpe Ratio 0.360 0.743 0.829" for the original strategy, meta-labeling without feature selection, and with feature selection (`man_chan_2020_feature_selection_metalabeling.txt`, line 436; the running text at lines 372-374 is split across two columns). The spread over 100 random seeds measures
  model randomness, not sampling error. The test set holds on the order of 100 trades (my estimate: 464 trades over seven years with a 22-month test window), and no costs are stated.
- **Not found.** I found no independent, peer-reviewed, cost-inclusive out-of-sample evaluation of meta-labeling on
  futures, and none on passive execution. A search on 2026-10-21 for 2023-2024 independent evaluations returned
  theses, vendor pages and abstracts.

**Assessment.** Meta-labeling is a sound idea as an *architecture*: a fixed, simple primary rule plus a learned filter
keeps the side decision out of the search. Its published support is thin, comes mostly from the method's
promoters, and is measured in precision rather than net P&L. For passive orders, the selection effect in 3.3 must be
handled by simulating the whole policy.

---

##### 4. Sample uniqueness weights and the sequential bootstrap (AFML ch. 4)

###### 4.1 Idea

When labels overlap in time, two consecutive samples are largely the same observation. A model then sees the same
information many times and overweights it. Uniqueness measures how much of each label's span is shared with other
labels, and the weights give less influence to shared information. [quote removed: 22 words]" (a stray symbol between "one" and "common" is dropped) (`lopezdeprado_2018_10reasons_jpm.txt`, lines
452-453).

###### 4.2 Equations (lines 455-473 of the summary paper; garbled by pdftotext and restated here)

- Indicator 1_{t,i} = 1 if label i's span [t_{i,0}, t_{i,1}] includes return bar t.
- Concurrency c_t = sum_i 1_{t,i}, the number of labels using bar t.
- Uniqueness of label i at t: u_{t,i} = 1_{t,i} / c_t. The source: "The uniqueness of a label 𝑖 at time 𝑡 is
  𝑢𝑡,𝑖 = 1𝑡,𝑖 𝑐𝑡−1" (line 460).
- Average uniqueness: u_bar_i = (sum_t u_{t,i}) / (sum_t 1_{t,i}).
- Return-attribution weight: w~_i = | sum_{t = t_{i,0}}^{t_{i,1}} r_{t-1,t} / c_t |, normalised as
  w_i = w~_i I / sum_j w~_j, so the weights sum to the number of labels I.
- **Sequential bootstrap.** Draw samples one at a time. At each step, each candidate's probability is proportional
  to its average uniqueness given the samples already drawn. The source says this "can significantly increase the
  average uniqueness of samples" (lines 486-491).
- **A useful by-product (my addition).** n_eff = sum_i u_bar_i is a rough effective number of non-overlapping labels.
  It is the right order of magnitude for the "sample" in a power calculation.

###### 4.3 Data, and whether 4 months is enough

The method needs only label spans and bar returns, which come from section 2. It works with any schema.

###### 4.4 What it decides

Training weights, and the effective sample size.

###### 4.5 Worked example (computed; key `uniqueness_toy`)

Six bars with returns r = (+0.002, -0.001, +0.003, +0.001, -0.002, +0.004). Label A spans bars 1-3, B spans 2-4 and
C spans 5-6.
- Concurrency: c = (1, 2, 2, 1, 1, 1).
- u_bar_A = (1/1 + 1/2 + 1/2) / 3 = 0.667, u_bar_B = (1/2 + 1/2 + 1/1) / 3 = 0.667, u_bar_C = 1.
- w~_A = |0.002/1 - 0.001/2 + 0.003/2| = |0.002 - 0.0005 + 0.0015| = 0.003. w~_B = |-0.0005 + 0.0015 + 0.001| = 0.002.
  w~_C = |-0.002 + 0.004| = 0.002.
- Normalised to I = 3: w_A = 3(0.003)/0.007 = 1.286, w_B = w_C = 0.857. n_eff = 0.667 + 0.667 + 1 = 2.33 of 3 labels.

**Pilot scale (assumed rates, stated).** Suppose 2,000 posted orders a day over a 23-hour session, which is one every
41.4 s on average, with a 60-s markout label. The mean number of other labels covering a bar is H / spacing = 1.45,
so u_bar = E[1 / c_t] is about 0.53 for Poisson-like arrivals and 0.69 for evenly spaced orders; n_eff is then 0.5 to
0.7 of the label count before bursts, which push it lower. With bursts, where orders cluster at busy times, overlap is far higher. n_eff, not the raw
count, should feed the power calculation in section 12.

###### 4.6 Pilot use

This is a weighting choice, not a hypothesis. Pre-register one scheme (for example average-uniqueness weights times
|attributed return|). If two schemes are compared, that comparison adds 1 configuration to N. Report n_eff alongside
every test statistic.

###### 4.7 Compute

O(labels x span length). Seconds for 10^5 labels.

###### 4.8 Evidence

The only evidence I found is the method's own Monte Carlo claim (above). I found no independent study that shows
uniqueness weighting improves out-of-sample results. The statistical point behind it, that overlapping observations
overstate the sample size, is standard (the Newey-West and Hansen-Hodrick logic), and HAC standard errors address it
in inference.

**Assessment.** Use n_eff and HAC inference in any case. The weights themselves are optional, low cost, and count as
1 configuration if compared.

---

##### 5. Purged k-fold cross-validation with an embargo (AFML ch. 7)

###### 5.1 Idea

Ordinary k-fold cross-validation assumes independent rows. With overlapping labels and serially correlated features,
a training row next to a test row carries almost the same information, so the test score is inflated. The source
explains the leak: [quote removed: 33 words]
(`lopezdeprado_2018_10reasons_jpm.txt`, lines 496-499). The fix has two parts. *Purging* removes training rows
whose label spans overlap any test label span. The *embargo* also removes training rows that start shortly after a
test block.

###### 5.2 Equations

Test label j has span [t_{j,0}, t_{j,1}]. A training label i "overlaps" if any of the three conditions holds (lines
510-512):

    (1) t_{j,0} <= t_{i,0} <= t_{j,1};   (2) t_{j,0} <= t_{i,1} <= t_{j,1};   (3) t_{i,0} <= t_{j,0} <= t_{j,1} <= t_{i,1}.

Purging drops every such i. For the embargo of length h, the source says: [quote removed: 38 words] (lines 521-523). The embargo is needed only *after* a test block. Training rows
that end before the test begins "contain information that was available at the testing time" (lines 518-520).

**Bias bound (Li 2026, arXiv 2609.29530; a single-author preprint, not peer reviewed).** Define delta as the distance
from a test point to the nearest training point in its future, and beta_mix(delta) as the beta-mixing coefficient
(how fast dependence dies out with lag). Li proves that "under β-mixing the leakage bias at a test point is at most
2M βmix (δ)" (`arxiv_2609_29530_trinity_validation.txt`, line 23; M bounds the loss). Purging and embargo work by
increasing delta. In words: [quote removed: 27 words] (lines 27-29). The practical
rule given is: "All gaps/purges/embargoes should be denominated in H + cτ with c ≈ 2–3", where H is the label
horizon and tau the dependence scale (line 742).

###### 5.3 Data, and whether 4 months is enough

The method needs label spans and timestamps. With 4 months of one contract and k = 5 to 10 folds, each fold holds
1.7 to 3.4 weeks. That is enough for a 60-s label horizon. It is short against volatility clustering, which has long
memory, and it covers few regimes.

###### 5.4 What it decides

How the sample is split into training and test sets (the protocol). It estimates nothing.

###### 5.5 Worked example (assumed rates; key `purge_toy`)

2,000 events a day over 84 sessions gives T = 168,000 labels with a mean spacing of 41.4 s and H = 60 s.
- **Purge.** Each test-block boundary removes the training labels within 60 s of it, about 1.45 labels per boundary
  at the mean rate (60 / 41.4). That is negligible.
- **AFML embargo.** h = 0.01 T = 1,680 events, about 0.84 sessions. That is far more than the 60-s horizon needs, but
  roughly the scale of intraday volatility clustering.
- **Li's rule.** H + c tau with c = 2-3. If the autocorrelation of the losses (not of the raw returns) has a
  half-life tau of 30 minutes, the gap is about 60 s + 60-90 min.
- **Practical simplification for CME.** Make every fold a set of whole Globex sessions. Each session ends at the
  16:00 CT maintenance halt (an assumption about the session calendar to confirm in Part B). A 60-s label then never
  crosses a session boundary, so purging is automatic, and a 1-session embargo after each test block covers the
  slower dependence.

###### 5.6 Pilot use

This is a protocol, not a hypothesis. It adds 0 configurations if k, H and h are declared before any computation.
One pre-registerable *diagnostic* is worth running:
- **H-CV0 (leak test).** Train the frozen pipeline on a placebo target: the meta-label shifted by a random number of
  days, or the true features paired with labels from another session. Under the chosen purged scheme the
  out-of-sample IC or AUC must be within 2 standard errors of 0 (AUC 0.5). If it is not, the protocol leaks. Li's
  pure-noise experiment shows the size of the effect: Table rows "Shuffled 5-fold +0.318 ± 0.012", "Contiguous 5-fold +0.004 ± 0.012" and "Purged 5-fold (gap = H) +0.000 ± 0.012" (lines 719-722). This check adds 0 to N.

###### 5.7 Compute

Splitting is negligible. The cost is k model fits per configuration (section 3.7).

###### 5.8 Evidence

- **Theory and simulation support the mechanism.** Li (2026) shows on pure noise that shuffled k-fold produces a
  spurious IC of +0.32, while contiguous and purged folds do not. The same paper argues that under
  non-stationarity, "expanding walk-forward" is the honest choice when "expected live performance" is to be quoted
  (lines 750-751). That is the situation of a single final test.
- **AFML's own claim.** h ≈ 0.01T "often suffices to prevent all leakage". This is an experience claim (line 523).
- **Independent evidence.** The leak itself is well established (overlapping-observation inference). I found no
  study showing that purging *changes a trading decision* out of sample. It is a hygiene step, and its benefit is
  avoiding false positives.

**Assessment.** Use it for model selection inside the training period. Use a single forward hold-out (walk-forward
or a reserved block) for the one final test (V43).

---

##### 6. Combinatorial purged cross-validation, CPCV (AFML ch. 12)

###### 6.1 Idea

Walk-forward produces one backtest path, "which can be easily overfit" (line 539). CPCV splits the sample into N
contiguous groups. It tests on every combination of k groups and trains on the rest (purged and embargoed), then
stitches the test predictions into phi backtest paths. Each path covers the whole sample once. The result is a
*distribution* of Sharpe ratios rather than a single number: [quote removed: 27 words] (lines 605-606).

###### 6.2 Equations (lines 566-597, restated)

- N groups. Groups 1 to N-1 have size floor(T/N), and the last group takes the remainder.
- Number of train/test splits: C(N, k) = N! / (k! (N - k)!). The source writes it as C(N, N-k), which is the same
  number.
- Each split tests k groups, so k C(N, k) group-tests in all, spread evenly over the N groups. Each group is
  therefore tested phi times:

      phi[N, k] = (k / N) C(N, k) = C(N - 1, k - 1).

  The source gives the same formula, garbled by pdftotext over lines 583-590. The identity
  (k/N) C(N, k) = C(N-1, k-1) is the step that makes "each group tested phi times" exact.
- Path p (p = 1..phi) takes, for each group g, the prediction from the p-th split that tested g. Each path is a full
  out-of-sample sequence. The per-path Sharpe ratios SR_1..SR_phi give an empirical distribution.
- Training fraction per split: (N - k)/N. Larger k gives more paths but less training data.

###### 6.3 Data, and whether 4 months is enough

The same as section 5. With 84 sessions, N = 6 gives 14-session groups, and N = 12 gives 7-session groups. Paths
share their training data heavily, so the phi Sharpe ratios are strongly correlated and are *not* phi independent
samples.

###### 6.4 What it decides or estimates

It estimates the dispersion of a fixed configuration's out-of-sample performance across paths. It also supplies the
in-sample and out-of-sample matrix that PBO and CSCV and the deflated Sharpe ratio work need, which the program
already uses.

###### 6.5 Worked example (computed; key `cpcv`)

| N | k | splits C(N,k) | paths phi | train fraction |
|---|---|---|---|---|
| 6 | 2 | 15 | 5 | 0.667 |
| 10 | 2 | 45 | 9 | 0.800 |
| 10 | 3 | 120 | 36 | 0.700 |
| 12 | 2 | 66 | 11 | 0.833 |
| 16 | 4 | 1,820 | 455 | 0.750 |

Check for N = 6, k = 2: C(6,2) = 6 x 5 / 2 = 15 splits. Each group is in C(5,1) = 5 of them, so phi = 5. That matches
the source: "There are ( ) = 15" splits, and each group "forms part of 𝜑[6,2] = 5 testing sets" (lines 592-596; the binomial symbol is lost in pdftotext). The
script confirms that every group is tested exactly 5 times. Cost: 15 fits per configuration for N = 6, k = 2, and
1,820 for N = 16, k = 4.

###### 6.6 Pilot use

CPCV is a protocol for the *selection* stage. It adds 0 configurations, but its choice of (N, k) must be declared.
Two pre-registerable uses:
- **H-CV1 (stability).** For the single frozen configuration, report the fraction of CPCV paths with a net mean
  markout above 0. Report it as a descriptive diagnostic, not as the test.
- **Feed PBO.** If S configurations are compared (for example 2 meta-label thresholds x 3 barrier settings = 6),
  CPCV supplies the S x paths performance matrix for PBO, and the deflated Sharpe ratio uses N_total = 538 + S.

###### 6.7 Compute

Fits = configurations x C(N, k). For S = 6, N = 10 and k = 2 that is 270 LightGBM fits. At about 6 s each (10^6 rows,
measured), that is 27 minutes on the laptop. With N = 16 and k = 4 it is 10,920 fits, about 18 hours, which is
still feasible overnight. A cloud CPU box would cut this only linearly. GPU training of gradient-boosted trees on a
4 GB RTX 3050 is possible but not needed at this size.

###### 6.8 Evidence

- **Arian, Norouzi Mobarekeh and Seco (2024), *Knowledge-Based Systems*, DOI 10.1016/j.knosys.2024.112477.** A
  synthetic controlled comparison of out-of-sample methods. I could not retrieve the full text (Elsevier and SSRN are
  blocked from this machine, and OpenAlex lists no open-access copy). Its finding, as reported by a citing paper:
  [quote removed: 21 words] (`arxiv_2512_12924.txt`, lines
  182-184). [unverified: from a citing paper, not the full text]
- **Li (2026).** Places CPCV with purged k-fold: good for model comparison when stationarity is credible, but it
  cannot fix non-stationarity (line 745: "Stationarity credible, goal is model comparison/tuning → purged k-fold +
  embargo (or CPCV)").
- **Deep, Deep and Lamptey (2025, arXiv 2512.12924).** An honest walk-forward protocol with costs
  on 100 US equities over 34 test periods: "We report statistically insignificant aggregate results (p-value 0.34)"
  (lines 30-31). This shows that strict protocols tend to turn apparent edges into nulls. It does not compare against
  CPCV.
- **Not found.** I found no evidence that CPCV-selected strategies earn more *live* than walk-forward-selected ones.

**Assessment.** Use CPCV (or CSCV, which the program already runs) to *diagnose* overfitting across the configuration
set. Keep a single untouched forward block for the decisive test. The paths are correlated, so a "distribution of
Sharpe ratios" must not be read as independent replications.

---

##### 7. Wavelets: Haar and Daubechies filters, the MODWT, and multiresolution analysis (Gencay, Selcuk and Whitcher 2002; Percival and Walden 2000)

###### 7.1 Idea

A Fourier transform splits a series by frequency but loses *when* things happen. A wavelet transform splits it by
*scale* (roughly, period ranges such as 2-4 s, 4-8 s, 8-16 s, and so on) while keeping time location. The discrete
wavelet transform (DWT) does this with a pair of filters: a high-pass "wavelet" filter h, which takes differences of
local averages, and a low-pass "scaling" filter g, which takes local averages. Applying them repeatedly to the
smoothed output gives one set of coefficients per scale. The DWT downsamples by 2 at every level. The maximal overlap
DWT (MODWT) does not, so it keeps one coefficient per time point at every level. Percival's slides sum up the
difference: "unlike the DWT, MODWT is defined naturally for all samples sizes", and "MODWT-based MRA has details and
smooths that shift along with X" (`percival_2018_modwt_slides.txt`, lines 20-25). A *multiresolution analysis*
(MRA) writes the series as a sum of detail series D_j, one per scale, plus a smooth S_J.

###### 7.2 Equations

**Filters.** A wavelet filter {h_l}, l = 0..L-1, has even length L, sums to 0, has unit energy (sum h_l^2 = 1) and
is orthogonal to its even shifts. The scaling filter is its quadrature mirror, g_l = (-1)^{l+1} h_{L-1-l}.
- Haar (L = 2): h = (1/sqrt2, -1/sqrt2), g = (1/sqrt2, 1/sqrt2).
- Daubechies D(4) (L = 4): g = (1 + sqrt3, 3 + sqrt3, 3 - sqrt3, 1 - sqrt3) / (4 sqrt2), the extremal-phase filter.
  The "least asymmetric" LA(8) is the usual choice when coefficients must line up in time with events. (Standard
  values from Percival and Walden 2000; the book was not fetched, so [unverified against the book].)

**MODWT filters.** These are rescaled DWT filters: "h̃j,l = hj,l /2j/2 and g̃j,l = gj,l /2j/2" (Percival slides,
line 45), where h_{j,l} is the level-j equivalent filter of width "Lj = (2j − 1)(L − 1) + 1" (line 42). The
exponents read 2^{j/2} and 2^j, lost in pdftotext.

**Pyramid algorithm.** With V~_0 = X, for j = 1..J:

    W~_{j,t} = sum_{l=0}^{L-1} h~_l V~_{j-1, t - 2^{j-1} l mod N},   V~_{j,t} = sum_{l=0}^{L-1} g~_l V~_{j-1, t - 2^{j-1} l mod N},

with h~_l = h_l / sqrt2 and g~_l = g_l / sqrt2. This is from the slides (lines 484-485, garbled). The "mod N" makes
the filter circular, so the first L_j - 1 coefficients at level j wrap around to the end of the series. These are the
*boundary coefficients*. The slides note that the [quote removed: 17 words] (line 487).

**MRA and energy.** X = sum_{j=1}^{J0} D~_j + S~_{J0} (slides, line 163, garbled in the extraction). Energy is preserved:
||X||^2 = sum_j ||W~_j||^2 + ||V~_{J0}||^2 (slides, lines 372-376, garbled in the extraction), which gives a scale-by-scale analysis of the sample variance
(lines 377-384). D~_j is obtained by running the *inverse* pyramid on W~_j alone (all other levels set to 0). That
inverse step uses V~_{j-1,t} = sum_l h~_l W~_{j, t + 2^{j-1} l} + sum_l g~_l V~_{j, t + 2^{j-1} l} (lines 491-494).
Note the **plus** sign in the time index: the inverse looks *forward*.

**Scale and period.** Level j coefficients respond mainly to periods between 2^j and 2^{j+1} sampling intervals. On
1-second data, j = 1 covers 2-4 s, j = 3 covers 8-16 s, and j = 6 covers 64-128 s, matching the 1, 10 and 60 s
markout horizons.

**Causality (the key practical point; my derivation, confirmed numerically).** The forward coefficients W~_{j,t}
depend only on X_t, X_{t-1}, ..., X_{t-L_j+1}. Apart from the circular boundary they are *causal* and can be used as
real-time features. The MRA details D~_j and the smooth S~_J apply the forward filter and then the forward-looking
inverse. They are two-sided (zero-phase) filters of X, so D~_{j,t} depends on future values. Any feature built from an
MRA, or from denoising and reconstruction over the whole sample, leaks future data.

###### 7.3 Data, and whether 4 months is enough

Wavelets need a regularly sampled series. The choice is a clock (1-s mid, 1-s signed volume) or an event clock
(per-trade signs, per-book-update OFI). tbbo gives trades and BBO. mbp-10 adds depth-based series such as
imbalance. Four months of 1-s data (about 7.0 million points) supports J = 12 levels (2^12 s, about 68 min) with millions
of coefficients per level. That is ample for estimating wavelet variance and for features.

###### 7.4 What it estimates or decides

- The *wavelet variance* nu^2_j (energy per scale). It estimates how variance is spread across time scales, a
  scale-based spectrum.
- *Features*: causal W~_{j,t} at chosen levels.
- An MRA as a description of the series, for plots and explanation only.

###### 7.5 Worked example (computed; Haar MODWT, J = 2, circular; key `haar_modwt_x8`)

Take X = (4, 6, 10, 12, 8, 6, 5, 5). For Haar, h~ = (1/2, -1/2) and g~ = (1/2, 1/2).
- Level 1: W~_{1,t} = (X_t - X_{t-1})/2 and V~_{1,t} = (X_t + X_{t-1})/2, with X_{-1} = X_7 = 5 (circular).
  W~_1 = (-0.5, 1, 2, 1, -2, -1, -0.5, 0) and V~_1 = (4.5, 5, 8, 11, 10, 7, 5.5, 5).
  For example, W~_{1,0} = (4 - 5)/2 = -0.5 and W~_{1,2} = (10 - 6)/2 = 2.
- Level 2 (lag 2^{1} = 2): W~_{2,t} = (V~_{1,t} - V~_{1,t-2})/2, which gives
  W~_2 = (-0.5, 0, 1.75, 3, 1, -2, -2.25, -1). For example, W~_{2,2} = (8 - 4.5)/2 = 1.75. And
  V~_{2,t} = (V~_{1,t} + V~_{1,t-2})/2 = (5, 5, 6.25, 8, 9, 9, 7.75, 6).
- Energy: sum X^2 = 16 + 36 + 100 + 144 + 64 + 36 + 25 + 25 = 446, and ||W~_1||^2 + ||W~_2||^2 + ||V~_2||^2 = 446,
  as the identity requires.
- MRA: D~_1 = (-0.75, -0.5, 0.5, 1.5, -0.5, -0.25, -0.25, 0.25), D~_2 = (-1.3125, -0.5625, 1.4375, 2.0625, 0.5625,
  -0.6875, -0.6875, -0.8125) and S~_2 = (6.0625, 7.0625, 8.0625, 8.4375, 7.9375, 6.9375, 5.9375, 5.5625).
  D~_1 + D~_2 + S~_2 = X exactly (maximum error 0).
- **Leak test.** Change only the last value, X_7, from 5 to 9, and record which outputs change (key
  `haar_causality`). W~_1 changes at t = 7 and at t = 0 (circular wrap). W~_2 changes at 7 and at 0, 1, 2 (all wrap).
  So no coefficient *before* t = 7 changes except through the boundary. But D~_1 changes at t = 6 (and 0, 7), and
  S~_2 changes at t = 4, 5, 6 (and 0, 1, 2, 7). The MRA components at earlier times move when a *later* value
  changes. That is look-ahead.

###### 7.6 Pilot use: a testable hypothesis

- **H-W1 (scale of adverse selection).** Compute causal LA(8) MODWT coefficients of 1-s signed trade volume for
  j = 1..6. Discard the first L_j - 1 values of each day so that no wrap-around reaches across sessions. Their
  rolling energies over the last 5 minutes are added to the frozen fill-toxicity classifier (H-ML1). H0: no change in
  held-out log loss (statistic as in H-FD1).
- **Descriptive companion (not a test).** The wavelet variance of 1-s mid returns by scale tells whether the 1-s and
  10-s markouts are dominated by bid-ask bounce (energy concentrated at j = 1) or by information (energy at coarser
  scales).
- **Sample.** As for H-FD1.
- **Trial count.** 1 configuration per (filter, J, window) combination. Declare one: LA(8), J = 6, 5-minute window.
  Adding Haar makes 2.

###### 7.7 Compute

A Haar MODWT with J = 8 on 7.2 million points took 0.69 s (measured, numpy). It held 9 arrays of 7.2 million doubles,
0.52 GB (key `modwt_7.2M_J8_memory_GB`). LA(8) needs about 4 times the multiplications, a few seconds. With 4 months
in memory at J = 12 the arrays reach about 0.75 GB, which fits in 14 GB. Process day by day if needed. No GPU is
needed.

###### 7.8 Evidence

- **Hasumi and Kajita (2018), JCER Discussion Paper 148.** On the S&P 500: [quote removed: 19 words] and [quote removed: 17 words]
  (`hasumi_kajita_2018_wavelet_leakage.txt`, lines 35-40; the same sentences are on the landing page). Their Table 1
  (leaky, whole test set decomposed) shows a direction accuracy of 0.7302. Their Table 2 (sequential, causal
  decomposition) shows 0.4841 to 0.5238 (lines 214-216 and 348-353).
- **Gencay, Selcuk and Whitcher (2001), *Physica A* 289: 543-556.** A MODWT-based intraday seasonality filter for FX
  volatility (abstract only, Bilkent record): [quote removed: 28 words] (`bilkent_gsw2001_record.txt`). This is a descriptive volatility-modelling use, not a
  trading test. [Full text not retrieved.]
- **The book (Gencay, Selcuk and Whitcher 2002, Academic Press).** Not retrieved. [unverified]
- **Not found.** I found no cost-inclusive, out-of-sample evidence that wavelet features improve intraday futures
  trading at retail latency. The stock-prediction literature that reports large gains is the setting Hasumi and
  Kajita warn about. Search snippets also mention a 2024 multilevel wavelet-LSTM paper claiming to avoid leakage
  [unverified: snippet only].

**Assessment.** Wavelets are a useful *descriptive* tool for which time scales carry the markout variance, and they
give cheap causal multiscale features. Published forecasting gains are largely leakage. Only causal coefficients,
never MRA components, may enter a feature set.

---

##### 8. Wavelet denoising (Donoho and Johnstone shrinkage)

###### 8.1 Idea

Transform the noisy series. Shrink the small wavelet coefficients, which are mostly noise, toward 0. Keep the large
ones, which carry signal. Then invert the transform. Donoho's abstract describes shrinking all the empirical wavelet coefficients "of d towards 0 by an amount" sqrt(2 log n) sigma / sqrt(n). The square roots and sigma are lost in the extracted text, so the amount is restated (`donoho_1995_denoising_soft_threshold.txt`, lines 12-14).

###### 8.2 Equations

- Model: d_i = f(t_i) + sigma z_i, z_i i.i.d. N(0, 1) (abstract, lines 8-11).
- Soft threshold: eta_t(y) = sgn(y) (|y| - t)_+. Hard threshold: y 1(|y| > t). The source gives "t(y) =
  sgn(y)(jyj t)+" (line 83, garbled).
- Universal threshold: t_n = sigma sqrt(2 log n), on coefficients scaled to unit noise. The source states it at line 86, where the extraction garbles it, with a 1/sqrt(n) factor from its normalisation. sigma is usually
  estimated as the median absolute finest-level coefficient divided by 0.6745. That estimator is standard but I did
  not quote it from the fetched text, so it is [unverified].
- *Why sqrt(2 log n)*: for n i.i.d. N(0, 1) variables, P(max |z_i| <= sqrt(2 log n)) -> 1. A threshold at that level
  therefore kills pure noise with high probability. The source states this at line 383 (garbled in the extraction).

###### 8.3 Data, and whether 4 months is enough

The same as section 7. The causality problem is worse here: denoising a whole window and reading its last point is a
two-sided filter at every interior point.

###### 8.4 What it estimates

A smooth estimate f^ of the signal.

###### 8.5 Worked example (computed; key `soft_threshold_toy`)

Coefficients c = (0.1, -0.3, 2.5, 0.2, -0.05, -1.8, 0.4, 0.0), n = 8. The sorted absolute values are 0, 0.05, 0.1,
0.2, 0.3, 0.4, 1.8 and 2.5, so the median is (0.2 + 0.3)/2 = 0.25. sigma^ = 0.25 / 0.6745 = 0.3706, and
t = 0.3706 x sqrt(2 ln 8) = 0.3706 x 2.0393 = 0.756. Soft thresholding gives 2.5 -> 1.744 and -1.8 -> -1.044, and
sets every other coefficient to 0.

###### 8.6 Pilot use

I see no pre-registerable hypothesis that denoising adds to an order-book classifier, which can learn its own
filtering. If included, it is 1 configuration (one wavelet, one threshold rule, applied causally on a trailing
window, keeping only the last reconstructed point).

###### 8.7 Compute

Negligible: the same cost as one MODWT.

###### 8.8 Evidence

- The statistical optimality results (near-minimax risk, lines 163 and 413-414) are for estimating a smooth f from
  i.i.d. Gaussian noise. They are not about forecasting returns.
- A 2018 study of wavelet denoising before forecasting the M3 yearly series reportedly found no gain [unverified:
  search snippet only, not retrieved].
- Hasumi and Kajita (section 7.8) apply directly. Causal, sequential processing removed the apparent gain.

**Assessment.** Skip for the order-book program.

---

##### 9. Spectral methods: the periodogram

###### 9.1 Idea

Any stationary series can be written as a sum of sinusoids. The *spectrum* S(f) says how much variance sits at each
frequency f. The periodogram is the raw sample estimate of it. Its use here is to find and measure periodic
structure, such as a daily cycle in volatility or activity, and to see long memory (power rising toward f = 0).

###### 9.2 Equations

For x_0..x_{n-1} (demeaned), the Fourier frequencies are f_k = k/n cycles per sample, k = 0..floor(n/2), and

    X_k = sum_{t=0}^{n-1} x_t e^{-i 2 pi f_k t},   I(f_k) = |X_k|^2 / n.

- Parseval: sum_t x_t^2 = (1/n) sum_{k=0}^{n-1} |X_k|^2, so the periodogram ordinates partition the sample
  variance.
- For a stationary series, E I(f) -> S(f), but Var I(f) is approximately S(f)^2 and does not shrink with n. The raw
  periodogram is inconsistent, so it is smoothed or averaged. SciPy's Welch estimator [quote removed: 26 words] (`scipy_welch_docs.txt`). (The inconsistency and the chi-squared
  distribution with 2 degrees of freedom are standard results, cited from memory [unverified here].)
- For long memory (section 1), S(f) ~ C f^{-2d} near 0 (Hurvich handout, line 169). A regression of log I(f_k) on
  log f_k at low frequencies (the GPH method) estimates d. That is the time-series estimate of d, distinct from
  AFML's d*.

###### 9.3 Data, and whether 4 months is enough

The method needs a regularly sampled series, for example 1-minute absolute returns, 1-minute trade counts, or the
fill rate per minute of a simulated order. With 84 sessions of 1,380 one-minute bars (n = 115,920), the daily
frequency is resolved 84 times over. That is ample.

###### 9.4 What it estimates

S(f). In particular, the peaks at 1/day and its harmonics, and the slope near 0.

###### 9.5 Worked example

*By hand:* x = (1, 0, -1, 0, 1, 0, -1, 0), a cosine of period 4, with n = 8. At k = 2 (f = 2/8 = 1/4),
e^{-i 2 pi t/4} = (-i)^t, so X_2 = 1(1) + (-1)(-1) + 1(1) + (-1)(-1) = 4, and I(1/4) = 16/8 = 2. By symmetry
|X_6| = 4, and every other X_k = 0. Parseval check: (16 + 16)/8 = 4 = sum x_t^2. All the variance sits at period 4.

*Computed (key `periodogram_top3`):* the synthetic series has 60 days of 1,380 one-minute bars, an imposed daily
U-shape in volatility, random daily volatility levels and t(5) shocks. The three largest periodogram ordinates of the
demeaned absolute returns are at periods of 1,380 minutes (1 day), 27,600 minutes (20 days, from the random daily
volatility levels) and 690 minutes (half a day, the second harmonic). That is the pattern Andersen and Bollerslev
describe for real data (section 10).

###### 9.6 Pilot use

The periodogram is diagnostic. Before any test, compute the periodogram of the per-minute fill rate and the
per-minute mean 60-s markout to decide how many harmonics P the periodicity model in section 10 needs. It adds 0 to
N if P is fixed by a declared rule (for example, the smallest P whose residual periodogram shows no peak at 1/day and
its first 4 harmonics above the 99% chi-squared band).

###### 9.7 Compute

One FFT of 115,920 points takes milliseconds, and one of 7.2 million points under a second. No GPU is needed.

###### 9.8 Evidence

The periodogram is a standard estimator, and the question is what it is applied to. Its role in this field is
established by Andersen and Bollerslev's work (section 10). On their data, the daily periodicity dominates the
autocorrelation function of absolute returns: "the implementation of this idea is obscured by the strong intradaily
periodicity" (`andersen_bollerslev_1996_nber_w5752.txt`, lines 894-895).

---

##### 10. Intraday periodicity and seasonality (Andersen and Bollerslev 1997; the flexible Fourier form; the wavelet filter of Gencay et al. 2001)

###### 10.1 Idea

Intraday volatility, volume, spreads and fill rates follow a strong and repeatable daily shape. On CME equity
futures this includes the US cash open and close, the 08:30 ET releases, the Asian and European opens, and the
pre-halt lull. If this shape is not removed, it shows up as spurious "predictability": any feature correlated with
the time of day will appear to forecast fills and markouts. Andersen and Bollerslev model returns as a daily
volatility level times a deterministic intraday shape times noise, and estimate the shape with a smooth Fourier
series in the time of day.

###### 10.2 Equations

**Model.** Yan (2021) restates Andersen and Bollerslev (1997) as

    r_{t,n} = sigma_t s_n z_{t,n} / sqrt(N),

[quote removed: 33 words] (`arxiv_2111_02376_mcgarch.txt`, lines 572-574). The
shape is periodic, s_{n+jN} = s_n, and normalised so that sum_n s_n^2 / N = 1 (lines 574 and 593-594, garbled).

**Estimation (the flexible Fourier form).** Take logs of the squared standardised return:

    x_{t,n} = log( r_{t,n}^2 N / sigma_t^2 ) = log s_n^2 + log z_{t,n}^2,

and regress x on a smooth function of the time of day n/N:

    log s_n^2 ~= mu_0 + mu_1 (n/N) + mu_2 (n/N)^2 + sum_{p=1}^{P} [ gamma_p cos(2 pi p n / N) + delta_p sin(2 pi p n / N) ] + sum_k lambda_k I_k(t, n).

The I_k are dummies for announcement windows. Then s^_n = exp(f^_n / 2), renormalised so that the mean of
s^2 equals 1. This is the standard A&B (1997) appendix form as described in later literature. I did not fetch A&B
(1997) itself, so the exact normalising constants in their equation are [unverified]. What is verified: A&B used "a
flexible Fourier transform to estimate the intraday volatility periodicity component 𝑠𝑛" (Yan, lines 584-585). The R
package `highfrequency` implements it with cosine and sine counts P1 = P2 = 5 by default: [quote removed: 25 words] (`rdoc_highfrequency_spotvol.txt`).

**Robust variants.** Boudt, Croux and Laurent (2011) make the estimate robust to jumps (via the `highfrequency`
docs; not fetched).

**Wavelet alternative (Gencay, Selcuk and Whitcher 2001).** This uses the MODWT smooth or details to separate the
intraday cycle from lower frequencies. It is "simple to calculate, does not depend on a particular model selection
criterion" (abstract, `bilkent_gsw2001_record.txt`). Note: an MRA-based seasonal filter is two-sided (section 7.2).
It is fine for describing data, but not for real-time standardisation. Andersen and Bollerslev make the same point
about their own low-pass filter: [quote removed: 20 words] (NBER w5752, lines 900-901), whereas the flexible Fourier form
"procedures are directly applicable in a forecasting context" (line 899).

###### 10.3 Data, and whether 4 months is enough

The method needs a returns, activity or fill series per intraday bin, plus a daily volatility estimate sigma_t (for
example a GARCH or realised-volatility proxy from trailing days only). Four months gives about 84 observations per
bin, enough for a 2P + 3 parameter smooth curve (P = 4 gives 11 parameters against about 100,000 observations).
Announcement dummies need the release calendar and at least about 15 to 20 occurrences per announcement type in
the sample. For monthly releases, 4 months gives only 4, too few to estimate separately. That is a reason to extend
the sample to 12 months, or to group announcements.

###### 10.4 What it estimates

The deterministic intraday shape s_n, and from it standardised returns or activity.

###### 10.5 Worked example (computed; key `fff_fit`)

Synthetic: 60 days x 1,380 one-minute bars with true shape s_n^2 proportional to 1 + 0.8 cos(2 pi n/N) +
0.3 cos(4 pi n/N), random daily levels and t(5) shocks. A flexible Fourier regression with P = 2 (7 parameters) on
82,800 log squared standardised returns recovers s^ with a correlation of 0.996 to the true s and a largest absolute
error of 0.097, on a shape that ranges from about 0.3 to 1.5. *Arithmetic of the fit:* the regression has 1
intercept, 2 polynomial terms and 2 x 2 Fourier terms, so 7 columns. Exponentiating half the fitted value gives s^.
The log z^2 term has a non-zero mean (about -1.27 for Gaussian z), which the renormalisation absorbs.

###### 10.6 Pilot use: testable hypotheses

- **H-P1 (time-of-day structure in passive execution).** H0: the fill probability within 60 s of a 1-lot passive
  order at the best bid or offer does not depend on the time of day. Model: logit(P(fill)) = flexible Fourier form
  in time of day with P = 4, plus dummies for the 08:30 ET release minute and the cash open and close. Statistic:
  likelihood-ratio chi-squared with 2P + 2 + (number of dummies) degrees of freedom, using day-clustered or
  day-block bootstrap inference.
- **H-P2 (the same for net 60-s markouts of fills).** OLS with HAC standard errors and the same regressors, with an
  F (Wald) test on the time-of-day terms.
- **Sample.** 84 sessions give about 84 observations per minute-of-day bin. Detecting a fill-rate swing of 10
  percentage points between bins is easy with thousands of orders a day.
- **Trial count.** These are descriptive tests that *define the baseline*. They add 1 each to N if they are reported
  as findings. The rule that follows is more important: **any order-book ML model must beat a time-of-day-only
  baseline**, so that the model's apparent skill is not just the clock.

###### 10.7 Compute

One least-squares fit with 11 columns on about 10^5 to 10^7 rows takes seconds. No GPU is needed.

###### 10.8 Evidence

- **Andersen and Bollerslev (1997), *J. Empirical Finance* 4: 115-158.** [quote removed: 29 words] (abstract, Kellogg page, `kellogg_ab1997_landing.txt`, line 191). [Full text paywalled;
  abstract only.]
- **Andersen and Bollerslev (1996, NBER w5752).** On DM-dollar data, long-run dependence in volatility is visible only
  after the periodicity is handled (lines 600-616 and 892-902).
- **Yan (2021, arXiv 2111.02376).** The multiplicative component model (intraday shape times daily GARCH times
  intraday GARCH) builds on A&B. This is a volatility-forecasting use.
- **For trading.** Time-of-day effects in volatility and liquidity are among the most robust facts in market
  microstructure. As a source of *alpha* they are not an edge: everyone knows the clock. Their value to this program
  is as a control and as a stratifier, for example of the fill-probability model used in the Part B simulation.

**Assessment.** Use this as a required baseline and control. It is cheap and robust, and it is not a strategy.

---

##### 11. Compute summary: laptop versus a bigger machine

| Method | Work for 4 months of one contract | Laptop (20 CPUs, 14 GB, RTX 3050 4 GB) | Needs more? |
|---|---|---|---|
| FFD + ADF grid | 1 convolution per d, about 7.2M points | 0.55 s per d (measured) | No |
| Triple-barrier labels | 10^5 fills x about 10^3 updates | seconds (estimate) | No |
| Uniqueness weights | O(labels x span) | seconds (estimate) | No |
| Purged k-fold / CPCV | configurations x C(N,k) fits | 6 s per 10^6-row LightGBM fit (measured); 270 fits about 27 min; 10,920 fits about 18 h | Optional, overnight is fine |
| MODWT J = 8 to 12 | about N J multiplies | 0.69 s Haar J = 8 (measured); 0.5-0.75 GB RAM | No |
| Periodogram / FFF | 1 FFT; 1 least-squares fit | under 1 s / seconds | No |

**Cloud prices, fetched 2026-10-21 (per GPU-hour, on demand, before tax).** RunPod lists an RTX 4090 (24 GB) at
"$ 0.89 /hr", an A100 PCIe (80 GB) at "$ 1.79 /hr" and an H100 PCIe at "$ 2.89 /hr" (`runpod_pricing.txt`). Lambda
lists, for a 1x instance, an A100 SXM (40 GB) at "$1.99" and an H100 PCIe (80 GB) at "$3.29" per GPU per hour, plus
applicable sales tax (`lambda_pricing.txt`). (I read the RunPod figures from a flattened page by matching each price
to the GPU name that follows it. Check them on the live page before any spend.) None of the methods in this section
needs a GPU. An 18-hour overnight CPCV run on the laptop would cost about 18 x $0.89 = $16 on a rented 4090 pod. It
would only be faster if the trees were trained on the GPU, so renting is not worth it at this scale. GPU needs come
from the deep order-book models covered in other C2 sections, not from these methods.

---

##### 12. Candidate hypotheses and their cost in N

**Power rule used throughout (stated assumption).** For a one-sample mean test of the per-fill net outcome, at
two-sided alpha = 0.05 and 80% power, n = ((1.96 + 0.8416) sigma / delta)^2 *effective* observations (computed, key
`power_examples`):
- delta = 0.25 tick, sigma = 2 ticks: n = (2.8016 x 8)^2 = 503.
- delta = 0.25 tick, sigma = 4 ticks: n = 2,010.
- delta = 0.10 tick, sigma = 2 ticks: n = 3,140.
- With a Bonferroni-style z of 3.023 (alpha = 0.05/20, two-sided): n = ((3.023 + 0.8416) x 8)^2 = 956 for
  delta = 0.25 tick and sigma = 2 ticks.

The sigma values are placeholders. The pilot measures the real sd of 1/10/60-s markouts in ticks. "Effective" means
n_eff = sum of average uniqueness (section 4), or HAC-adjusted, not the raw count of overlapping fills.

| ID | Hypothesis (H1) | Statistic | Sample (effective) | Configurations added to N |
|---|---|---|---|---|
| H-FD1 | An FFD-transformed drifting input lowers held-out log loss of the frozen fill-toxicity model versus the integer-differenced input | mean per-fill log-loss difference, HAC t / day-block bootstrap | thousands of fills | 1 (d* by rule in-fold, tau fixed), or 1 per fixed d |
| H-TB1 | The mean net triple-barrier outcome of filled passive orders is > 0 in a declared subset (for example queue-ahead below median) | one-sided HAC t, day-clustered | >= 500 to 2,000 | 1 per (k_u, k_l, h); declared grid of 6 at most |
| H-ML1 | The meta-label filter raises mean net 60-s markout per *posted* order versus always-post, by policy simulation | difference in means, day-block bootstrap | >= 1,000 accepted fills per arm unpaired (about 500 paired) | 1 model x thresholds (2) = 2 |
| H-W1 | Causal MODWT scale energies of signed volume lower held-out log loss of the toxicity model | as H-FD1 | thousands of fills | 1 (LA(8), J = 6), 2 with Haar |
| H-P1 | Fill probability within 60 s depends on time of day (FFF P = 4 + event dummies) | LR chi-squared, day-clustered | all posted orders | 1 (descriptive) |
| H-P2 | Net 60-s markout of fills depends on time of day | Wald F with HAC | all fills | 1 (descriptive) |
| H-CV0 | The purged protocol shows no skill on a placebo target | IC/AUC within 2 se of null | as the main test | 0 (diagnostic) |
| H-CV1 | Share of CPCV paths with positive net mean markout | descriptive | as the main test | 0 (diagnostic) |
| (weights) | Uniqueness-weighted versus unweighted training | as H-FD1 | as H-FD1 | 0 if one scheme is declared, 1 if compared |
| (denoise) | Not proposed | n/a | n/a | 0 |

The minimal declared set (H-FD1 with the in-fold rule, H-TB1 with one setting, H-ML1 with 2 thresholds, H-W1 with
one filter, H-P1 and H-P2) adds 7 to N. The maximal grids listed add 18 (5 + 6 + 2 + 2 + 1 + 1, plus 1 for the weights
comparison). The lead decides which, if any, are pre-registered. This section only prices them.

---

##### 13. Verdicts for this program

| Method | Verdict | Reason |
|---|---|---|
| Fractional differencing (FFD, minimum d by ADF) | **maybe** | Cheap and causal, but its signature evidence (passes ADF, 0.995 correlation with the level) is reproduced on pure noise with the one-lag ADF the rule uses (section 1.5), and d* moves with the sample. At most one optional feature variant, counted in N. |
| Triple-barrier labels | **use** | The natural, honest target for a post-then-exit passive order. Its value is in definition, not prediction. Declare the barriers ex ante. |
| Meta-labeling | **use (as architecture), with caution** | A fixed simple primary rule plus a learned filter keeps the side decision out of the search. Published support is thin, comes from the method's promoters and is measured in precision. For passive orders, simulate the whole post/cancel policy (selection effect, section 3.3). |
| Sample uniqueness weights / sequential bootstrap | **maybe** | Always report n_eff and HAC inference. The weights themselves are optional, and I found no independent evidence. |
| Purged k-fold + embargo | **use** | Necessary hygiene for model selection with overlapping labels. Use session-aligned folds, with gaps of H + c tau. |
| CPCV | **use (diagnostic only)** | Supplies the path matrix for PBO/CSCV and DSR. Its paths are correlated, and it is not the final test. One forward hold-out decides (V43). |
| Wavelets (Haar/Daubechies, MODWT, MRA) | **maybe** | Good for describing which scales carry markout variance, and cheap causal features. MRA and full-sample decompositions leak (section 7.5), and published forecasting gains are largely leakage. |
| Wavelet denoising | **skip** | No forecasting benefit shown, two-sided by construction, and adds a configuration for nothing. |
| Periodogram | **use (diagnostic)** | Fixes the number of harmonics for the periodicity model, and shows long memory and the daily cycle. |
| Intraday periodicity (A&B flexible Fourier form) | **use (mandatory baseline)** | Every order-book model must beat a time-of-day-only baseline. It is also the stratifier for the fill model. Not an edge by itself. |

---

##### References

Full text fetched (file under `pages/C2_AFML/`):
1. Lopez de Prado, M. (2018). The 10 Reasons Most Machine Learning Funds Fail. *Journal of Portfolio Management*
   44(6). GARP copy: https://www.garp.org/hubfs/Whitepapers/a1Z1W0000054x6lUAA.pdf, `lopezdeprado_2018_10reasons_jpm.pdf`.
   It summarises AFML chapters 3, 4, 5, 7 and 12.
2. Lopez de Prado, M. (2017). The 7 Reasons Most Machine Learning Funds Fail (slides, SSRN 3031282, mirror).
   `lopezdeprado_2017_7reasons_slides.pdf` (background, not quoted).
3. mlfinpy documentation, "Fractionally Differentiated" (quotes AFML ch. 5).
   https://mlfinpy.readthedocs.io/en/latest/FractionalDifferentiated.html, `mlfinpy_fracdiff.html`.
4. Graves, T., Gramacy, R., Watkins, N., Franzke, C. (2014/2017). A brief history of long memory: Hurst, Mandelbrot
   and the road to ARFIMA. arXiv 1406.6018. `graves_etal_2014_long_memory_history.pdf`.
5. Hurvich, C. FARIMA handout, NYU Stern. `hurvich_farima_handout.pdf`.
6. Gajda, J., Walasek, R. (2020). Fractional differentiation and its use in machine learning. University of Warsaw
   WNE Working Paper 32/2020 (338). `wne_wp338.pdf`.
7. Slepaczuk, R., Bieganowski, B. [quote removed: 17 words] arXiv 2411.12753. `arxiv_2411_12753_sae_fracdiff_tbl.pdf`.
8. Stock Price Prediction Using Triple Barrier Labeling and Raw OHLCV Data: Evidence from Korean Markets (2025).
   arXiv 2504.02249. `arxiv_2504_02249_tbl_korea.pdf`.
9. Singh, A., Joubert, J. Does Meta-Labeling Add to Signal Efficacy? Hudson and Thames (about 2019).
   https://hudsonthames.org/wp-content/uploads/2022/04/Does-Meta-Labeling-Add-to-Signal-Efficacy.pdf,
   `singh_joubert_metalabeling_efficacy.pdf`.
10. Man, X., Chan, E. (2020). The best way to select features? arXiv 2005.12483. `man_chan_2020_feature_selection_metalabeling.pdf`.
11. Li, J. (2026). The Impossible Trinity of Time-Series Validation. arXiv 2609.29530 (preprint). `arxiv_2609_29530_trinity_validation.pdf`.
12. Deep, G., Deep, A., Lamptey, W. (2025). Interpretable Hypothesis-Driven Trading: A Rigorous Walk-Forward
    Validation Framework for Market Microstructure Signals. arXiv 2512.12924. `arxiv_2512_12924.pdf`.
13. Percival, D. B. (2018). MODWT lecture slides, UW STAT 530 (from Percival and Walden 2000, WMTSA).
    https://faculty.washington.edu/dbp/s530/PDFs/05-MODWT-for-printing-2018.pdf, `percival_2018_modwt_slides.pdf`.
14. Hasumi, R., Kajita, Y. (2018). Boundary problem and data leakage: A caveat for wavelet-based forecasting. JCER
    Discussion Paper 148. `hasumi_kajita_2018_wavelet_leakage.pdf`.
15. Donoho, D. L. (1995). De-noising by soft-thresholding. *IEEE Trans. Information Theory* 41(3), 613-627 (Stanford
    copy). `donoho_1995_denoising_soft_threshold.pdf`.
16. Andersen, T. G., Bollerslev, T. (1996). Heterogeneous Information Arrivals and Return Volatility Dynamics:
    Uncovering the Long-Run in High Frequency Returns. NBER WP 5752 (published *J. Finance* 1997).
    `andersen_bollerslev_1996_nber_w5752.pdf`.
17. Yan, X. (2021). Multiplicative Component GARCH Model of Intraday Volatility. arXiv 2111.02376. `arxiv_2111_02376_mcgarch.pdf`.
18. SciPy docs: `scipy.signal.periodogram`, `scipy.signal.welch`. `scipy_periodogram_docs.html`, `scipy_welch_docs.html`.
19. R package highfrequency, `spotvol` documentation (rdocumentation.org, v0.6.3). `rdoc_highfrequency_spotvol.html`.
20. RunPod GPU pricing page (fetched 2026-10-21). `runpod_pricing.html`. Lambda GPU cloud pricing page (fetched
    2026-10-21). `lambda_pricing.html`.

Abstract or record only (claims marked [unverified] beyond the abstract):
21. Joubert, J. F. (2022). Meta-Labeling: Theory and Framework. *J. Financial Data Science* 4(3): 31-44, DOI
    10.3905/jfds.2022.1.098. `joubert_2022_jfds_landing.html`.
22. Meyer, M., Joubert, J. F., Alfeus, M. (2022). Meta-Labeling Architecture. *JFDS* 4(4). `meyer_joubert_alfeus_2022_arch_landing.html`.
23. Thumm, D., Barucca, P., Joubert, J. F. (2023). Ensemble Meta-Labeling. *JFDS* 5(1). `thumm_barucca_joubert_2023_ensemble_landing.html`.
24. Meyer, M., Barziy, I., Joubert, J. F. (2023). Meta-Labeling: Calibration and Position Sizing. *JFDS* (via the repo
    README). `ht_metalabeling_repo_readme.md`.
25. Andersen, T. G., Bollerslev, T. (1997). Intraday periodicity and volatility persistence in financial markets.
    *J. Empirical Finance* 4(2-3): 115-158, DOI 10.1016/S0927-5398(97)00004-2. `kellogg_ab1997_landing.html`.
26. Gencay, R., Selcuk, F., Whitcher, B. (2001). Differentiating intraday seasonalities through wavelet multi-scaling.
    *Physica A* 289: 543-556. `bilkent_gsw2001_record.html`.
27. Arian, H. R., Norouzi Mobarekeh, D., Seco, L. A. [quote removed: 21 words]
    DOI 10.1016/j.knosys.2024.112477. Not retrieved. Its finding is cited via ref. 12.

Cited, not retrieved:
28. Hosking, J. R. M. (1981). Fractional differencing. *Biometrika* 68(1): 165-176, DOI 10.1093/biomet/68.1.165 (via
    refs. 4 and 5).
29. Lopez de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (via refs. 1 and 3).
30. [quote removed: 19 words] Academic Press.
31. Percival, D. B., Walden, A. T. (2000). *Wavelet Methods for Time Series Analysis*. Cambridge University Press
    (via ref. 13).
32. Donoho, D. L., Johnstone, I. M. (1994). Ideal spatial adaptation by wavelet shrinkage. *Biometrika* 81(3): 425-455.
33. [quote removed: 18 words] Empirical Finance* 18: 353-367 (via ref. 19).

---

##### Evidence table

| Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|
| FracDiff generalises returns to non-integer d | Lopez de Prado 2018 | [quote removed: 17 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 282-283) |
| Weights for 0<d<1 are negative after w0 | Lopez de Prado 2018 | [quote removed: 18 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 298-299) |
| E-mini example: d = 0.4 passes ADF, corr 0.995 | Lopez de Prado 2018 | [quote removed: 32 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 304-306) |
| Expanding window drifts; fixed width fixes it | mlfinpy docs (AFML ch. 5) | [quote removed: 28 words] | mlfinpy_fracdiff.txt (l. 66-67) |
| Minimum d chosen at the ADF crossing | mlfinpy docs | [quote removed: 16 words] | mlfinpy_fracdiff.txt (l. 123-124) |
| ARFIMA(0,d,0) is stationary with long memory for 0<d<1/2 | Graves et al. 2014 | [quote removed: 20 words] | graves_etal_2014_long_memory_history.txt (l. 1070-1071) |
| Not stationary for d >= 0.5 | Hurvich handout | "the ARIMA (0,d ,0) process will not be stationary if d ≥ .5." | hurvich_farima_handout.txt (l. 151) |
| ANN accuracy better with FFD inputs (indices) | Gajda and Walasek 2020 | [quote removed: 16 words] | wne_wp338.txt (abstract) |
| FFD study ignores slippage | Slepaczuk and Bieganowski 2024 | "research does not take into account slippage, which could potentially dimin-" | arxiv_2411_12753_sae_fracdiff_tbl.txt (l. 453) |
| Triple-barrier label definition | Lopez de Prado 2018 | [quote removed: 30 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 360-362) |
| Barriers optimised in a TBL study | Korean-stocks paper 2025 | "stocks from 2006 to 2024, we optimize the triple barrier labeling" | arxiv_2504_02249_tbl_korea.txt (l. 26) |
| Secondary model predicts primary accuracy | Lopez de Prado 2018 | [quote removed: 16 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 390-391) |
| Meta-labeling is an experience claim | Lopez de Prado 2018 | [quote removed: 17 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 430-431) |
| Joubert's framework uses a controlled experiment | Joubert 2022 (abstract) | [quote removed: 22 words] | joubert_2022_jfds_landing.html (citation_abstract) |
| Ensembles help with regimes (abstract) | Thumm, Barucca, Joubert 2023 | [quote removed: 21 words] | thumm_barucca_joubert_2023_ensemble_landing.html |
| E-mini meta-labeling, out-of-sample precision | Singh and Joubert | "The precision jumps from 0.17 to 0.20 and the accuracy from 17% to 63%." | singh_joubert_metalabeling_efficacy.txt (l. 601-602) |
| Parameters hand-tuned, classes up-sampled | Singh and Joubert | "we manually tuned a few pa- rameters to ensure that we have sufficient data points" (line-break hyphen as extracted) | singh_joubert_metalabeling_efficacy.txt (l. 506-507) |
| Meta-labeling Sharpe 0.36 to 0.74 (464 trades) | Man and Chan 2020 | "Sharpe Ratio 0.360 0.743 0.829" (Table 4: original, without and with feature selection) | man_chan_2020_feature_selection_metalabeling.txt (l. 436) |
| Uniqueness definition | Lopez de Prado 2018 | "The uniqueness of a label 𝑖 at time 𝑡 is 𝑢𝑡,𝑖 = 1𝑡,𝑖 𝑐𝑡−1 ." | lopezdeprado_2018_10reasons_jpm.txt (l. 460) |
| Sequential bootstrap raises uniqueness (Monte Carlo) | Lopez de Prado 2018 | "Monte Carlo experiments demonstrate that sequential bootstrapping can significantly increase the average uniqueness of samples" | lopezdeprado_2018_10reasons_jpm.txt (l. 489-491) |
| Embargo size rule | Lopez de Prado 2018 | [quote removed: 19 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 522-523) |
| Walk-forward single path overfits | Lopez de Prado 2018 | "First, a single scenario is tested (the historical path), which can be easily overfit" | lopezdeprado_2018_10reasons_jpm.txt (l. 538-539) |
| CPCV gives a distribution of Sharpe ratios | Lopez de Prado 2018 | [quote removed: 27 words] | lopezdeprado_2018_10reasons_jpm.txt (l. 605-606) |
| Leakage bias bound; purging pays in distance | Li 2026 | [quote removed: 27 words] | arxiv_2609_29530_trinity_validation.txt (l. 27-29) |
| Shuffled k-fold shows skill on noise | Li 2026 | [quote removed: 23 words] | arxiv_2609_29530_trinity_validation.txt (l. 29-31) |
| CPCV best in a synthetic comparison [unverified, citing paper] | Deep et al. 2025 citing Arian et al. 2024 | "finding that Combinatorial Purged Cross-Validation shows superiority in mitigating over-fitting risks" | arxiv_2512_12924.txt (l. 182-184) |
| A strict protocol yields a null | Deep et al. 2025 | "We report statistically insignificant aggregate results (p-value 0.34)" | arxiv_2512_12924.txt (l. 30) |
| MODWT works for any N and shifts with X | Percival 2018 | "unlike the DWT, MODWT is defined naturally for all samples sizes" | percival_2018_modwt_slides.txt (l. 20-21) |
| MODWT pyramid cost | Percival 2018 | [quote removed: 17 words] | percival_2018_modwt_slides.txt (l. 487-488) |
| Wavelet forecasting leaks; proper processing fails | Hasumi and Kajita 2018 | [quote removed: 20 words] | hasumi_kajita_2018_wavelet_leakage.txt (l. 38-39); jcer_boundary_leakage_landing.txt (l. 279) |
| MODWT seasonality filter (abstract) | Gencay, Selcuk, Whitcher 2001 | [quote removed: 28 words] | bilkent_gsw2001_record.txt |
| Soft-threshold shrinkage | Donoho 1995 | "(2) Apply the soft thresholding nonlinearity" (followed by the garbled formula for eta_t(y) = sgn(y)(|y| - t)_+) | donoho_1995_denoising_soft_threshold.txt (l. 83-85) |
| Welch averages periodograms | SciPy docs | [quote removed: 29 words] | scipy_welch_docs.txt |
| Periodicity obscures the volatility ACF | Andersen and Bollerslev 1996 | "the implementation of this idea is obscured by the strong intradaily periodicity" | andersen_bollerslev_1996_nber_w5752.txt (l. 894-895) |
| Two-sided filters are not forecast-usable | Andersen and Bollerslev 1996 | [quote removed: 20 words] | andersen_bollerslev_1996_nber_w5752.txt (l. 900-901) |
| Periodicity matters for high-frequency dynamics (abstract) | Andersen and Bollerslev 1997 | [quote removed: 29 words] | kellogg_ab1997_landing.txt (l. 191) |
| A&B multiplicative model | Yan 2021 | [quote removed: 21 words] | arxiv_2111_02376_mcgarch.txt (l. 572-573) |
| FFF implementation default P = 5 | highfrequency docs | [quote removed: 25 words] | rdoc_highfrequency_spotvol.txt |
| Cloud GPU price, RunPod | RunPod pricing | "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr" (flattened page text) | runpod_pricing.txt |
| Cloud GPU price, Lambda | Lambda pricing | "NVIDIA A100 SXM 40 GB 30 220 GiB 512 GiB SSD $1.99" | lambda_pricing.txt |

---

##### Gaps, failures and route log

- **Not retrieved (paywalled; no open copy found by OpenAlex or Crossref):** Hosking (1981), the AFML book,
  Andersen and Bollerslev (1997) full text, the Gencay-Selcuk-Whitcher 2002 book and 2001 paper, the Joubert (2022)
  and other JFDS full texts, and the Arian et al. (2024) full text. Claims about them rest on abstracts, citing papers
  or secondary full text, and are marked as such.
- **Blocked:** Springer and SpringerOpen PDFs of a 2025 *Financial Innovation* paper (crypto information-driven bars,
  triple-barrier labels and deep learning) returned a 3 KB stub on both routes. The paper is not used, and the file
  was deleted (noted in `log.tsv`). pm-research.com needed a cookie jar (curl with cookies), noted in the log.
  Wikipedia pages returned a stub (pointer only, not used). The Theseus thesis and the MDPI JRFM PDF returned HTML
  stubs. Not used.
- **Scrapling and Firecrawl:** not used. curl was enough for every page used, so no terms-of-use decision was needed.
- **WebSearch budget:** 19 of 60 calls used. No budget-exhausted notice was seen. Cost notices from a hook were
  informational and ignored, as the rules say.
- **Negative search results (not findings about the world, only about my search):** I found no independent,
  peer-reviewed, cost-inclusive out-of-sample evaluation of (a) AFML's FFD rule against plain returns at intraday
  frequency, (b) meta-labeling on futures or on passive execution, (c) uniqueness weighting, or (d) CPCV-selected
  versus walk-forward-selected strategies in live trading.
- **My own contributions, not from the literature, flagged where used:** the FFD weight-sum and unit-root
  decomposition (section 1.2), the random-walk FFD simulation and the instability of d* (section 1.5), the
  precision-P&L break-even (section 3.2), the passive-order selection effect (section 3.3), the MODWT causality
  demonstration (section 7.5), and the power numbers, whose sigma values are placeholders (section 12).
- **Resume check (2026-10-21 05:12 PDT, re-spawned after a usage cut):** the file was already complete through this log. On
  resume I checked every evidence-table quote against its saved file (40 of 40 found; one carries a pdftotext line
  hyphen, "pa- rameters", as in the file) and reran `C2_AFML_examples.py` under `uv run`: every computed value
  matched; only the two wall-clock timings moved (FFD 0.549 s to 0.507 s, Haar MODWT 0.689 s to 0.921 s), so the
  original JSON was kept. No new searches or fetches.

##### Corrections after review (Stage E.28, MathReviewer G6)

- MG6-01: section 1.5 now states the ADF uses one lagged difference (p = 1) [unverified: AFML book not fetched]; the mechanism sentence is replaced (the long negative moving average and Schwert 1989 over-rejection; borderline or absent with Schwert's lag rule); the assessment and the verdict-table reason now say "with a one-lag ADF". Verdict "maybe" unchanged.
- MG6-02: section 4.5 pilot scale now gives mean other labels covering a bar 1.45, u_bar about 0.53 (Poisson) to 0.69 (even spacing), n_eff 0.5 to 0.7 of the label count.
- MG6-03: H-ML1 sample changed to about 1,000 fills per arm unpaired or about 500 paired differences; the verdict-table cell matches.
- MG6-04: H-FD1 sample restated in log-loss units (placeholders delta 0.005, sigma 0.3 give about 28,000 fills); tick example assigned to H-TB1 and H-ML1. H-W1 "As for H-FD1" inherits this.
- MG6-05: 7.2 million corrected to about 7.0 million (6,955,200) in section 1.3 and section 8 (line 774 text); the timing mentions of 7.2 million (lines 212, 819, 961, 1083) are left because the timing runs did use 7.2 million points.
- MG6-06: "E-mini tick data from 2011 to 2019" marked [unverified].
- MG6-07: test-set size of about 100 trades labelled as my estimate with its basis.
- MG6-08: Li quote line citation changed from line 17 to line 23.
- MG6-10: evidence-table check count changed from 39 of 39 to 40 of 40.
- MG6-14: "as much memory as possible" now cites line 259 and drops the full stop inside the quote.


### 2.8 Machine learning on order-book data I: deep models

Source file: reports/stage_e28_briefs/C2_DeepLOB.md.

#### C2. Machine learning on order-book data, part 1: the deep models

Stage E.28 methods brief, deep-dive section C2. Worker: C2_DeepLOB (Opus 5.5). Written 2026-10-21 (PDT).
Pages: `reports/stage_e28_briefs/pages/C2_DeepLOB/` (log: `log.tsv`). Scripts and probe output:
`reports/stage_e28_briefs/work/C2_DeepLOB/`.

##### 0. Scope, sources and how to read this section

**What this covers.** DeepLOB (Zhang, Zohren and Roberts 2019), the FI-2010 benchmark, later CNN, RNN and
transformer models (TransLOB, DeepLOB-Seq2Seq and DeepLOB-Attention, HLOB, TLOB/MLPLOB, BiN-CTABL in passing,
deep models on market-by-order data), the benchmark and reproducibility studies (LOBCAST; Briola, Turiel and
Aste 2020; Briola, Bartolucci and Aste 2024 "microstructural guide"; Lucchese, Pakkanen and Veraart 2024), the
futures results that exist (CME Eurodollar, CME E-mini S&P 500, Eurex Bund), label design against costs,
post-publication decay, the gap between accuracy and net profit, retail latency, and training compute on this
laptop versus a cloud GPU.

**Sources.** 20 papers fetched as full-text PDFs (arXiv), two cloud price pages and three Databento
documentation pages, all saved raw with sha256 in `log.tsv`. Quotes below are copied from the pdftotext output
(`*.raw.txt` next to each PDF); line breaks inside a quote are joined and hyphenation left as printed. One source
could not be fetched (Kolm, Turiel and Westray 2023, a paywall); everything taken from it is marked
[unverified]. Seven WebSearch calls of the 60 budget were used.

**Measured, not guessed, compute numbers.** Section 10 reports a probe I ran on this laptop's RTX 3050 with
synthetic random tensors (no market data): parameter counts, peak GPU memory, training throughput and
single-sample inference latency for DeepLOB (paper version and the common PyTorch version) and a TransLOB-like
model. Script: `work/C2_DeepLOB/C2_gpu_probe.py`; output: `work/C2_DeepLOB/C2_gpu_probe.out` (run 02:29:58 to
02:30:21 PDT, nice 10, 4 CPU threads, 14 MiB GPU memory in use before launch).

**The cost yardstick used throughout (MES, one contract).** One MES tick is 0.25 index points, worth $1.25.
The program's cost model (`sim/costs.py`, repo-internal, flagged there for reconfirmation) uses a $1.22
round-turn commission and fees on TopstepX, which is 1.22 / 1.25 = **0.976 ticks per round trip**. At an index
level of 4,700 one tick is 0.25 / 4,700 = 0.532 basis points (bp); at 5,000 it is 0.500 bp. So any label
threshold, forecast or markout below about 1 tick per round trip cannot pay fees even before the spread and
adverse selection. A round trip that crosses the spread on both legs (when the spread is 1 tick) pays a further
1 tick relative to the mid-price, so about 1.98 ticks in total. One passive and one aggressive leg is,
relative to mid, the fee only (0.976 ticks) plus whatever adverse selection the passive fill suffers; that
adverse selection is exactly what the Part B pilot's markouts measure.

**Notation used in every section.** p_a^(i)(t), v_a^(i)(t): price and size at ask level i at event t;
p_b^(i)(t), v_b^(i)(t): the same on the bid; level 1 is the best quote. Mid-price p_t = (p_a^(1)(t) +
p_b^(1)(t)) / 2. k: horizon, counted in book events unless stated. A "label" is the class the model is trained
to predict: up (+1), stationary (0), down (-1).

##### 1. DeepLOB (Zhang, Zohren and Roberts 2019)

Source: [quote removed: 23 words] arXiv 1808.03668v6. File `deeplob_zhang2019.pdf`.

###### 1.1 Core idea in plain words

Take the last 100 snapshots of the top 10 levels of the book (price and size on each side, 40 numbers per
snapshot), treat that 100 x 40 array like a one-channel image, and let a neural network learn its own
"features" instead of hand-built ones such as order-flow imbalance. Convolution layers first merge price and
size at each level, then merge bid and ask (which gives something like a micro-price at every level), then
merge all 10 levels. An "Inception" block looks at several time-window lengths at once. A small recurrent layer
(LSTM, 64 units) then reads the 100 time steps in order and outputs three probabilities: the mid-price goes up,
stays, or goes down over the next k events.

Verbatim (abstract): [quote removed: 25 words] And on the first layer: [quote removed: 20 words]

###### 1.2 Equations, every term explained

**Input.** One sample is X = [x_1, ..., x_100]^T in R^(100 x 40), with x_t = [p_a^(i)(t), v_a^(i)(t),
p_b^(i)(t), v_b^(i)(t)] for i = 1..10 (paper, Section IV.B). Time runs over book events, not seconds: in the
LSE data "∆k,k+1 is on average 0.192 seconds", so 100 events cover about 19 s on average.

**Normalisation.** Each feature is z-scored with [quote removed: 32 words]". In symbols, for
feature j on day d: z_j(t) = (x_j(t) - mu_j(d-5..d-1)) / sigma_j(d-5..d-1). Using only past days avoids a
look-ahead in the scaling.

**Mid-price** (paper eq. 1): p_t = (p_a(t) + p_b(t)) / 2, where p_a(t), p_b(t) are the best ask and best bid.

**Smoothed label** (paper eqs. 2 to 4). With k the horizon in events:

- m_-(t) = mean of the past mid-prices p_t, p_(t-1), ..., p_(t-k) (paper eq. 2 prints (1/k) times a sum over
  i = 0..k, which has k + 1 terms; TLOB (Berti and Kasneci 2025, their eq. 6) writes the same quantity with the
  consistent 1/(k + 1). I use 1/(k + 1).)
- m_+(t) = (1/k) times the sum over i = 1..k of p_(t+i), the mean of the next k mid-prices.
- Eq. 3 (used by FI-2010): l_t = (m_+(t) - p_t) / p_t, smoothing the future only.
- Eq. 4 (used by DeepLOB on its LSE data): l_t = (m_+(t) - m_-(t)) / m_-(t), smoothing past and future.
- Class: up (+1) if l_t > alpha, down (-1) if l_t < -alpha, stationary (0) otherwise; alpha is a threshold on
  the percentage change.

Verbatim: [quote removed: 25 words] On why eq. 4: the eq. 3 labels "[quote removed: 29 words]

Assumption hidden in eq. 4: the label at t uses m_-(t), a backward average that includes p_t and the k
previous mids. The label is therefore "[quote removed: 18 words]", not "will the price I can trade at rise". A trade entered at t is priced against p_t (or the touch), not
against m_-(t), so the label can be "up" even when the next k mids are all below the current mid (if the past
k were lower still). Section 6 returns to this.

**Micro-price, the intuition for the second conv layer.** The paper motivates the bid/ask merge with the
micro-price p_micro = I p_a^(1) + (1 - I) p_b^(1), with I = v_b^(1) / (v_a^(1) + v_b^(1)) (the extracted PDF
text of this equation is garbled; this is the standard form the paper describes): [quote removed: 22 words] A
convolution with learned weights generalises this fixed weighting to all 10 levels.

**Layers.** Conv(1x2, 16 filters, stride 1x2) then two Conv(4x1, 16); Conv(1x2, 16, stride 1x2) then two
Conv(4x1, 16); Conv(1x10, 16) then two Conv(4x1, 16); Inception module with three branches (1x1 then 3x1, 1x1
then 5x1, 3x1 max-pool then 1x1, 32 filters each, concatenated to 96 channels); LSTM with 64 units; dense
softmax over 3 classes. Activation Leaky-ReLU with slope 0.01. Each convolution output is
y = LeakyReLU(W * x + b), W the learned kernel, * the discrete convolution, b a bias.

**Loss and training.** Categorical cross-entropy L = -(1/N) sum_n sum_c y_(n,c) log q_(n,c), where y_(n,c) is
1 if sample n has class c and q_(n,c) is the softmax output. Adam with learning rate 0.01 and epsilon 1, batch
32, early stopping when validation accuracy does not improve for 20 epochs ("about 100 epochs for the FI-2010
dataset and 40 epochs for the LSE dataset"), Keras/TensorFlow on one Tesla P100.

**Parameter count, derived.** For a convolution with kernel h x w, c_in inputs and c_out filters the count is
(h w c_in + 1) c_out; an LSTM with input size d and H units has 4 (H (d + H) + H) parameters in Keras. Block 1:
(2*1+1)*16 + 2*(4*16+1)*16 = 48 + 2080 = 2,128. Block 2: (2*16+1)*16 + 2080 = 2,608. Block 3: (10*16+1)*16 +
2080 = 4,656. Inception: 2*(16+1)*32 + (3*32+1)*32 + (5*32+1)*32 + (16+1)*32 = 9,888. LSTM: 4*(64*(96+64)+64)
= 41,216. Dense: 64*3+3 = 195. Total 60,691, matching the paper's "about 60,000 parameters". My PyTorch build
counts 60,947 because PyTorch's LSTM carries a second bias vector (+256). The LSTM is 68% of the model.

###### 1.3 Data it needs; is one CME contract for 4 to 12 months enough?

DeepLOB needs exactly what Databento's mbp-10 schema provides: the top 10 price levels with sizes, updated at
every book event. Databento: [quote removed: 40 words] (`databento_schema_mbp-10.html`). tbbo does not suffice:
[quote removed: 18 words]
(top of book only, sampled only at trades). mbo is a superset (mbp-10 can be built from it).

Scale of the original: the LSE set [quote removed: 23 words] over five stocks, with [quote removed: 22 words] One MES contract for 4 months is roughly
80 trading days, so about 1/15 of the stock-days DeepLOB used, and from a single instrument. Smaller studies
did train on less: LOBCAST used 6 training days per stock, HLOB 40 training days per stock-year, the Bund-futures
benchmark one month (Section 5). So 4 months is enough to fit the model (it has only 60k parameters and millions
of event samples), but not enough to show the result is stable across regimes: the test window would be one
or two months of one contract. 12 months allows a 6/3/3 split like the paper's. The binding constraint is
independence, not sample count: successive samples share 99 of 100 input rows and overlapping label windows, so
the effective sample size is closer to the number of non-overlapping horizons than to the number of events.

###### 1.4 What it estimates or decides

It estimates the three class probabilities P(up), P(stationary), P(down) for the smoothed mid-price change over
the next k events. It does not estimate the size of the move, the fill probability of a passive order, or
any cost. The paper's trading rule turns the argmax class into a position (Section 1.6).

###### 1.5 Worked example: the label on toy MES mids

Toy numbers (not data). k = 5. Past mids p_(t-5)..p_t = 4700.000, 4700.125, 4700.125, 4700.250, 4700.250,
4700.375 (mids move in half-tick steps of 0.125). Next mids p_(t+1)..p_(t+5) = 4700.375, 4700.500, 4700.625,
4700.625, 4700.750.

- m_-(t) = 28201.125 / 6 = 4700.1875. m_+(t) = 23502.875 / 5 = 4700.575.
- Eq. 3: l_t = (4700.575 - 4700.375) / 4700.375 = 4.255e-5 = 0.43 bp.
- Eq. 4: l_t = (4700.575 - 4700.1875) / 4700.1875 = 8.244e-5 = 0.82 bp. (This uses the 1/(k+1) definition adopted
  in Section 1.2. The script's second line uses i = 0..k-1 (five mids) and prints 0.745 bp; its "m- printed"
  line, 5640.225, is the paper's literal 1/k over k+1 terms and is not a price. The class labels are the same
  under both.)
- With alpha = 0.25e-4 (0.25 bp, LLOY's k = 20 value in Zhang and Zohren 2021, Table 11) both give "up". With
  alpha = 1e-4 (1 bp) both give "stationary". With FI-2010's 0.002 (20 bp) both give "stationary".
- In ticks: the mean of the next five mids is 0.2 points = 0.8 ticks above the current mid. Even a perfect
  "up" call here is worth at most 0.8 ticks gross mid-to-mid, below the 0.976-tick round-trip fee alone.

Script: `work/C2_DeepLOB/C2_worked_examples.py` (output `C2_worked_examples.out`).

###### 1.6 Published results, and what the trading test assumed

FI-2010, "Setup 2" (7 training days, 3 test days): accuracy 84.47% and F1 83.40% at k = 10; F1 72.82% and
80.35% at k = 20 and 50 (`deeplob_zhang2019.txt`, Table II). LSE, five stocks, 3-month test: accuracy
70.17%, 63.93%, 61.52% at k = 20, 50, 100 (F1 70.15, 63.49, 60.65). Transfer to five stocks not used in
training (GLEN, HSBC, CNA, BP, ITV): accuracy 68.62, 63.44, 61.46. These are three-class numbers with roughly
balanced classes, so chance is about 33%.

The trading simulation used no costs and mid-price fills, by design: "we assume trading takes place at
mid-price2 and compare gross profits before fees". Rule: on a +1 signal buy one share at t + 5, hold until -1
appears; flat overnight. The authors argue mid-mid is equivalent to "enter the trade passively, while we exit
it aggressively, crossing the spread", and that "[quote removed: 27 words]". That
argument assumes the passive entry is filled at the touch with no adverse selection, which is the very thing a
passive-fill markout measures.

###### 1.7 Turning the pilot into a pre-registerable hypothesis

The pilot measures, for a 1-lot passive order on one contract: fill rate, time in queue, and markouts at 1, 10
and 60 s (markout = signed mid-price change after the fill, in ticks, positive when the fill was good).

**H-C2-DeepLOB-1 (adverse-selection filter).** "[quote removed: 25 words]" Procedure: train on the first ~60% of days (time-ordered), validate on the next ~20%, test once on
the last ~20%, with a purge of one label horizon plus an embargo between blocks. At test time, for every
pilot-style passive fill, record the model's P(price moves against the resting side) at placement. Test
statistic: difference in mean 10 s markout (ticks) between the lowest and highest terciles of that probability,
with a day-clustered or Newey-West standard error; pass if t > 3.0 (the program's bar) and the low-risk tercile's
mean markout exceeds the 0.976-tick fee. Sample: with markout standard deviation sigma and a target difference
delta, n per group ~ 2 (z_alpha + z_beta)^2 sigma^2 / delta^2 with z_alpha = 3.0, z_beta = 0.84: sigma = 2
ticks, delta = 0.5 tick needs 473 fills per tercile (1,419 total); delta = 0.25 tick needs 1,890 per tercile;
multiply by a design effect of about 3 for clustering within days (assumption, to be replaced by the pilot's
measured intra-day correlation). The pilot's own markout sigma at 10 s is the number that sets this.
Trial count: one architecture, one label (the 10 s markout sign of a hypothetical passive fill), one horizon =
+1 to N if pre-registered as the single primary; the 1 s and 60 s variants add +2 if tested. Any search over
alpha, k, look-back length, learning rate or seeds that picks a winner adds each tried configuration to N.

###### 1.8 Compute

60,947 parameters (PyTorch). On the RTX 3050: 4,602 samples/s at batch 32 (94 MiB peak GPU memory) and 5,247
samples/s at batch 256 (577 MiB); 844 samples/s on 4 CPU threads; single-sample inference 0.87 ms median on GPU
and 1.24 ms on CPU (Section 10). It fits the 4 GB card with a wide margin.

###### 1.9 Evidence at retail scale and latency

- The original trading test is gross of costs and fills at mid (quoted above); it is not evidence of net
  profit.
- Independent reproduction: LOBCAST measured DeepLOB at F1 71.4 ± 5.3 on FI-2010 against a claimed 78.9 ± 4.4,
  and 59.5 on its 2021 and 2022 NASDAQ sets (Section 4.1).
- In the Bund futures benchmark DeepLOB reached balanced accuracy 0.54 (Section 5.3).
- No study found tests DeepLOB's signal with a tens-of-milliseconds order delay, real fees and passive-fill
  adverse selection on a futures contract (searched; null).

##### 2. The FI-2010 benchmark and its problems

Source: [quote removed: 30 words]
arXiv 1705.03233. File `fi2010_ntakaris2018.pdf`.

###### 2.1 What it is, in plain words

The first public limit-order-book dataset: five Finnish stocks (Kesko, Outokumpu, Sampo, Rautaruukki,
Wärtsilä) on NASDAQ Nordic Helsinki for ten trading days, 1 to 14 June 2010, already normalised and labelled.
Verbatim: [quote removed: 27 words] Each row summarises a block of 10 events: "[quote removed: 18 words]", described by a 144-dimensional feature vector (the first 40 are the raw 10-level book).

###### 2.2 The label equation

FI-2010 eq. 8 (as printed in the paper): l_i^(j) = ((1/k) sum_(j=i+1..i+k) m_j - m_i) / m_i, where m_i is the
current mid-price and the m_j are the next k mid-prices, k in {1, 2, 3, 5, 10} representation steps (each is 10
events, so 10 to 100 events). Threshold [quote removed: 40 words] This is DeepLOB's eq. 3 with alpha = 0.002.

Worked conversion: 0.002 = 20 bp. On MES at 4,700 that is 0.002 x 4,700 = 9.4 points = 37.6 ticks; at 5,000 it
is 40 ticks. A 20 bp move in 10 to 100 events is rare on a liquid index future, so the same threshold on MES
would label almost everything "stationary". The threshold is not a cost-aware choice; LOBCAST: [quote removed: 40 words]

###### 2.3 Its problems (each sourced)

1. **Prices cannot be recovered, so no cost-inclusive backtest is possible on it.** "[quote removed: 25 words]" LOBCAST: [quote removed: 26 words] Consequence: a 2026 student-journal paper (Makinde, Bristol BILT
   Student Research Journal, arXiv 2601.02310, file `tkan_alphadecay2026.pdf`) reports "a 132.48% return
   compared to the -82.76% DeepLOB drawdown under 1.0 bps transaction costs" on FI-2010; given (1), returns in
   basis points on normalised FI-2010 prices are not interpretable as money, and I treat that result as not
   evidence either way.
2. **Tiny and old.** Ten days, five illiquid-by-today's-standard stocks, 2010. DeepLOB: "[quote removed: 26 words]" and [quote removed: 16 words]
3. **Unstable labels and class balance that changes with the horizon.** LOBCAST: "the labelling method employed
   is found to be prone to instability" and [quote removed: 33 words] So accuracy at different
   horizons is measured against different base rates.
4. **Downsampled.** DeepLOB: [quote removed: 27 words]
5. **Horizon naming (corrected after review, MG5-01).** DeepLOB's Table II (Setup 2) reports k = 10, 20, 50
   (F1 83.40, 72.82, 80.35) and Table I (Setup 1) reports k = 10, 50, 100 (F1 77.66, 74.96, 76.58); TransLOB's
   Tables 3 to 6 cite the Setup 2 rows at k = 10, 20, 50 consistently ("DeepLOB [41] 74.85 74.06 74.85 72.82"
   under "Table 4: Prediction horizon k = 20"). FI-2010 ships five label columns (k = 1, 2, 3, 5, 10
   representation steps, 10 to 100 events), so a paper's "k = 100" means the fifth column.
6. **Results do not transfer.** LOBCAST: models' "performance significantly drops when applied to unseen
   LOBSTER market data" (Section 4.1).

###### 2.4 Items 3 to 8 for FI-2010 as a "method"

FI-2010 is a dataset, not a model, so most of the per-method items do not apply. Data: none of it is CME, and it
cannot be replaced by one Databento contract; the useful lesson is the protocol (day-based anchored forward
splits). Hypothesis for the pilot: none; FI-2010 results should carry zero weight in pre-registration, and
nothing in this program should be tuned on it. Compute: trivial (394,337 rows). Evidence at retail scale: none
possible (problem 1). Verdict in Section 12: skip.

##### 3. Later CNN, RNN and transformer models

Each subsection gives the eight items in order: (1) idea, (2) equations, (3) data, (4) what it estimates,
(5) worked example, (6) pilot hypothesis and trial count, (7) compute, (8) evidence. Sections 5 to 10 hold the
cross-cutting evidence; here each item points there when it is shared.

###### 3.1 TransLOB (Wallbridge 2020)

Source: Wallbridge, J. (2020), "Transformers for limit order books", arXiv 2003.00130. File
`translob_wallbridge2020.pdf`.

1. **Idea.** Replace DeepLOB's convolution-plus-LSTM with causal (past-only) dilated convolutions that build
   features, followed by masked self-attention, which lets each time step look back at every earlier step and
   weight the relevant ones. Verbatim: [quote removed: 23 words]
2. **Equations.** Dilated causal convolution with kernel size 2 and dilation d (the paper: "[quote removed: 21 words] y_t = ReLU(W_0 x_t + W_1 x_(t-d) + b), where x_t is the 40-vector (first layer) or 14-vector
   (later layers) at step t, W_0 and W_1 are 14 x 40 (or 14 x 14) weight matrices and b a bias; stacking
   d = 1, 2, 4, 8, 16 gives each output a view of the last 1 + 1 + 2 + 4 + 8 + 16 = 32 steps. Then layer
   normalisation and a one-dimensional time encoding, giving X in R^(100 x 15). For each head a = 1..C (C = 3):
   Q_a = X W_a^Q, K_a = X W_a^K, V_a = X W_a^V (W in R^(d x d/C), d = 15), and the paper's masked scaled
   dot-product attention head_a = Softmax(Mask(Q_a K_a^T / sqrt(d))) V_a, where [quote removed: 28 words] MultiHead(X) = [head_1, ..., head_C] W^O with W^O in R^(d x d);
   then a residual connection and layer normalisation; [quote removed: 17 words] a feed-forward layer of 64 and a softmax over
   three classes. Softmax(z)_j = exp(z_j) / sum_i exp(z_i) turns each row of scores into weights that sum to 1.
3. **Data.** Same 100 x 40 input as DeepLOB; mbp-10 suffices. Tested only on FI-2010 (7 training, 3 test days).
4. **Estimates.** Three-class probabilities for the FI-2010 label at k in {10, 20, 50, 100}.
5. **Worked example (receptive field, why it matters for MES).** With dilations 1..16 the convolution stack
   sees 32 events, and attention extends that to all 100. If MES book events arrive every 0.05 s (an assumed
   rate for illustration; the pilot will measure it), 100 events are 5 s of history; at 0.2 s (DeepLOB's LSE
   average) they are 20 s. The model's history window in seconds therefore changes with market activity unless
   the input is resampled on a clock.
6. **Pilot hypothesis.** Same form as H-C2-DeepLOB-1 with TransLOB as the classifier; if run alongside DeepLOB
   it adds +1 configuration per horizon to N. There is no reason in the evidence to pre-register it ahead of
   DeepLOB (item 8).
7. **Compute.** LOBCAST counts 1.1 x 10^5 parameters and 2.40 ms inference (its Table 1). My TransLOB-like
   approximation (101,940 parameters) trains at 5,598 samples/s at batch 32 (43 MiB) and 7,725 at batch 256
   (214 MiB) on the RTX 3050; single-sample inference 1.27 ms GPU, 0.65 ms CPU (Section 10). Original training:
   "one K80 GPU on google colab", 150 epochs.
8. **Evidence.** Claimed FI-2010 F1 91.61% at k = 100 (Table 6). LOBCAST could not reproduce it: F1 59.4 ± 2.6
   against a claimed 87.3 ± 4.0 (robustness rank 9 of 15) and [quote removed: 18 words] on NASDAQ 2021 and 2022 it scored
   57.7 and 50.4. No cost-inclusive or futures result.

###### 3.2 DeepLOB-Seq2Seq and DeepLOB-Attention (Zhang and Zohren 2021)

Source: [quote removed: 24 words] 2105.10430. File
`zhang_zohren_multihorizon2021.pdf`.

1. **Idea.** Keep DeepLOB as the encoder, but instead of one prediction emit a path of predictions for several
   horizons in sequence, each step conditioned on the previous one (an encoder-decoder, as in machine
   translation). Verbatim: "we adopt encoder-decoder models with sequence-to-sequence and Attention mechanisms
   to generate a forecasting path."
2. **Equations** (paper eqs. 4 to 7). Encoder h_t = f(h_(t-1), x_t), f a recurrent cell, h_t its hidden state.
   Context vector for decoder step t: c_t = sum_(i=1..T) alpha_(t,i) h_i with attention weights
   alpha_(t,i) = exp(e(h'_(t-1), h_i)) / sum_(j=1..T) exp(e(h'_(t-1), h_j)), where h'_(t-1) is the decoder's
   previous hidden state and e is a score, one of h_i^T h'_(t-1) ("dot"), h_i^T W_a h'_(t-1) ("general") or a
   form with tanh(W_a [h_i ; h'_(t-1)]) ("concatenate"). Decoder h'_t = f(h'_(t-1), y_(t-1), c_t) and
   P(y_t | y_(t-1), ..., y_1, c_t) = g(h'_t, c_t), g a softmax. Seq2Seq is the special case where c_t is only
   the last encoder state. Labels as DeepLOB eq. 4, with alpha chosen per stock and horizon "to have a balanced
   training set"; their Table 11 lists alpha from 0.10 to 3.05 (units 10^-4, that is 0.10 to 3.05 bp).
3. **Data.** FI-2010 and the LSE year (same as DeepLOB). mbp-10 suffices.
4. **Estimates.** Class probabilities at several horizons from one network.
5. **Worked example (their thresholds in MES ticks).** alpha of 0.10 to 3.05 bp is 0.19 to 5.73 MES ticks at
   4,700 (1 tick = 0.532 bp); for the five main stocks at k = 20 (0.10 to 0.40 bp) it is 0.19 to 0.75 ticks.
   The "up" class at short horizons is therefore defined by moves smaller than one MES tick round-trip fee.
6. **Pilot hypothesis.** Multi-horizon output maps naturally onto the pilot's three markout horizons: one
   network predicts the sign of the 1, 10 and 60 s markouts jointly. H-C2-Attn-1: "the attention model's
   predicted adverse-move probability at placement ranks fills by 10 s markout" (as H-C2-DeepLOB-1). If the
   three horizons are tested it is 3 configurations; pre-registering 10 s as primary and the others as
   descriptive keeps it at +1 confirmatory.
7. **Compute.** Their Table 10 (one NVIDIA GeForce RTX 2080): DeepLOB 96 s per epoch, 105,347 parameters (a different implementation from the 60k paper model; see 10.1);
   "DeepLOB-Seq 215" s and DeepLOB-Attention 270 s per epoch, 177,699 parameters; "The model training lasts for
   200 epochs". So about 2.8 times DeepLOB's cost per epoch. On the RTX 3050 the recurrent decoder is the
   slow part; I did not probe it.
8. **Evidence.** On the LSE test set the gain over plain DeepLOB is small or nil: F1 at k = 20 is 68.40
   (DeepLOB) against 67.76 (Seq2Seq) and 68.09 (Attention); at k = 100, 61.10 against 61.95 and 62.46. LOBCAST
   reproduced DEEPLOBATT at 67.3 ± 9.0 on FI-2010 (claimed 78.8 ± 3.1), 60.1 and 58.9 on NASDAQ 2021 and 2022.
   No costs, no futures.

###### 3.3 HLOB (Briola, Bartolucci and Aste 2024)

Source: Briola, A., Bartolucci, S. and Aste, T. (2024), "HLOB: Information Persistence and Structure in Limit
Order Books", arXiv 2405.18938v3. File `hlob_briola2024.pdf`.

1. **Idea.** Instead of assuming that neighbouring book levels interact (as DeepLOB's 1 x 2 convolutions do),
   first measure which volume levels share information (pairwise mutual information on the training days),
   keep only the strongest dependencies as a sparse planar graph (the Triangulated Maximally Filtered Graph,
   TMFG), and build convolutions over the graph's tetrahedra, triangles and edges ("Homological Convolutional
   Neural Networks"), followed by an LSTM.
2. **Equations.** Mutual information between two binned volume series X and Y: MI(X, Y) = sum_x sum_y
   p(x, y) log(p(x, y) / (p(x) p(y))), with p the empirical bin frequencies (standard definition; the paper bins
   volumes: "we categorize volumes into equally spaced bins"). It is zero when X and Y are independent. The
   averaged 2L x 2L MI matrix (L = 10 levels, volumes only: "[quote removed: 16 words]") is the similarity matrix for TMFG, a greedy construction that adds the vertex
   with the largest summed similarity into a triangular face, so that the graph stays planar and contains
   tetrahedra (4-cliques). The paper motivates the graph as minimising the Kullback-Leibler divergence between
   the true density f(L) and the graph-structured approximation f~(L | G); D_KL(f || f~) = E_f[log f - log f~],
   so minimising it over G means maximising E_f[log f~(L | G)], the expected log-likelihood (equivalently the
   cross-entropy -E_f[log f~]). Labels (from the companion "microstructural guide"): mid-price change over
   H in {10, 50, 100} book updates compared with one tick theta (Section 4.2).
3. **Data.** 15 NASDAQ stocks via LOBSTER, 2017 to 2019; per year "40 days for training, 5 days for validation,
   and 10 consecutive days for testing", and [quote removed: 16 words] (validation days interleaved with training days, which makes early
   stopping slightly optimistic). For MES, mbp-10 gives the 20 volume series it needs.
4. **Estimates.** Up/stable/down probabilities of the next-H-update mid change, at a one-tick threshold.
5. **Worked example (mutual information of two binned series).** Two binary bins with joint table p(0,0) = 0.4,
   p(0,1) = 0.1, p(1,0) = 0.1, p(1,1) = 0.4 (marginals 0.5 each): MI = 2 x 0.4 log(0.4/0.25) + 2 x 0.1
   log(0.1/0.25) = 0.8 x 0.470 + 0.2 x (-0.916) = 0.376 - 0.183 = 0.193 nats. An independent pair (all cells
   0.25) gives 0. HLOB keeps the edges with the largest such values.
6. **Pilot hypothesis.** HLOB's own finding is that structure and predictability are strongest for large-tick
   instruments (average spread close to one tick), which is what MES is. H-C2-HLOB-1 would be the same
   adverse-selection test as H-C2-DeepLOB-1 with HLOB as the classifier (+1 to N per horizon). Its extra
   researcher degrees of freedom (number of volume bins, which training days build the MI matrix) must be fixed
   before seeing test data or counted.
7. **Compute.** The layers the paper lists are small (for example [quote removed: 16 words] TMFG build is a one-off O(n^2) step on
   a 20 x 20 matrix. The companion study's 135 experiments took "a cumulative GPU runtime of 959 hours, 16
   minutes and 27 seconds" on a university cluster (about 7.1 GPU-hours per experiment).
8. **Evidence.** Mixed even in-sample by the authors' own account: at the longest horizon "For small-tick
   stocks, HLOB is the best-performing model in 1/6 scenarios"; "For large-tick stocks, it is the
   best-performing model in 4/6 cases"; average F1 0.32 (small-tick) and 0.52 (large-tick), average MCC 0.05
   and 0.30, average pT 0.05 for small-tick stocks (pT is the probability of a correct complete transaction,
   Section 4.3). The conclusion concedes that "[quote removed: 22 words]". No costs, no
   futures.

###### 3.4 TLOB and MLPLOB (Berti and Kasneci 2025), and BiN-CTABL

Source: Berti, L. and Kasneci, G. (2025), [quote removed: 17 words] arXiv 2502.15757v3. File `tlob_berti2025.pdf`.

1. **Idea.** A transformer that alternates attention across time (which past snapshots matter) and across
   features (which book levels matter), plus a plain MLP baseline (MLPLOB) that, surprisingly, already beats
   the earlier deep models. Verbatim: [quote removed: 22 words]
2. **Equations.** Label (their eqs. 6 and 7): w_-(t, h, k) = (1/(k + 1)) sum_(i=0..k) p_(t-i) (backward
   average), w_+(t, h, k) the forward average over the horizon h, l(t, h, k) = (w_+ - w_-) / w_-, [quote removed: 23 words] Their key move: set theta to
   the average spread as a fraction of mid [quote removed: 18 words] MLPLOB block (their eq. 9): Z = sigma(LayerNorm(
   sigma(U W_3) W_4 + U)), with U the block input, W_3 and W_4 weight matrices, sigma a nonlinearity, and the
   "+ U" a skip connection.
3. **Data.** FI-2010; TSLA and INTC from LOBSTER for January 2015 ("20 order book files for each stock",
   [quote removed: 20 words] 12 days of Binance BTCUSDT perpetual in January 2023.
4. **Estimates.** Three-class trend probabilities at h in {10, 20, 50, 100} (FI-2010) or {50, 100, 200}.
5. **Worked example (spread threshold on MES).** If MES's average spread is 1 tick (an assumption the pilot
   will check), theta = 1 tick / mid = 0.532 bp at 4,700. A label "up" then means the forward mean mid exceeds
   the backward mean by more than one tick, the minimum that could cover a crossed spread, but still not the
   0.976-tick fee on top. A cost-aware MES threshold would be about 2 ticks (1.98) for a taker-taker round trip.
6. **Pilot hypothesis.** H-C2-TLOB-1: "[quote removed: 43 words]".
   Statistic: mean net mid change after 'up' minus after 'down' calls, HAC t > 3.0. +1 to N per (model,
   horizon); MLPLOB should be the default because it is simpler and was at least as good.
7. **Compute.** Their Table 2 prints "MLPLOB TLOB 6.3 · 107 1 · 107 4.79 2.24" (parameters, then inference
   ms; the column pairing in the extracted text is ambiguous, but both are of order 10^7 parameters, about 150 to
   1,000 times the paper's DeepLOB). "All the experiments were carried out using an RTX 3090." A 10^7-parameter model at batch 32
   would still fit 4 GB (weights plus Adam state are about 16 bytes per parameter, so 0.16 GB at 10^7), but
   training would be correspondingly slower; not probed.
8. **Evidence.** With the cost-aware threshold, performance collapses toward chance: "Table 8: F1-score on
   Tesla with θ set to the average spread" shows TLOB at 41.39, 36.48 and 30.82 for h = 50, 100, 200 (three
   classes; 33% is chance), and for Intel the method could not be applied because it "would result in 99.99% of
   trends classified as stationary". Their decay evidence is one day against one day: "[quote removed: 20 words]" (F1 66.87 against
   60.19). They concede: "the proposed methodologies are not sufficiently mature for practical deployment in
   live trading environments".

**BiN-CTABL** (Tran et al. 2021, bilinear network with temporal attention and bilinear input normalisation):
not fetched separately; known here only through LOBCAST, where it was the best and most robust model:
F1 82.6 ± 7.0 on FI-2010 (claimed 80.1), "the strongest robustness score of 99.7", but on NASDAQ data "BINCTABL
experiences an average decrease of approximately 19.6% in F1-Score across all horizons" (61.2 and 59.2 on 2021
and 2022). It has 1.1 x 10^4 parameters and 0.71 ms inference (LOBCAST Table 1). Lesson: the most robust model
is one of the smallest.

###### 3.5 Deep learning on market-by-order data (Zhang, Lim and Zohren 2021)

Source: Zhang, Z., Lim, B. and Zohren, S. (2021), "Deep Learning for Market by Order Data", arXiv 2102.08811
(Applied Mathematical Finance). File `mbo_zhang2021.pdf`.

1. **Idea.** Feed the model the raw order messages (add, modify, cancel, with side, price and size, keyed by
   order ID) instead of the aggregated book. Verbatim: [quote removed: 20 words]
2. **Equations.** Each message is preprocessed into features including Action in {-1, 0, [quote removed: 23 words]
   Side, Price, Size, and "[quote removed: 19 words]"; prices are normalised to their level relative to the book so instruments can be
   pooled. Sequence models (LSTM, attention as in Section 3.2) map the last T messages to the DeepLOB-style
   label.
3. **Data.** [quote removed: 18 words] For MES this needs Databento's mbo schema: [quote removed: 29 words] mbp-10 is not enough.
4. **Estimates.** Same three-class label.
5. **Worked example (what the numbers say).** At k = 20: LOB-DeepLOB F1 68.40; MBO-LSTM 61.75;
   Ensemble-MBO-LOB 69.02. The MBO-only model is about 6.6 F1 points worse, and the ensemble adds
   69.02 - 68.40 = 0.62 points. At k = 100: 61.10 against 54.79 and 61.82 (+0.72).
6. **Pilot hypothesis.** The useful link is not the classifier but the data: mbo gives each order's queue
   position, which is what a passive-fill simulation needs. If Part B buys mbo, H-C2-MBO-1: "queue position at
   placement (from mbo) predicts the 10 s markout of filled passive orders" is a cheaper, interpretable test
   than any deep model (+1 to N). A deep MBO model would add +1 per horizon.
7. **Compute.** Sequence models of the same size class as DeepLOB-Attention; mbo files are larger than mbp-10
   (every order event at every level). Not probed.
8. **Evidence.** LSE equities only, no costs, no futures. The gain from MBO is under one F1 point.

##### 4. Benchmark and reproducibility studies (the evaluation methods)

These are methods for judging the models above. The eight items are adapted: "what it estimates" is what the
evaluation measures, and the pilot item is how to adopt the evaluation in a pre-registration.

###### 4.1 LOBCAST (Prata, Masi, Berti and others 2024)

Source: Prata, M. et al. (2024), "LOB-Based Deep Learning Models for Stock Price Trend Prediction: A Benchmark
Study", Artificial Intelligence Review; arXiv 2308.01915v2. File `lobcast_prata2024.pdf`. Code:
github.com/matteoprata/LOBCAST.

1. **Idea.** Re-run 15 published models under one pipeline, five seeds each, on FI-2010 (robustness: do the
   claims reproduce?) and on fresh NASDAQ data (generalisability: do they transfer?). Verbatim: [quote removed: 25 words]
2. **Equations.** Robustness and generalisability score: "a value ≤ 100 that is computed as 100 − (|A| + S)",
   where A is the average, over the declared horizons and five seeds, of (claimed F1 minus measured F1), on
   FI-2010 for robustness and on LOB-2021/2022 for generalisability, and S the standard deviation of those
   differences. Labels as
   FI-2010 (Section 2.2). F1 for a class c = 2 precision_c recall_c / (precision_c + recall_c), averaged over
   classes (macro F1), which is insensitive to the large "stationary" class in the way accuracy is not.
3. **Data.** FI-2010; LOB-2021 (2021-07-01 to 2021-07-15) and LOB-2022 (2022-02-01 to 2022-02-15), six NASDAQ
   stocks from LOBSTER, sampled every 10 events, "6-2-2 days split", z-scored.
4. **Measures.** Reproducibility and transfer of F1; a gross-of-costs backtest.
5. **Worked example (DeepLOB's scores).** Claimed 78.9 ± 4.4; measured 71.4 ± 5.3 on FI-2010, robustness 87.6
   (so |A| + S = 12.4); 59.5 ± 3.0 on LOB-2021 (generalisability 73.7: |78.9 - 59.5| = 19.4, plus S of about
   6.9 across seeds and horizons, gives 100 - 26.3 = 73.7; S here is the paper's own spread term, not the
   ± printed beside the mean); 59.5 ± 2.9 on LOB-2022 (74.7).
6. **Pilot adoption.** Adopt LOBCAST's discipline in any pre-registration: several seeds reported as a
   distribution, no hyperparameter search on the test window, and the "claimed versus measured" comparison
   replaced by "validation versus one-shot test". The trial count must include every seed and setting that could
   have been selected; if results are averaged over a fixed pre-declared set of seeds, the seeds are one
   configuration.
7. **Compute.** [quote removed: 41 words]
8. **Evidence.** (a) [quote removed: 24 words] (b) On NASDAQ data F1 is "ranging 48-61%".
   (c) Their backtest assumed "no transaction fees", fills "at the next open price", one share; [quote removed: 23 words] that is, profit tracked the stock's drift, not the model. They also note inference "in the order
   of milliseconds, potentially unsuitable for HFT applications" for DeepLOB (1.31 ms), TransLOB (2.40 ms) and
   DeepLOB-Attention (1.73 ms).

###### 4.2 Briola, Turiel and Aste (2020): an MLP is as good

Source: Briola, A., Turiel, J. and Aste, T. (2020), "Deep Learning modeling of Limit Order Book: a comparative
perspective", arXiv 2007.07319v3. File `briola_turiel_aste2020_comparative.pdf`.

1. **Idea.** Compare random, logistic regression, MLP, LSTM, attention-LSTM and CNN-LSTM on one dataset, one
   label and one feature set. Verbatim: "We observe that the Multilayer Perceptron performs comparably to or
   better than state-of-the-art CNN-LSTM architectures".
2. **Equations.** Targets are quantile classes of the H-step log return (q_-1, q_0, q_+1) at H in {10, 50,
   100} events; metrics include balanced accuracy and the Matthews correlation coefficient (MCC, defined in
   4.3).
3. **Data.** "[quote removed: 24 words]"; INTC "is representative of a large
   tick stock". About four months of one large-tick instrument: the same shape as the Part B purchase.
4. **Measures.** Whether depth (CNN, LSTM) adds anything over a feed-forward network on the same inputs.
5. **Worked example.** Not needed; the result is an ordering ("the MLP outperforms the CNN-LSTM throughout
   metrics and horizons (or performs analogously)").
6. **Pilot adoption.** Any deep model in a pre-registration should be tested against a pre-declared MLP and
   logistic regression on the same inputs; the deep model counts as useful only if it beats them on the test
   window. Each baseline is +1 to N.
7. **Compute.** Small. Not reported in a form I could extract.
8. **Evidence.** Negative for architecture complexity. The same finding recurs: TLOB's MLPLOB (Section 3.4),
   and a 2025 BTC/USDT study where "simpler models can match and even exceed the performance of more complex
   networks" (Wang 2025, arXiv 2506.05764, file `crypto_inputs2025.pdf`; caveat: one trading day of data,
   "a single trading day, 2025-01-30, sampled at 100ms intervals", and it smooths features with Kalman and
   Savitzky-Golay filters, the latter normally a centred window that would use future values unless applied
   causally, which the paper does not state).

###### 4.3 Briola, Bartolucci and Aste (2024): "Deep limit order book forecasting: a microstructural guide"

Source: Briola, A., Bartolucci, S. and Aste, T. (2024), "Deep Limit Order Book Forecasting: A Microstructural
Guide", arXiv 2403.09267v4 (published in Quantitative Finance, 2025, DOI 10.1080/14697688.2025.2522911 per a
search result for the LSE repository record; [unverified] from the search snippet, not fetched). File
`briola_microstructural_guide2024.pdf`. Code: LOBFrame (github.com/FinancialComputingUCL/LOBFrame).

1. **Idea.** Train DeepLOB on 15 NASDAQ stocks over three years and show that (a) predictability depends on
   tick size and liquidity, and (b) accuracy-type metrics overstate usefulness; propose a transaction-level
   metric. Verbatim: [quote removed: 28 words]
2. **Equations.**
   - Label (paper eq. 2): Down if (m_(tau+Delta tau) - m_tau) <= -theta; Stable if -theta < (m_(tau+Delta tau)
     - m_tau) < +theta; Up if >= +theta, "where θ is the tick size and mτ is the mid-price at time τ", and
     [quote removed: 19 words] Unlike DeepLOB, no smoothing and no percentage: a raw mid-price difference against one tick.
   - Tick-size classes: [quote removed: 24 words] with ⟨σ⟩ the average bid-ask spread.
   - Transaction metric (paper eq. 3): pT = CT / (PT + TT - CT), where PT is the number of potential
     transactions (open-then-close sequences in the true labels), TT the number executed on the predicted
     labels, and CT those that match in both. It is the size of the intersection over the size of the union
     (a Jaccard index) of true and predicted round trips.
   - MCC for K classes (Gorodkin's form): MCC = (c s - sum_k p_k t_k) / sqrt((s^2 - sum_k p_k^2)(s^2 - sum_k
     t_k^2)), with s the number of samples, c the number correctly classified, t_k the true count and p_k the
     predicted count of class k; 0 for random guessing, 1 for perfect (standard definition; the paper: "a value
     of 0 indicates a random prediction").
3. **Data.** LOBSTER, 15 stocks, 2017 to 2019, 10 levels; DeepLOB with AdamW, "a learning rate equal to 6 ×
   10−5", batch 32, up to 100 epochs with patience 15.
4. **Measures.** MCC and pT by stock class and horizon.
5. **Worked example (pT).** Suppose the true labels contain 100 round trips (PT = 100), the model triggers 100
   (TT = 100) and 10 of them coincide (CT = 10). pT = 10 / (100 + 100 - 10) = 10/190 = 0.053. The paper's
   large-tick average at H10 is "0.10", and [quote removed: 19 words] So about one in ten predicted-or-true round trips is caught
   correctly, even where predictability is best.
6. **Pilot adoption.** Pre-register a transaction-level primary metric, not F1 or accuracy: for example "[quote removed: 27 words]". MES is a large-tick contract by this definition if its average
   spread is under 1.5 ticks (the pilot measures this), which is where the paper finds the most structure. One
   primary metric is +0 configurations by itself; it fixes how the +1 per model is judged.
7. **Compute.** "[quote removed: 23 words]" on GTX 1080 Ti to V100 GPUs: about 7.1 GPU-hours per DeepLOB experiment (one
   stock, one year, one horizon).
8. **Evidence.** MCC for large-tick stocks at H10 "is 0.29 (18 units higher than the one characterizing
   small-tick" stocks), small-tick 0.11; at H50 small-tick 0.04; pT averages of 0.06 to 0.12 at H10 (large-tick 0.10). The paper refuses to
   backtest: [quote removed: 20 words] because it would require "(ii) being always executed; (iii) having a zero
   market-impact; (iv) having zero transaction costs". And: [quote removed: 20 words]

###### 4.4 Lucchese, Pakkanen and Veraart (2024): predictability exists, is short, and is tested properly

Source: Lucchese, L., Pakkanen, M. S. and Veraart, A. E. D. (2024), "The short-term predictability of returns
in order book markets: a deep learning perspective", International Journal of Forecasting; arXiv 2211.13777v3.
File `lucchese2024_predictability.pdf`.

1. **Idea.** Test whether DeepLOB-type models beat an "unpredictive benchmark" using model confidence sets
   (Hansen, Lunde and Nason 2011) rather than raw accuracy, over many horizons and stocks, and introduce a
   "volume representation" of the book (sizes on a fixed grid of ticks around the mid, with zeros for empty
   ticks) that is more robust than the level-by-level layout. Verbatim: [quote removed: 17 words]
2. **Equations.** Mid-price on the tick grid: R_(t,t+h) = m_(t+h) - m_t in {..., -theta, -theta/2, 0,
   theta/2, theta, ...} (their notation uses the tick size). Smoothed target: m_(t+h)^(k) = (1/(2k + 1))
   sum_(i=-k..k) m_(t+h+i), "we fix k = 5". Classes: down if r < -gamma, flat if in [-gamma, gamma], up if >
   gamma, with gamma_h = (|Q_h(0.33)| + Q_h(0.66)) / 2 from training-set quantiles (balance, not cost).
   Predictability means lower test-set categorical cross-entropy than the benchmark that predicts the training
   class frequencies. The MCS procedure starts with all models, tests equal expected loss, removes the worst
   model while that is rejected, and reports for each model a p-value of belonging to the set of best models; a
   small MCS p-value for the unpredictive benchmark means some model beats it.
3. **Data.** LOBSTER, [quote removed: 24 words] 10 tickers used; validation days chosen "by randomly selecting 5 days"
   inside the training window.
4. **Measures.** At which horizons any model beats the no-skill benchmark, per stock.
5. **Worked example (MCS logic).** With three models whose mean test cross-entropies are 1.050 (benchmark),
   1.040 and 1.038, the MCS first tests whether all three have equal expected loss; if rejected it drops the
   worst (the benchmark); a benchmark MCS p-value of 0.003 says the benchmark is outside the 99% set, so at least
   one model has real predictive content at that horizon. The size of the improvement (here 0.010 nats per
   sample) is a separate question and says nothing about money.
6. **Pilot adoption.** The MCS is a principled way to compare several pre-declared models while controlling the
   family-wise error, and it would sit beside the program's Holm and DSR machinery. Each model in the set is
   still +1 to N.
7. **Compute.** Not extracted.
8. **Evidence.** [quote removed: 18 words] for most stocks. No trading or cost test. On latency, Appendix A.7 notes that co-located systems reach
   "tick-to-trade latency ... of the order of a couple of microseconds" and that deep models need "a couple of
   hundred microseconds"; the paper assumed "instantaneous access" and lists "how predictability varies as a
   function of" latency as "An interesting analysis", that is, untested (Section 9).

###### 4.5 Sirignano and Cont (2019): the universality claim

Source: [quote removed: 21 words] arXiv 1803.06917. File `sirignano_cont2019.pdf`.

Core claim: [quote removed: 23 words] The target is the direction of the next
mid-price move (event time), from LSTM networks trained on "billions of electronic market quotes and
transactions for US equities"; training "is parallelized over approximately 500 compute nodes" on a
supercomputer. This is the strongest published evidence of stability over time, but it concerns the next price
change, with no costs, no latency and no futures, and its compute is far outside this program's reach. For the
pilot it suggests pooling: a model trained across several CME contracts may beat a single-contract model, which
argues against a one-contract purchase if a deep model is ever the goal.

##### 5. Results on futures and CME data

Searched for DeepLOB-family studies on CME futures (four WebSearch queries plus arXiv API queries; log in
Section 13). Three futures studies were found and read in full; none is a cost-inclusive, latency-aware test of a
deep order-book model on a micro contract.

###### 5.1 CME Eurodollar futures, Level 1, 2018 (Spears, Zohren and Roberts 2020)

Source: arXiv 2007.15982, "Investment sizing with deep learning prediction uncertainties for high-frequency
Eurodollar futures trading". File `eurodollar_sizing2020.pdf`.

1. **Idea.** Predict short-horizon changes of Eurodollar futures micro-prices with an MLP and a "CNN-LSTM with
   inception (CNN-LSTM Inc)" (the DeepLOB family), and scale each position by the model's uncertainty estimate.
2. **Equations.** Micro-price (as printed): P_t^c = (ask volume_t^c · bid price_t^c + ask price_t^c · bid
   volume_t^c) / (ask volume_t^c + bid volume_t^c), the size-weighted mid of the best quotes of contract c
   (weights each side's price by the opposite side's size, so the price leans toward the thinner side, where
   the next move is more likely). Uncertainty from Monte Carlo dropout ("rescaling the final model weights by
   this proportion at test time"); position size alpha_t scaled by aleatoric (Al) and epistemic (Ep)
   uncertainty; trade only if |alpha_t| exceeds a threshold of 0.1 bp.
3. **Data.** [quote removed: 27 words] analysis on EDc7 to EDc15. A one-contract
   Databento tbbo or mbp-1 purchase would give data of this type for one contract; the paper uses nine.
4. **Estimates.** A regression forecast of the micro-price change and its variance.
5. **Worked example (where the edge dies).** Their cost unit is "0.005bps per unit volume"; the Sharpe of every
   strategy turns negative at "[quote removed: 20 words] that is 12 x 0.005 = 0.06 bp. The median spread is "0.5
   basis points (bps)". So the strategies survive at most 0.06 / 0.5 = 12% of the spread; any strategy that pays
   even a sixth of the spread per unit loses money.
6. **Pilot hypothesis.** Not a direct fit; the transferable piece is uncertainty-scaled sizing, which does not
   apply to a fixed 1-lot passive order.
7. **Compute.** Small models; not reported in a form I could extract.
8. **Evidence.** The authors: [quote removed: 39 words] Negative for a stand-alone retail strategy.

###### 5.2 CME E-mini S&P 500 (ESU6), Level II, August 2016 (Dixon 2017, two papers)

Sources: Dixon, M. (2017), "Sequence Classification of the Limit Order Book using Recurrent Neural Networks",
arXiv 1707.05642 (file `dixon_rnn_seq2017.pdf`); Dixon, M. (2017), "A High Frequency Trade Execution Model for
Supervised Learning", arXiv 1710.03870 (file `dixon_execution2017.pdf`).

1. **Idea.** Predict the next mid-price "flip" of ES from book depths and market orders with an RNN, and use
   the prediction to move a market maker's quotes away before an adverse move. The second paper adds a "trade
   information matrix": the expected P&L of each (predicted, actual) cell of the confusion matrix under a fill
   model with queue position. Verbatim: [quote removed: 16 words]
2. **Equations.** Expected P&L per decision = sum over predicted class i and actual class j of
   P(predicted i, actual j) x E[P&L | i, j], where E[P&L | i, j] comes from a fill model (queue position of a
   reference order, fill when the trade-to-book ratio exceeds what is ahead of it: "the reference order is
   partially filled if the trade-to-book ratio is above 1/11" in their example). This decomposition makes the
   cost of each kind of error explicit (a false "stationary" before a flip costs the spread plus the adverse
   tick; a false "flip" costs only lost fills).
3. **Data.** "[quote removed: 24 words]". One month of one CME contract at Level II: the Part B shape. Queue position needs
   mbo (or an estimate from mbp-10).
4. **Estimates.** Probability of an up-flip, down-flip or no flip at the next mid change (up to 1 s ahead).
5. **Worked example (the matrix on MES numbers, illustrative).** A resting 1-lot bid fills. If no flip follows
   (prob 0.80 in this toy), the market maker can later sell at the ask: +1 tick (+$1.25) minus fee 0.976 tick
   = +0.024 tick. If a down-flip follows (0.20), it is stuck 1 tick under water: exit at -1 tick minus fee =
   -1.976 ticks. Blind quoting: 0.80 x 0.024 + 0.20 x (-1.976) = -0.376 ticks per fill. A classifier that warns
   of 75% of down-flips (recall 0.75) at the cost of skipping 10% of the good fills changes the mix to
   0.72 x 0.024 + 0.05 x (-1.976) = -0.081 ticks per opportunity, still negative. On MES the 0.976-tick fee
   alone exceeds the 1-tick spread capture minus almost any adverse selection, which is the pilot's question.
6. **Pilot hypothesis.** This is the closest published design to Part B. H-C2-Dixon-1: "[quote removed: 37 words]", with the trade
   information matrix filled from the pilot's measured fill rates and markouts. Statistic: difference in mean
   markout, HAC or day-clustered t > 3.0. Sample as in Section 1.7. +1 to N per classifier.
7. **Compute.** The RNN search "yields several candidate architectures" in "several hours on a modern graphics
   processing unit (GPU)"; inference estimated at "around 100 micro-seconds on a modern CPU" in C++.
8. **Evidence.** Thin and favourable to the idea only under ideal assumptions. The backtest is 90 minutes of one
   day: "[quote removed: 33 words] at "a transaction cost per contract of
   35 cents" (a clearing-member rate, below the TopstepX fee). Horizon decay: [quote removed: 23 words] with colocated
   latency "in the range of 100 micro-seconds to 1ms". The author's own recommendation: "first design a market
   making strategy that is profitable after accounting for additional latency". He also cites earlier work [quote removed: 24 words] (Kozhan and Salmon 2012; Kearns and Nevmyvaka 2013; not
   fetched).

###### 5.3 Eurex Bund futures, 2022 (DeepLOB as a benchmark)

Source: arXiv 2501.08822, "Deep Learning Meets Queue-Reactive: A Framework for Realistic Limit Order Book
Simulation" (file `dlqr_bund2025.pdf`). Data: [quote removed: 16 words] five levels. DeepLOB was trained on [quote removed: 16 words] with a horizon of "k = 500 events" and
a threshold of "20 basis points to achieve balanced class distributions". Result: "the DeepLOB architecture ...
achieves a baseline performance with balanced accuracy of 0.54" (three classes, chance 0.33), matched by a much
simpler queue-reactive model ("The QR model matches this performance despite its simpler architecture"). No
trading test. The threshold is again chosen for class balance.

###### 5.4 Not found

No paper applying DeepLOB, TransLOB, HLOB or TLOB to MES, ES, NQ or any other CME equity-index future with fees,
spread and latency was found. The Kolm, Turiel and Westray (2023) "Deep order flow imbalance" study (Mathematical
Finance 33(4), 1044-1081) covers 115 NASDAQ stocks, not futures; I could not fetch it (paywall). A Quantpedia
summary seen in a search snippet says forecasts have an "accuracy peak" at about two price changes [unverified,
search snippet only].

##### 6. Label design at horizons whose moves beat the spread and fees

###### 6.1 What the literature did, in MES ticks

| Study | Label threshold | Horizon | Threshold in MES ticks at 4,700 | Chosen for |
|---|---|---|---|---|
| FI-2010 / DeepLOB on FI-2010 | 0.002 on eq. 3 | 10 to 100 events | 37.6 | class balance at k = 5 |
| DeepLOB, DeepLOB-Attention on LSE | 0.10 to 3.05 bp on eq. 4 | 20, 50, 100 events | 0.19 to 5.73 | "a balanced training set" |
| Briola et al. 2024, HLOB | one tick, raw mid difference | 10, 50, 100 updates | 1 (for MES) | tick grid |
| Lucchese et al. 2024 | training-set 33/66% quantiles | 10 to 1000 events | data-dependent | balance |
| TLOB, Section 7.5 | average spread / mid | 50 to 200 | about 1 if the spread is 1 tick | cost, partly |
| Bund benchmark | "20 basis points" | 500 events | not comparable | balance |

Only TLOB's last experiment ties the threshold to a cost, and only to the spread, not the fee.

###### 6.2 Rules for a cost-aware label on one CME contract

1. **Measure the move from a price you can trade.** DeepLOB's eq. 4 compares a forward mean with a backward
   mean m_-(t); a trade entered at t is priced at p_t or at the touch. Use r_t = m_+(t) - p_t (eq. 3 form) or,
   for a passive strategy, the markout of the hypothetical fill.
2. **Set the threshold in ticks at or above the round-trip cost.** For MES: 0.976 ticks of fees; about 1.98
   ticks for a taker-taker round trip at a 1-tick spread; 0.976 ticks plus the measured adverse selection for a
   maker entry and taker exit. A 2-tick threshold is the natural floor for an aggressive strategy.
3. **Use clock time or price-change time, not event time, if the strategy acts on a clock.** The pilot measures
   1, 10 and 60 s markouts. Event-time horizons (k = 100 events) shrink in seconds when the market is busy;
   Lucchese et al. found that predictability persists over more events for stocks with more book updates per price change (it is [quote removed: 17 words] and
   [quote removed: 20 words]
4. **Accept heavy class imbalance rather than lowering the threshold.** With a cost-aware threshold most short
   horizons are "stationary" (TLOB on Intel: "99.99% of trends classified as stationary"). Use class weights or
   a regression target (expected move in ticks) instead of shrinking theta to balance classes.
5. **Condition on the action.** For a passive order the right label is "markout of a fill that would have
   happened", which requires a fill model (queue position from mbo, or the pilot's measured fill
   probabilities). Labels computed on all book events overstate what a resting order earns, because fills
   happen disproportionately just before adverse moves (adverse selection).
6. **Purge and embargo by the label horizon.** A label at t uses prices up to t + h, so training samples within
   h of a test sample leak; drop them (purge) and add an embargo gap, as V43 requires.

###### 6.3 Worked example: the hit rate a direction call needs

A long or short call wins g ticks when right and loses l ticks when wrong; cost c per round trip. Expected
P&L E = h g - (1 - h) l - c, so break-even h* = (l + c) / (g + l). With c = 0.976 (fee only, passive entry and
aggressive exit at mid-equivalent): g = l = 1 tick needs h* = 0.988; g = l = 2 ticks needs 0.744; g = l = 4
ticks needs 0.622. Adding one more tick of cost (both legs aggressive): 1.488 (impossible), 0.994 and 0.747.
With a stationary outcome allowed: P(right) 0.60, P(stationary) 0.25, P(wrong) 0.15, moves of 1.5 ticks: gross
0.60 x 1.5 - 0.15 x 1.5 = 0.675 ticks, net of fee -0.301; with 3-tick moves gross 1.350, net +0.374, net of fee
and 1 tick of spread -0.626. (Script: `C2_worked_examples.py`.) The precision of the published models'
up/down classes at short horizons is in the 60 to 70% range (DeepLOB LSE Table IV), at thresholds below one MES
tick (Section 3.2 item 5). Those numbers do not clear these break-evens.

##### 7. Post-publication results and decay

What was found, strongest first:

- **Out-of-dataset drops (not strictly post-publication).** LOBCAST: claimed FI-2010 F1 of 79 to 87 fall to 48
  to 61 on NASDAQ 2021 and 2022 for every model (Section 4.1). [quote removed: 19 words]
- **Within-month decay without retraining, on CME ES.** Dixon: [quote removed: 30 words] though "a model trained at the beginning of the month can still be effective weeks later".
- **Over years.** TLOB: Intel 2012 F1 66.87 against 2015 60.19, but one day each ("[quote removed: 20 words]"), so weak.
- **Counter-evidence: stability.** Sirignano and Cont report "remarkably stable out-of-sample prediction accuracy
  across time"; DeepLOB reports stable accuracy over its 3-month LSE test and on untrained stocks. Both are
  accuracy, gross, pre-2018 data.
- **Not found.** No study re-tests DeepLOB or its successors on data after their publication with costs on a
  futures contract. No study measures decay of order-book deep-model predictability year by year on CME data
  (one search, null). A gap, not a finding.

##### 8. The gap between classification accuracy and net trading profit

Every cost-aware test found points the same way:

| Evidence | What it shows | Source file |
|---|---|---|
| DeepLOB's own simulation is "gross profits before fees" at mid | the headline profit result excludes costs by design | `deeplob_zhang2019.pdf` |
| LOBCAST backtest: profit only on the two stocks with the highest daily returns | gross profit tracked drift | `lobcast_prata2024.pdf` |
| Briola et al.: pT averages of 0.06 to 0.12 at H10 (large-tick 0.10); "high forecasting power does not necessarily correspond to actionable trading signals" | about 1 in 10 round trips caught | `briola_microstructural_guide2024.pdf` |
| TLOB with spread threshold: F1 41.4, 36.5, 30.8 on TSLA (chance 33) | most of the accuracy lives in sub-spread moves | `tlob_berti2025.pdf` |
| Eurodollar (CME): Sharpe negative at 0.06 bp cost, spread 0.5 bp | survives 12% of the spread | `eurodollar_sizing2020.pdf` |
| ES (CME): outperformance only "With perfect information, and 0ms latency" on 90 minutes | no realistic test | `dixon_execution2017.pdf` |

Why accuracy misleads, in one line each: (a) accuracy and F1 weight every sample equally, but money is made on
the few moves larger than costs; (b) labels set for class balance put the "up" boundary below the cost (Section
6.1); (c) consecutive samples overlap, so accuracy over millions of samples overstates the number of
independent bets; (d) a correct direction call at event t is worth nothing if the order cannot be placed before
the move (Section 9); (e) Briola et al.'s point: errors that break a position's sequence (a premature close)
matter more than their count, [quote removed: 19 words]

##### 9. What survives retail latency

**The latency gap.** The program's orders travel from the operator's location to CME Aurora in tens of milliseconds (READER_RULES,
program context), plus the TopstepX platform's own handling time (not measured in any source I read).
Co-located professionals: Lucchese et al. cite "tick-to-trade latency ... of the order of a couple of
microseconds" for FPGA systems and "a couple of hundred microseconds" with deep models; Dixon puts colocated CME
latency "in the range of 100 micro-seconds to 1ms". With 10 to 100 ms against 0.2 to 1 ms, tens of milliseconds is therefore 10 to 500 times slower than
a colocated deep-model trader and about 10,000 times slower than an FPGA trader.

**The predictability horizon.** Predictability is found "up to 50 order book events ahead" (Lucchese), decays from
the next event to 1 s on ES (Dixon), peaks at about two price changes for deep order-flow models (Kolm et al.,
[unverified]), and DeepLOB's accuracy falls from 70% to 62% between k = 20 and k = 100 events (about 4 s and 19 s
on LSE). So most of the documented signal lives in horizons that a tens-of-milliseconds trader reaches late, and
the part that remains at 10 to 60 s is weaker and has not been shown to beat costs.

**Model inference is not the bottleneck.** Measured on this laptop: 0.87 to 1.27 ms median for one sample on the
RTX 3050 and 0.65 to 2.06 ms on CPU (Section 10), small against the network delay.

**What could survive.** (1) Signals used to decide whether to keep a resting order in the queue, or where to
place it, at horizons of 10 to 60 s, where the decision tolerates tens of milliseconds; that is the pilot's
markout question, and Dixon's framing. (2) Not: aggressive entries on sub-second direction calls. **Evidence on
latency-degraded performance of these models: none found** (one targeted search and the papers' own text;
Lucchese et al. list it as future work). A gap, not a finding.

##### 10. Training compute: the RTX 3050 4 GB versus a cloud GPU

###### 10.1 Measured on this laptop (synthetic data)

`work/C2_DeepLOB/C2_gpu_probe.out`, RTX 3050 4GB Laptop GPU, PyTorch 2.14.0+cu130, 4 CPU threads, nice 10:

| Model | Params | GPU train, batch 32 | GPU train, batch 256 | CPU train, batch 32 | 1-sample inference, GPU / CPU (median, p99) |
|---|---|---|---|---|---|
| DeepLOB, paper (16 ch, no BN) | 60,947 | 4,602 samples/s, 94 MiB | 5,247 samples/s, 577 MiB | 844 samples/s | 0.87/1.15 ms; 1.24/1.66 ms |
| DeepLOB, PyTorch common (32 ch, BN, Inception 64) | 143,907 | 2,036, 181 MiB | 2,092, 1,258 MiB | 330 | 1.23/1.27; 2.06/2.16 |
| TransLOB-like | 101,940 | 5,598, 43 MiB | 7,725, 214 MiB | 1,940 | 1.27/2.06; 0.65/1.14 |

The parameter counts agree with the literature: LOBCAST lists DeepLOB at 1.4 x 10^5 and TransLOB at 1.1 x 10^5,
so LOBCAST evaluated the 32-channel PyTorch variant, not the paper's 60k model. All three use under a third of
the 4 GB card at batch 256. Memory is not a constraint; time is.

###### 10.2 Training time for one configuration (scenarios; samples per day is a guess until the pilot counts
events)

Samples per epoch = samples per day x training days. Time per epoch = samples / throughput (batch 256 numbers).
40 epochs, as DeepLOB used on the LSE data:

| Model | 50k samples/day x 80 days (4.0M) | 200k samples/day x 80 days (16M) |
|---|---|---|
| DeepLOB paper | 0.21 h/epoch, 8.5 h | 0.85 h/epoch, 33.9 h |
| DeepLOB PyTorch 32-ch | 0.53 h/epoch, 21.2 h | 2.12 h/epoch, 85.0 h |
| TransLOB-like | 0.14 h/epoch, 5.8 h | 0.58 h/epoch, 23.0 h |

Reference points: DeepLOB-Attention costs about 2.8 times DeepLOB per epoch (Section 3.2); Briola et al. averaged
about 7.1 GPU-hours per DeepLOB experiment on cluster GPUs; LOBCAST used 155 + 258 hours on 8 GPUs. Data in RAM:
a day of 200k rows x 40 float32 features is 32 MB; 80 days is 2.6 GB if materialised as rows (the 100-row windows
should be indexed, not copied: copying would multiply this by 100).

###### 10.3 Cloud prices (pages fetched 2026-10-21)

RunPod (`runpod_pricing.html`, fetched 09:29 UTC, 02:29 PDT; the page has "Community Cloud" and "Secure Cloud" tabs and
the static HTML does not say which tab these figures belong to): "RTX 4090|24 GB VRAM|41 GB RAM|6|vCPUs|$|0.89|/hr",
"A100 PCIe|80 GB VRAM|117 GB RAM|8|vCPUs|$|1.79|/hr", "RTX 3090|24 GB VRAM|125 GB RAM|16|vCPUs|$|0.5|/hr",
"RTX A5000|24 GB VRAM|25 GB RAM|9|vCPUs|$|0.27|/hr" (field separators are mine, from the page's text nodes).
Lambda (`lambda_pricing.html`): "NVIDIA A100 SXM|40 GB|...|$1.99", "NVIDIA H100 SXM|80 GB|...|$3.99", "NVIDIA
Tesla V100|16 GB|...|$0.79", per GPU-hour, "* plus applicable sales tax/VAT/GST".

Cost of the same work: 18 GPU-hours costs $16 on a RunPod RTX 4090 and $32 on a RunPod A100; 100 GPU-hours $89
and $179; 500 GPU-hours $445 and $895 (Lambda A100 40 GB: $36, $199, $995). Speed-ups over the RTX 3050 for these
small models were not measured: small CNN-LSTMs are limited by the sequential LSTM and kernel-launch overhead, so
a large GPU may give much less than its nominal advantage. Treat any assumed speed-up as a guess until a one-epoch
probe is run on the rented card.

**Recommendation for this program.** One configuration of DeepLOB or a TransLOB-like model trains overnight on the
laptop. The real cost is the number of configurations times seeds: 10 configurations x 5 seeds x 20 h = 1,000
GPU-hours, about 6 weeks of laptop time or about $900 to $1,800 of rented GPU time. That number, not the
hardware, should drive how many configurations a pre-registration allows.

##### 11. From the pilot to pre-registerable hypotheses: summary and trial-count cost

The pilot (one contract, about 4 months, one Databento schema) measures fill rates, queue times and 1/10/60 s
markouts of a 1-lot passive order. Deep models enter only as classifiers that condition those quantities. All
hypotheses below share one design: time-ordered train / validation / test blocks with purge and embargo of the
label horizon; one-shot test; statistic = difference in mean markout (ticks) between model-favoured and
model-disfavoured fills, day-clustered or Newey-West t > 3.0; the favoured group's mean markout must also exceed
the 0.976-tick fee. Sample per group ~ 2 (3.0 + 0.84)^2 sigma^2 / delta^2 (473 fills per group for sigma = 2
ticks and delta = 0.5 tick; 1,890 for delta = 0.25), times a design effect for within-day dependence that the
pilot must estimate.

| ID | Classifier or variable | Data needed | Confirmatory configurations if pre-registered minimally | Notes |
|---|---|---|---|---|
| H-C2-Base-1 | logistic regression and MLP on top-of-book imbalance and recent order flow | mbp-10 (or mbp-1) | +2 | must be run; deep models are judged against these |
| H-C2-Dixon-1 | adverse-flip classifier inside the trade information matrix | mbp-10; mbo for queue position | +1 | closest published design |
| H-C2-DeepLOB-1 | DeepLOB (paper, 60k params) | mbp-10 | +1 (10 s), +2 more if 1 s and 60 s tested | |
| H-C2-Attn-1 | DeepLOB-Attention, joint 1/10/60 s | mbp-10 | +1 primary | only if DeepLOB passes |
| H-C2-TLOB-1 | MLPLOB with spread-plus-fee threshold | mbp-10 | +1 | TLOB itself adds +1 |
| H-C2-HLOB-1 | HLOB | mbp-10 | +1 plus fixed bin count | complexity cost |
| H-C2-MBO-1 | queue position at placement (no deep model) | mbo | +1 | cheapest, interpretable |

Every tuned choice (threshold, horizon, look-back, learning rate, seeds kept, early-stopping rule) that is not
fixed in advance adds its tried values to N. A minimal deep-learning block (two baselines plus DeepLOB at one
horizon) costs +3; a typical published search (3 horizons x 3 thresholds x 2 look-backs x 5 seeds, picking the
best) would cost 90.

Which schema: mbp-10 is enough for every classifier above except H-C2-MBO-1 and an exact queue-position fill
model, which need mbo. tbbo supports none of the deep models (top of book at trades only). Choosing the schema is
the lead's decision; this section only states what each test requires.

##### 12. Verdicts (use / maybe / skip for this program)

| Method | Verdict | Reason |
|---|---|---|
| DeepLOB | maybe | Fits the data (mbp-10) and the laptop (60k params, 8 to 34 h per configuration); worth one pre-registered test as an adverse-selection filter after simple baselines. Not as a stand-alone direction strategy: no cost-inclusive evidence anywhere, thresholds below one MES tick. |
| FI-2010 | skip | Normalised, 2010, 10 days, cannot be backtested; zero weight in any decision. |
| TransLOB | skip | Its headline result did not reproduce (LOBCAST: 59.4 against a claimed 87.3). |
| DeepLOB-Seq2Seq / DeepLOB-Attention | skip (maybe later) | No material gain over DeepLOB on LSE (F1 68.09 vs 68.40 at k = 20), 2.8x the training cost; multi-horizon output only matters if DeepLOB passes first. |
| HLOB | skip | Complex, mixed results even in-sample, extra researcher choices; keep its finding that large-tick books are more predictable as a prior for MES. |
| TLOB | skip | 10^7-scale parameters; with a spread threshold its F1 falls toward chance. |
| MLPLOB / MLP baseline | use (as baseline) | Matches or beats deep models in three independent studies; cheap. |
| BiN-CTABL | maybe (as small baseline) | Most robust in LOBCAST, 1.1 x 10^4 params; known here only through LOBCAST [paper not fetched]. |
| Deep models on MBO | skip (model); the mbo data's queue position: use if a fill model is needed | MBO-only models were about 6.6 F1 points worse than DeepLOB; ensemble +0.6. |
| LOBCAST protocol (seeds, reproduce-before-trust) | use | Directly prevents the failure it documents. |
| Briola et al. transaction metric pT and one-tick label | use | A transaction-level primary metric and a tick-based threshold suit a pre-registration. |
| Lucchese et al. model confidence sets | maybe | Sound way to compare several models against no-skill; overlaps the program's Holm/DSR tools. |
| Dixon trade information matrix (CME ES) | use | The only published framework linking a classifier's confusion matrix to P&L under fill probabilities; maps onto the pilot. |
| Eurodollar uncertainty sizing | skip | Edge dies at 12% of the spread; sizing is irrelevant for a fixed 1-lot. |
| Sirignano-Cont universal model | skip | Supercomputer-scale; its pooling lesson argues against judging deep models on one contract. |

Overall: the deep-model literature gives no evidence that any of these models earns money after costs at retail
latency on any market, and gives direct evidence (Eurodollar, TLOB spread threshold, Briola pT, LOBCAST) that
accuracy overstates value. The defensible use in this program is narrow: a small classifier, judged against
simple baselines, as a filter on the passive-order markouts the pilot measures.

##### 13. References (all fetched in full unless marked)

Files are under `reports/stage_e28_briefs/pages/C2_DeepLOB/`; sha256 and fetch times in `log.tsv`.

1. [quote removed: 22 words] arXiv 1808.03668v6. `deeplob_zhang2019.pdf`
2. [quote removed: 29 words] arXiv
   1705.03233. `fi2010_ntakaris2018.pdf`
3. Wallbridge, J. (2020). Transformers for limit order books. arXiv 2003.00130. `translob_wallbridge2020.pdf`
4. [quote removed: 23 words] 2105.10430.
   `zhang_zohren_multihorizon2021.pdf`
5. Briola, A., Bartolucci, S., Aste, T. (2024). HLOB: information persistence and structure in limit order
   books. arXiv 2405.18938v3. `hlob_briola2024.pdf`
6. Berti, L., Kasneci, G. (2025). [quote removed: 17 words] arXiv 2502.15757v3. `tlob_berti2025.pdf`
7. Zhang, Z., Lim, B., Zohren, S. (2021). Deep learning for market by order data. arXiv 2102.08811.
   `mbo_zhang2021.pdf`
8. Prata, M., Masi, G., Berti, L., Arrigoni, V., Coletta, A., Cannistraci, I., Vyetrenko, S., Velardi, P.,
   Bartolini, N. (2024). LOB-based deep learning models for stock price trend prediction: a benchmark study.
   arXiv 2308.01915v2. `lobcast_prata2024.pdf`
[quote removed: 18 words] arXiv 2007.07319v3. `briola_turiel_aste2020_comparative.pdf`
10. Briola, A., Bartolucci, S., Aste, T. (2024). Deep limit order book forecasting: a microstructural guide.
    arXiv 2403.09267v4; Quantitative Finance 2025, DOI 10.1080/14697688.2025.2522911 [journal details
    unverified, from a search snippet]. `briola_microstructural_guide2024.pdf`
11. Lucchese, L., Pakkanen, M. S., Veraart, A. E. D. (2024). The short-term predictability of returns in order
    book markets: a deep learning perspective. arXiv 2211.13777v3. `lucchese2024_predictability.pdf`
12. [quote removed: 17 words] arXiv 1803.06917. `sirignano_cont2019.pdf`
13. Spears, T., Zohren, S., Roberts, S. (2020). Investment sizing with deep learning prediction uncertainties
    for high-frequency Eurodollar futures trading. arXiv 2007.15982. `eurodollar_sizing2020.pdf`
14. Dixon, M. (2017). Sequence classification of the limit order book using recurrent neural networks. arXiv
    1707.05642. `dixon_rnn_seq2017.pdf`
15. Dixon, M. (2017). A high frequency trade execution model for supervised learning. arXiv 1710.03870.
    `dixon_execution2017.pdf`
16. Anonymous authors as listed in arXiv 2501.08822 (2025). Deep learning meets queue-reactive: a framework for
    realistic limit order book simulation. `dlqr_bund2025.pdf` (author names not extracted)
17. Wang, H. (2025). [quote removed: 17 words] arXiv 2506.05764v2. `crypto_inputs2025.pdf`
18. Briola, A., Turiel, J., Marcaccioli, R., Aste, T. (2021). Deep reinforcement learning for active high
    frequency trading. arXiv 2101.07107. `briola_drl_hft2021.pdf` (read; used only for background: one-unit
    INTC agent that pays the spread; not cited for a result)
19. Makinde, A. (2026). Temporal Kolmogorov-Arnold networks (T-KAN) for high-frequency limit order book
    forecasting. BILT Student Research Journal (7); arXiv 2601.02310. `tkan_alphadecay2026.pdf`
20. Kolm, P. N., Turiel, J., Westray, N. [quote removed: 17 words] 33(4), 1044-1081. [unverified: full text not
    fetched, paywall; bibliographic data from a search result]
21. Tsantekidis, A. et al. (2018). Using deep learning for price prediction by exploiting stationary limit order
    book features. arXiv 1810.09965. `tsantekidis_stationary2018.pdf` (fetched; not used)
22. Arnaboldi, L., Sokolovsky, A. (2022). A generic methodology for the statistically uniform and comparable
    evaluation of automated trading platform components. arXiv 2009.09993v4. `spy_lob_negative2020.pdf`
    (fetched by mistake for a different paper; not used; file name is misleading)
23. Databento documentation: MBP-10, TBBO and MBO schema pages. `databento_schema_mbp-10.html`,
    `databento_schema_tbbo.html`, `databento_schema_mbo.html`
24. RunPod GPU pricing page, `runpod_pricing.html`; Lambda GPU pricing page, `lambda_pricing.html`
    (both fetched 2026-10-21 09:29 UTC)
25. Repo-internal (not new evidence): `sim/costs.py`, MES round-turn $1.22 on TopstepX, flagged there as
    needing reconfirmation.

Search log (7 WebSearch calls of 60): (1) DeepLOB on CME E-mini futures; (2) Kolm-Turiel-Westray deep OFI PDF;
(3) deep LOB on Chinese commodity futures with costs; (4) LOB deep learning with transaction costs, negative
results; (5) latency robustness of LOB deep forecasts; (6) E-mini order-book ML cost-inclusive studies;
(7) order-book predictability decline over years. Null results: no DeepLOB-family test on CME equity-index
futures with costs (1, 6), no latency-degradation study (5), no year-by-year decay study on futures (7).
Discovery otherwise by the arXiv API (export.arxiv.org). No throttling or blocks except the Wiley paywall.

##### 14. Evidence table

| # | Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|---|
| 1 | DeepLOB combines CNNs and LSTMs on raw book data | Zhang et al. 2019 | [quote removed: 25 words] | deeplob_zhang2019.pdf |
| 2 | DeepLOB labels: threshold alpha on smoothed percentage change | Zhang et al. 2019 | [quote removed: 25 words] | deeplob_zhang2019.pdf |
| 3 | DeepLOB normalises with the previous 5 days | Zhang et al. 2019 | [quote removed: 33 words]" | deeplob_zhang2019.pdf |
| 4 | DeepLOB has about 60k parameters | Zhang et al. 2019 | "We use 64 LSTM units in our work, resulting in about 60,000 parameters" | deeplob_zhang2019.pdf |
| 5 | DeepLOB LSE data scale and split | Zhang et al. 2019 | [quote removed: 26 words] | deeplob_zhang2019.pdf |
| 6 | DeepLOB's trading test excludes costs | Zhang et al. 2019 | "we assume trading takes place at mid-price2 and compare gross profits before fees" | deeplob_zhang2019.pdf |
| 7 | FI-2010 scope | Ntakaris et al. 2018 | [quote removed: 27 words] | fi2010_ntakaris2018.pdf |
| 8 | FI-2010 threshold 0.002 | Ntakaris et al. 2018 | "For percentage changes equal to or greater than 0.002, we use label 1." | fi2010_ntakaris2018.pdf |
| 9 | FI-2010 cannot be backtracked to prices | Prata et al. 2024 | [quote removed: 18 words] | lobcast_prata2024.pdf |
| 10 | FI-2010 theta chosen for balance, not finance | Prata et al. 2024 | [quote removed: 19 words] | lobcast_prata2024.pdf |
| 11 | All benchmarked models drop on new data | Prata et al. 2024 | [quote removed: 20 words] | lobcast_prata2024.pdf |
| 12 | Models diverge in half of hyperparameter runs | Prata et al. 2024 | "they diverged (F1-score ⩽ 33%) during the hyperparameters search for about half of the runs" | lobcast_prata2024.pdf |
| 13 | LOBCAST backtest assumed no fees; profit tracked drift | Prata et al. 2024 | [quote removed: 23 words] | lobcast_prata2024.pdf |
| 14 | TransLOB and ATNBoF reproduced worst | Prata et al. 2024 | [quote removed: 18 words] | lobcast_prata2024.pdf |
| 15 | LOBCAST training compute | Prata et al. 2024 | [quote removed: 17 words] | lobcast_prata2024.pdf |
| 16 | TransLOB architecture | Wallbridge 2020 | "This architecture uses a causal convolutional network for feature extraction in combination with masked self-attention" | translob_wallbridge2020.pdf |
| 17 | Attention models trained 200 epochs; per-epoch times | Zhang and Zohren 2021 | "The model training lasts for 200 epochs" (Table 10: DeepLOB 96 s, DeepLOB-Attention 270 s per epoch, RTX 2080) | zhang_zohren_multihorizon2021.pdf |
| 18 | LSE thresholds chosen for balance | Zhang and Zohren 2021 | "The label parameter (α) is chosen for each instrument to have a balanced training set" | zhang_zohren_multihorizon2021.pdf |
| 19 | High forecasting power is not actionable | Briola et al. 2024 | "their high forecasting power does not necessarily correspond to actionable trading signals" | briola_microstructural_guide2024.pdf |
| 20 | Historical backtests need impossible assumptions | Briola et al. 2024 | [quote removed: 20 words] | briola_microstructural_guide2024.pdf |
| 21 | Large-tick pT about 0.10 | Briola et al. 2024 | [quote removed: 19 words] | briola_microstructural_guide2024.pdf |
| 22 | Briola et al. compute | Briola et al. 2024 | "[quote removed: 23 words]" | briola_microstructural_guide2024.pdf |
| 23 | MLP matches CNN-LSTM | Briola, Turiel, Aste 2020 | "the Multilayer Perceptron performs comparably to or better than state-of-the-art CNN-LSTM architectures" | briola_turiel_aste2020_comparative.pdf |
| 24 | HLOB best in few small-tick cases | Briola et al. 2024 (HLOB) | "For small-tick stocks, HLOB is the best-performing model in 1/6 scenarios" | hlob_briola2024.pdf |
| 25 | Simple MLP beats SoTA | Berti and Kasneci 2025 | "by adapting a simple MLP-based architecture to LOB, we show that we surpass SoTA performance" | tlob_berti2025.pdf |
| 26 | Spread-based threshold kills Intel labels | Berti and Kasneci 2025 | "would result in 99.99% of trends classified as stationary" | tlob_berti2025.pdf |
| 27 | TLOB decay evidence is one day vs one day | Berti and Kasneci 2025 | "[quote removed: 20 words]" | tlob_berti2025.pdf |
| 28 | MBO and LOB similar; ensemble helps | Zhang, Lim, Zohren 2021 | [quote removed: 20 words] | mbo_zhang2021.pdf |
| 29 | Predictability up to 50 events | Lucchese et al. 2024 | [quote removed: 18 words] | lucchese2024_predictability.pdf |
| 30 | Co-located tick-to-trade in microseconds | Lucchese et al. 2024 | "tick-to-trade latency ... to be of the order of a couple of microseconds (µs)" | lucchese2024_predictability.pdf |
| 31 | Universal model stable over time | Sirignano and Cont 2019 | "The universal price formation model exhibits a remarkably stable out-of-sample prediction accuracy across time" | sirignano_cont2019.pdf |
| 32 | Eurodollar costs analysed far below the spread | Spears et al. 2020 | [quote removed: 16 words] | eurodollar_sizing2020.pdf |
| 33 | Eurodollar data are CME Level 1, 2018 | Spears et al. 2020 | "This data reflects Level 1 limit order book best bid-ask-volume quotes" | eurodollar_sizing2020.pdf |
| 34 | ES backtest assumed perfect information and zero latency | Dixon 2017b | [quote removed: 18 words] | dixon_execution2017.pdf |
| 35 | ES RNN decays within 1 s | Dixon 2017a | [quote removed: 23 words] | dixon_rnn_seq2017.pdf |
| 36 | ES F1 decays within the month without retraining | Dixon 2017a | [quote removed: 20 words] | dixon_rnn_seq2017.pdf |
| 37 | Bund DeepLOB balanced accuracy 0.54 | arXiv 2501.08822 | "the DeepLOB architecture ... achieves a baseline performance with balanced accuracy of 0.54" | dlqr_bund2025.pdf |
| 38 | mbp-10 content | Databento docs | [quote removed: 18 words] | databento_schema_mbp-10.html |
| 39 | tbbo content | Databento docs | [quote removed: 18 words] | databento_schema_tbbo.html |
| 40 | mbo gives queue position | Databento docs | [quote removed: 19 words] | databento_schema_mbo.html |
| 41 | Cloud price, RunPod RTX 4090 and A100 | RunPod pricing page | "RTX 4090|24 GB VRAM|41 GB RAM|6|vCPUs|$|0.89|/hr"; "A100 PCIe|80 GB VRAM|117 GB RAM|8|vCPUs|$|1.79|/hr" (separators mine) | runpod_pricing.html |
| 42 | Cloud price, Lambda A100 40 GB | Lambda pricing page | "NVIDIA A100 SXM|40 GB|124|1800 GiB|5.8 TiB SSD|$1.99" (separators mine) | lambda_pricing.html |
| 43 | FI-2010 cost-inclusive return claim | Makinde 2026 | "producing a 132.48% return compared to the -82.76% DeepLOB drawdown under 1.0 bps transaction costs" (not credible as money: FI-2010 prices are normalised) | tkan_alphadecay2026.pdf |
| 44 | Kolm et al. accuracy peak at two price changes | Quantpedia summary via search snippet | [unverified: search snippet only] | none |

Measured (this worker, synthetic data): parameter counts, GPU memory, throughput and latency in Section 10.1,
`work/C2_DeepLOB/C2_gpu_probe.out`. Computed: all worked examples, `work/C2_DeepLOB/C2_worked_examples.out`.

##### Corrections after review (Stage E.28, MathReviewer G5)

- MG5-01 (BLOCKING): problem 5 of Section 2.3 rewritten. DeepLOB Table II (Setup 2) uses k = 10, 20, 50 and Table I (Setup 1) uses k = 10, 50, 100; the claimed cross-paper inconsistency is removed. Section 1.6 now says "at k = 20 and 50".
- MG5-02 (SHOULD FIX): worked example 1.5 now states that the script's second line uses five mids (0.745 bp) and that its "m- printed" line is not a price; class labels unchanged. The script itself was not edited.
- MG5-03 (SHOULD FIX): LOBCAST score definition corrected: A is the average of (claimed F1 minus measured F1) over declared horizons and five seeds, S the standard deviation of those differences.
- MG5-04 (NOTE): TLOB parameter ratio changed to "about 150 to 1,000 times the paper's DeepLOB".
- MG5-05 (NOTE): Briola pT range unified at both places as "averages of 0.06 to 0.12 at H10 (large-tick 0.10)".
- MG5-06 (NOTE): latency ratio restated with the assumed figures, "10 to 500 times slower".
- MG5-07 (NOTE): added the clause reconciling the 105,347-parameter figure with the 60k paper model.
- MG5-08 (NOTE): added "[footnote marker 10 removed]" to the TLOB Intel quote in both body places.


### 2.9 Machine learning on order-book data II: order-flow imbalance, trees, labels, latency

Source file: reports/stage_e28_briefs/C2_OFI.md.

#### C2. Machine learning on order-book data, part 2: order-flow features and tree models

Stage E.28 methods brief, deep-dive section. Worker C2_OFI (Opus 5.5), written 2026-10-21 from 02:50 PDT.
Pages: `reports/stage_e28_briefs/pages/C2_OFI/` (log: `log.tsv`). Scripts: `reports/stage_e28_briefs/work/C2_OFI/`
(worked-example arithmetic: `C2_OFI_examples.py`, output `C2_OFI_examples.out`).

##### 0. Scope, sources and how to read this section

**What this covers.** Order-flow imbalance (OFI) and its extensions (multi-level, integrated, cross-asset, deep),
queue imbalance and trade-flow features, gradient-boosted trees on those features, and the evaluation questions that
decide whether any of it is tradable for this program: contemporaneous versus predictive R-squared, label design,
how fast predictive power decays with horizon and latency, latency races and sniping, post-publication evidence, and
what exists on futures. Part 1 (C2_DeepLOB.md) covers the deep models (DeepLOB, TransLOB, LOBCAST and so on); the
microprice is in C2_LOB.md section 5. This section cross-references them and does not repeat them.

**Sources.** 22 documents fetched and saved (full-text PDFs from arXiv, NBER, Oxford ORA, NeurIPS, a Cornell copy of
Stoikov and Waeber; two cloud price pages; two Databento schema pages; one library documentation page). Every
quoted line below was read from the saved file with grep or line ranges. One key paper could not be fetched in full:
Kolm, Turiel and Westray (2023), "Deep order flow imbalance" (Mathematical Finance 33(4), paywalled; SSRN blocks this
machine; the Wiley page returned a Cloudflare challenge). Its abstract was read on IDEAS/RePEc, and its method is
described from two later papers that reimplemented it (Lucchese, Pakkanen and Veraart 2024; Jaddu and Bilokon
2023). Everything about Kolm et al. that is not in those three texts is marked [unverified].

**Notation used throughout.** Tick = minimum price increment. For MES the tick is 0.25 index points and worth
$1.25; for ES it is 0.25 points and $12.50 (rules/products.py lines 153-154). "Mid" = (best bid + best ask)/2.
"Markout at h" of a fill = the mid at fill time + h minus the fill price, signed so that positive is good for the
filled order, in ticks.

###### 0.1 The cost hurdle that every method in this section must clear

All numbers from rules/products.py (MES: tick value $1.25, round-turn commission and fees 122 cents; ES: $12.50,
378 cents). Computed in `C2_OFI_examples.py` section 3.

| Contract | Fees per round turn, in ticks | Taker round turn (cross a 1-tick spread once, plus fees) | Maker round turn (both legs passive, no adverse move), net |
|---|---|---|---|
| MES | 1.22 / 1.25 = 0.976 ticks | 1 + 0.976 = 1.976 ticks = $2.47 | 1 - 0.976 = 0.024 ticks = $0.03 |
| ES | 3.78 / 12.50 = 0.302 ticks | 1.302 ticks = $16.28 | 0.698 ticks = $8.72 |

Two consequences shape every verdict below.

1. A **taker** strategy driven by an order-flow forecast needs the expected favourable mid move over its holding
   period to exceed about 2 ticks on MES (1.3 ticks on ES). The papers below report predictability over horizons of
   a few book events or seconds, where typical mid moves are a fraction of a tick to about a tick. The arithmetic is
   in section 7.4.
2. A **maker** strategy on MES keeps at most 0.024 ticks per round turn before adverse selection. On MES the
   only realistic use of an order-flow signal is to *avoid bad fills* (cancel or not post when the signal says the
   queue is about to be run over), not to earn the spread. ES has a 0.70-tick fee-adjusted spread, so the
   question is less hopeless there. (ES and MES are both marked `admissible=False` in rules/products.py; that
   flag is the program's, and this section does not reopen it.)

---

##### 1. Order-flow imbalance (Cont, Kukanov and Stoikov 2014)

Source: [quote removed: 19 words] 12(1). Read from arXiv 1011.6402v3 (`cks2014_price_impact.pdf/.txt`). The arXiv text shows equations
(1) to (5); numbers below follow it.

###### 1.1 Core idea in plain words

Over a short interval, count how much was added to the bid side of the best quotes minus how much was removed, and
the same for the ask side with the sign flipped. Market sells, bid cancellations and bid price drops all lower
"demand"; limit bids and bid price rises raise it; the ask side is the mirror. The net number, OFI, is a
supply/demand imbalance measured in contracts. The paper's finding is that the mid-price change over the same
interval is close to linear in OFI, and that the slope is inversely proportional to the depth at the best quotes.
The paper says it plainly: the [quote removed: 57 words]

This is a **contemporaneous** (explanatory) relation: OFI over [t_{k-1}, t_k] explains the price change over the same
[t_{k-1}, t_k]. It is not a forecast. Section 7 shows why this distinction is the whole question for trading.

###### 1.2 Equations, every term explained

**Event contribution.** Observe the best bid price P^B_n, bid size q^B_n, best ask P^A_n and ask size q^A_n after the
n-th change in the best quotes. The contribution of event n is (CKS, unnumbered equation in section 2.1):

    e_n = 1{P^B_n >= P^B_{n-1}} q^B_n  -  1{P^B_n <= P^B_{n-1}} q^B_{n-1}
          - 1{P^A_n <= P^A_{n-1}} q^A_n  +  1{P^A_n >= P^A_{n-1}} q^A_{n-1}

where 1{.} is 1 if the condition holds and 0 otherwise. Reading the bid half case by case (the paper's own words):
"[quote removed: 66 words]" (sub- and superscripts restored from the PDF extraction). The ask half is the same with signs reversed.

**OFI over an interval.** With N(t) the number of events up to time t:

    OFI_k = sum_{n = N(t_{k-1})+1}^{N(t_k)} e_n

**Price change in ticks.** ΔP_k = (P_k - P_{k-1}) / δ, where P_k is the mid at t_k and δ the tick size.

**Stylized model and its derivation (CKS eq. 1).** Assumptions: (i) every price level beyond the best quotes holds
exactly D shares; (ii) limit orders and cancellations arrive only at the best quotes. Then removing D shares from the
bid moves the bid down one tick, so the bid change is ΔP^b = ceil[(L^b - C^b - M^s)/D] ticks, where L^b is limit
buy volume, C^b bid cancellations, M^s market sells; the ask is ΔP^a = -ceil[(L^s - C^s - M^b)/D]. Averaging the
two for the mid and dropping the rounding gives

    ΔP = OFI / (2D) + ε,    OFI = L^b - C^b - M^s - L^s + C^s + M^b          (CKS eq. 1)

with ε the truncation error. So in this toy world the impact coefficient is exactly 1/(2D).

**Empirical model (CKS eqs. 2-4).**

    ΔP_k = β_i OFI_k + ε_k                                              (eq. 2)
    β_i = c / AD_i^λ + ν_i                                             (eq. 3)
    AD_i = [1 / (2(N(T_i) - N(T_{i-1}) - 1))] sum_n (q^B_n + q^A_n)     (average depth in half-hour i)

β_i is the price-impact coefficient in half-hour window i, ε_k noise "due to the influence of deeper levels of the
order book and rounding errors", c and λ constants, ν_i noise. "Note that the stylized model exposed above
corresponds to λ = 1." Estimation: OLS of ΔP_k on OFI_k (with intercept α_i, eq. 4) on 10-second intervals within
each half hour; then log β̂_i = α_L - λ log AD_i + error (eq. 5) across half hours.

###### 1.3 Data it needs; is one CME contract for 4 to 12 months enough?

It needs only best bid and ask prices and sizes at every change (level 1). CKS used NYSE TAQ consolidated quotes,
"one calendar month (April, 2010) of trades and quotes (TAQ) data for 50 stocks", and remark that "Level 1 TAQ data
can be successfully used to study limit orders". Databento's tbbo schema (trades with the BBO just before) is not
enough on its own, because OFI needs every quote change, not only quotes at trades. mbp-1 or mbp-10 is enough:
Databento's mbp-10 record carries `bid_px_N`, `ask_px_N`, `bid_sz_N`, `ask_sz_N` for levels 00 to 09 plus `action`,
`side` and two nanosecond timestamps (`databento_mbp10.html.txt`). Four months of one liquid contract gives far more
observations than CKS had per stock (they had 273 half-hour windows per stock). For estimating β and λ, one month
would do. For any predictive claim, sample size is governed by the much weaker predictive signal (section 7).

###### 1.4 What it estimates or decides

It estimates the instantaneous price impact per contract of net order flow, and its dependence on depth. It decides
nothing by itself. Uses for this program: (a) a feature (lagged OFI) for a forecast; (b) a depth-scaled measure of
how much flow is needed to move the price one tick, which tells a passive order how fragile its queue is.

###### 1.5 Worked example (toy MES numbers; `C2_OFI_examples.py` section 1)

Start: bid 5000.00 x 20, ask 5000.25 x 15. Four quote changes:

| Event | New state | Rule that applies | e_n |
|---|---|---|---|
| 1 | bid 5000.00 x 25 | bid price same, size up: q^B_n - q^B_{n-1} = 25 - 20 | +5 |
| 2 | ask 5000.25 x 10 | ask price same, size down: -(q^A_n - q^A_{n-1}) = -(10 - 15) | +5 |
| 3 | ask 5000.50 x 30 | ask price rose (queue of 10 consumed): +q^A_{n-1} = +10 | +10 |
| 4 | bid 5000.00 x 18 | bid price same, size down: 18 - 25 | -7 |

OFI = 5 + 5 + 10 - 7 = **+13 contracts**. The mid moved from 5000.125 to 5000.25, +0.5 tick. The stylized model
predicts ΔP = OFI/(2D): with D = 20 contracts per level, 13/40 = 0.325 tick; with D = 100, 0.065 tick. To get a full
1-tick move the model needs OFI = 2D contracts. As a real calibration point, Takahashi (2025) reports for ES
(2008-2013) a mean depth of 0.63 thousand contracts (Table 1, "∗∗∗ in the thousands"), so about 2 x 630 = 1,260
contracts of net flow per tick under the stylized model. MES depth is not quoted in any fetched source; the pilot
should measure it.

###### 1.6 Published results

- R²: [quote removed: 16 words]
- Robustness to the obvious tautology (OFI includes price-changing events): excluding them, "the R2 declined, but
  remained in the 35%-60% region."
- Linearity: adding OFI_k|OFI_k| raised R² "from 65% to 68% on average", "barely noticeable".
- Depth scaling: [quote removed: 23 words]
- Timescale: they repeat with Δt from 10 quote updates to 10 minutes; "[quote removed: 18 words]"
- Trades add nothing once OFI is in: [quote removed: 21 words]

No prediction, no out-of-sample trading test, no costs: the paper does not claim any.

###### 1.7 Turning the pilot into a pre-registerable hypothesis (candidate for the lead)

**H-OFI-1 (adverse selection of a passive fill).** For simulated 1-lot passive fills on the pilot contract, the
markout at 10 s is lower when the OFI over the 1 s before the fill was against the order (negative OFI for a resting
bid that got filled, positive for a resting ask) than when it was with the order.
- Statistic: slope b in markout_10s,j = a + b · s_j · OFI_j / AD_j + u_j, where s_j = +1 for a filled bid and -1 for
  a filled ask, OFI_j the 1-s OFI before fill j, AD_j the average depth of that half hour; t-statistic with
  Newey-West errors in fill-time order (fills cluster). Equivalent nonparametric check: difference in mean markout
  between the top and bottom terciles of s_j·OFI_j/AD_j.
- Sample: with markout standard deviation about 1 tick at 10 s [assumption, to be measured in the pilot] and a
  target difference of 0.2 tick between terciles, 393 fills per tercile (two-sided 5%, power 80%; section 7 of
  `C2_OFI_examples.out`), so about 1,200 fills, before inflating for clustering. A difference of 0.1 tick needs
  1,570 per tercile.
- Trial count: one configuration if the OFI window (1 s) and the markout horizon (10 s) are fixed in advance; three
  if all three markout horizons (1/10/60 s) are tested; nine if three OFI windows are also tried. Every one adds to
  N.
- Why it matters: it is a direct test of whether OFI can tell a passive order when to step out of the queue, which
  is the only use section 0.1 leaves open on MES.

###### 1.8 Compute

Trivial. OFI is a running sum over book updates; one pass in Python with numpy (or polars) over tens of millions of
rows takes minutes on the laptop. Memory: about 88 million best-quote events for 84 RTH days at the ES event rate
(45 events per second, Takahashi 2025 Table 1; MES is likely lower [unverified]) is 3.5 GB as 10 float32 columns, so
process day by day. No GPU, no cloud.

###### 1.9 Evidence at retail scale and latency

None in CKS: the result is contemporaneous. A trader who sees OFI_k only after interval k has already missed the
price change it explains. What survives as a forecast is the subject of sections 4, 7 and 9: in short, little, and
mostly within a second.

---

##### 2. Multi-level OFI (Xu, Gould and Howison 2018)

Source: Xu, K., Gould, M. D. and Howison, S. D. (2018/2019), "Multi-level order-flow imbalance in a limit order book",
arXiv 1907.06230v2 (`xgh2018_mlofi.pdf/.txt`); published version recorded on Oxford ORA (`ora_9b7d0422.html`).

###### 2.1 Core idea

CKS look only at the best bid and ask. Orders arrive, cancel and execute deeper in the book too, and that activity
also moves the price. MLOFI computes a separate OFI for each of the first M price levels and regresses the mid change
on all M of them. The finding: with ordinary least squares the extra levels look useless or unstable (the levels are
strongly correlated), but with ridge regression every extra level improves the out-of-sample fit.

###### 2.2 Equations

Let b^m(τ_n) and a^m(τ_n) be the level-m bid and ask prices and r^m(τ_n), q^m(τ_n) the level-m bid and ask sizes
just after event n (XGH section 3.1). Then (XGH eqs. 9-12):

    ΔW^m(τ_n) = r^m(τ_n)                  if b^m(τ_n) > b^m(τ_{n-1})
              = r^m(τ_n) - r^m(τ_{n-1})    if b^m(τ_n) = b^m(τ_{n-1})
              = -r^m(τ_{n-1})              if b^m(τ_n) < b^m(τ_{n-1})          (eq. 9)
    ΔV^m(τ_n) = -q^m(τ_{n-1})              if a^m(τ_n) > a^m(τ_{n-1})
              = q^m(τ_n) - q^m(τ_{n-1})    if a^m(τ_n) = a^m(τ_{n-1})
              = q^m(τ_n)                   if a^m(τ_n) < a^m(τ_{n-1})          (eq. 10)
    MLOFI^m(t_{k-1}, t_k) = sum_{n: t_{k-1} < τ_n <= t_k} e^m(τ_n),  e^m = ΔW^m - ΔV^m      (eqs. 11-12)

"When M = 1, MLOFI and OFI are identical". The regression is ΔP_k = α + sum_m β_m MLOFI^m_k + ε_k (their eq. 16),
fit by ridge regression, which minimizes (XGH eq. 18)

    C(β, λ) = ||y - Xβ||²₂ + λ||β||²₂

where y is the vector of mid changes, X the matrix of MLOFI values, and λ >= 0 the penalty, chosen by 5-fold
cross-validation over "50 logaritmically-spaced candidate values of λ between 10^-5 and 10^5". Ridge shrinks
correlated coefficients towards each other instead of letting them blow up with opposite signs, which is why it
fixes the OLS instability.

###### 2.3 Data; is one CME contract enough?

Needs M levels of prices and sizes at every book change. XGH used LOBSTER (Nasdaq) for six stocks, "each trading day
from 4 January 2016 to 30 December 2016", 30-minute windows split into 10-second intervals. Databento mbp-10 gives
M up to 10 for one CME contract and is sufficient; mbo would allow MBP depth beyond 10 [quote removed: 16 words] Databento docs). One contract for 4 months gives about
84 days x 13 half-hour windows of RTH; XGH ran 2,772 regressions per stock (252 days x 11 windows; 16,632 over six stocks), so 1,092 windows from 4 months of
one contract is about 40% of one stock's sample and 7% of their total: enough for the contemporaneous fit, not much for cross-sectional claims.

###### 2.4 What it estimates

The contemporaneous impact of flow at each level; the shape of β_m across m tells how much deeper-book activity
matters for the contract. Still contemporaneous.

###### 2.5 Worked example

Using the same toy as 1.5 but with level 2: suppose during the interval 30 contracts are added at the second bid level
(4999.75) and 10 cancelled from the second ask level. Then MLOFI^1 = +13 (as
before), MLOFI^2 = +30 - (-10) = +40 if level-2 prices did not shift. With illustrative ridge coefficients β_1 =
0.02 and β_2 = 0.005 ticks per contract, the fitted ΔP = 0.02 x 13 + 0.005 x 40 = 0.26 + 0.20 = 0.46 tick: in this
toy the deeper level contributes almost half. (Coefficients invented for the arithmetic; the paper's per-stock values
are in its Tables 5 and 7, which this section did not transcribe.) One subtlety the definitions carry: when the best
ask is consumed (event 3), the old level-2 ask becomes level 1, so the "level m" bookkeeping shifts; MLOFI handles
it by comparing level-m prices before and after, exactly as eq. 10 does.

###### 2.6 Published results

- [quote removed: 51 words]
- OLS was misleading: "we uncover evidence to suggest that the OLS regressions over-fit".
- MES and ES are large-tick contracts (one-tick spread almost always: Takahashi reports a mean ES spread of 0.25
  points with a 99th percentile of 0.30), so the large-tick result is the relevant one, but it is a stock result.

###### 2.7 Pilot hypothesis

**H-MLOFI-1.** Same as H-OFI-1 with the 1-s OFI replaced by the ridge-weighted MLOFI combination, with the weights
frozen from a training block that precedes the test block. This adds the ridge λ choice (done inside training by
cross-validation, so not a separate trial if the grid is frozen) and one more configuration to N. It is better
framed as a comparison: "MLOFI explains markouts better than level-1 OFI" (statistic: difference in out-of-sample
R² of the two markout regressions, tested with a Diebold-Mariano test on squared errors). Adds 1 configuration.

###### 2.8 Compute

Ten running sums instead of one, plus a ridge fit per window: minutes on the laptop. No GPU.

###### 2.9 Evidence at retail scale

None; contemporaneous only. Its value for this program is as a better input to the forecasting methods below.

---

##### 3. Integrated OFI and cross-impact (Cont, Cucuringu and Zhang 2023)

Source: Cont, R., Cucuringu, M. and Zhang, C. (2023), "Cross-impact of order flow imbalance in equity markets",
Quantitative Finance; arXiv 2112.13213v4 (`ccz2023_crossimpact.pdf/.txt`).

###### 3.1 Core idea

Two steps. First, compress the ten level-by-level OFIs into one number, "integrated OFI", using the first principal
component of their historical covariance: the levels are highly correlated, so one weighted sum carries most of the
information and avoids over-fitting. Second, ask whether the order flow of *other* assets helps. Answer:
contemporaneously, no [quote removed: 21 words] for forecasting the next minute,
yes, a little ("[quote removed: 24 words]").

###### 3.2 Equations

Level-m OFI of asset i over (t - h, t] (CCZ eq. 2), scaled by average depth across M levels (eq. 3):

    OFI^{m,h}_{i,t} = sum_{n = N(t-h)+1}^{N(t)} (OF^{m,b}_{i,n} - OF^{m,a}_{i,n})
    ofi^{m,h}_{i,t} = OFI^{m,h}_{i,t} / Q^{M,h}_{i,t},
    Q^{M,h}_{i,t} = (1/M) sum_{m=1}^{M} [1/(2ΔN(t))] sum_n (q^{m,b}_{i,n} + q^{m,a}_{i,n})

with ΔN(t) = N(t) - N(t - h) the event count in the window and M = 10. Integrated OFI (eq. 4):

    ofi^{I,h}_{i,t} = w_1ᵀ ofi^{(h)}_{i,t} / ||w_1||_1

where w_1 is "the first principal vector computed from historical data" and dividing by the l1 norm makes the
weights sum to 1. The paper reports the first component "can explain over 89% of the total variance among
multi-level OFIs". Returns are log mid returns r^{(h)}_{i,t} = log(P_{i,t}/P_{i,t-h}) (eq. 5). Models: price-impact
(own OFI only) and cross-impact (all assets' OFIs) regressions, fit with LASSO for sparsity; forward-looking versions
(their eqs. 12-17) regress the next-minute return on lagged OFIs or lagged returns (AR and cross-AR).

**Why PCA here (short derivation).** If the ten level-OFIs are x = (x_1..x_10) with covariance Σ, the unit vector
w that maximizes Var(wᵀx) is the top eigenvector of Σ (maximize wᵀΣw subject to wᵀw = 1; the Lagrangian gives
Σw = μw, and the variance is the eigenvalue μ). If 89% of the variance lies along w_1, then wᵀx is nearly a
sufficient one-number summary, and a regression on one variable cannot over-fit across levels.

###### 3.3 Data; one CME contract enough?

Integrated OFI needs mbp-10 for one contract: yes. Cross-impact needs several contracts' books at once (for
example MES with ES, or MES with ZN): a single-contract purchase cannot test it. CCZ used "the top 100 components of
S&P 500 index, existing from 2017-01-01 to 2019-12-31" from LOBSTER.

###### 3.4 What it estimates

A depth-normalized, multi-level flow summary (the useful part for this program) and a cross-asset lead-lag at
one-minute horizons.

###### 3.5 Worked example

Toy weights w_1 = (0.4, 0.3, 0.2, 0.1) on four levels, normalized ofi vector (1.0, 0.5, -0.2, 0.3): ofi^I = (0.4 +
0.15 - 0.04 + 0.03) / 1.0 = **0.54** (`C2_OFI_examples.out` section 6). The real w_1 puts most weight on the top
levels but not all; CCZ Figure 2 shows the weights by stock.

###### 3.6 Published results, including the null ones

- Contemporaneous, in sample: own best-level OFI explains "71.16% of the in-sample variation"; integrated OFI gives
  "an average adjusted R2 value of 87.14%". Adding cross-asset integrated OFI adds "0.71%".
- **Forecasting the next minute: out-of-sample R² is negative for every model.** Table 8, "Out-of-sample performance
  for one-minute-ahead returns": FPI[1] -0.37, FCI[1] -0.10, FPI^I -0.36, FCI^I -0.10, AR -0.36, CAR -0.10 (mean
  across stocks and windows; the paper reports R² in percent elsewhere, for example 87.14%, so these are most likely
  -0.37% and so on). Cross-impact beats own-impact "at the 1% confidence level", but neither beats the historical
  mean. Integrated OFI forecasts no better than lagged returns (AR).
- The authors argue negative R² is not useless: "negative R2 values do not imply that the forecasts are economically
  meaningless", and run a strategy that "only executes an order when the one-minute-ahead return forecast exceeds the
  bid-ask spread"[quote removed: 17 words]"the strategy ignores
  trading costs, as this is not the focus of our paper."** The cost-free PnL of the lagged-return AR model (0.23) is
  the same as that of the own-OFI model (0.21 and 0.23).
- Horizon: "the PnL of cross-asset models declines more quickly over longer horizons."

###### 3.7 Pilot hypothesis

Integrated OFI is the natural single feature for H-OFI-1 (it replaces the choice among 10 levels with one frozen
weight vector, estimated on training data), so it can be used *instead of* level-1 OFI at no extra trial cost if the
lead declares it as the one feature. Cross-impact needs a second contract's data (a later purchase): **H-XI-1**,
"[quote removed: 23 words]", statistic the out-of-sample R² difference with a Diebold-Mariano test; sample several million 1-s intervals
(available from 4 months); 1 configuration per lag-horizon pair. Expect ES and MES to be nearly the same book (same
index, arbitraged within milliseconds, see section 10), so the lead-lag, if any, will be sub-second and not
reachable from the operator's location.

###### 3.8 Compute

PCA of a 10 x 10 covariance and LASSO fits: laptop, minutes.

###### 3.9 Retail evidence

CCZ's own result is the most direct evidence in this section: at a one-minute horizon OFI-based forecasts lose to the
historical mean out of sample, and the trading result excludes costs. The equity spreads they compare against are
not CME fees; on MES the fee alone is about one tick (section 0.1).

---

##### 4. Deep order-flow imbalance (Kolm, Turiel and Westray 2023)

Source: Kolm, P. N., Turiel, J. and Westray, N. [quote removed: 17 words] 33(4), 1044-1081. **Full text not obtained** (paywall;
SSRN 403). Read: the abstract on IDEAS/RePEc (`ktw2023_ideas.html`); the reimplementation and description in Lucchese,
Pakkanen and Veraart (2024, `lpv2024_predictability.txt`, section 2.3.2); and a second description in Jaddu and
Bilokon (2023, `dl_rl_lob_2023.txt`, section 2). Claims taken only from the secondary papers are labelled
"(secondary)".

###### 4.1 Core idea

Feed a neural network not the raw book (prices and sizes, which drift and are non-stationary) but the per-level order
flows of section 2, which are stationary. The abstract: [quote removed: 49 words] The forecast is a regression of future
returns at several horizons at once ("alpha at multiple horizons"), and the paper finds "that the effective horizon
of stock specific forecasts is approximately two average price changes."

###### 4.2 Equations

Inputs (Lucchese et al. section 2.3.2, restating Kolm et al.): for book event t and level l, bid and ask order flow

    bOF^(l)_t = v^(l)_{b,t}                      if p^(l)_{b,t} > p^(l)_{b,t-1}
              = v^(l)_{b,t} - v^(l)_{b,t-1}       if p^(l)_{b,t} = p^(l)_{b,t-1}
              = -v^(l)_{b,t-1}                    if p^(l)_{b,t} < p^(l)_{b,t-1}
    aOF^(l)_t = -v^(l)_{a,t-1}                    if p^(l)_{a,t} > p^(l)_{a,t-1}
              = v^(l)_{a,t} - v^(l)_{a,t-1}       if p^(l)_{a,t} = p^(l)_{a,t-1}
              = v^(l)_{a,t}                       if p^(l)_{a,t} < p^(l)_{a,t-1}
    OFI^(l)_t = bOF^(l)_t - aOF^(l)_t

(v = volume, p = price, b = bid, a = ask; the same as MLOFI per event, without summing over a clock interval.) The
network input is the last T events of all 2L flows, "a (T × 2L) array", {x_{t-τ}} = (aOF^(l)_{t-τ}, bOF^(l)_{t-τ})
for τ = 0..T-1 and l = 1..L. Lucchese et al.: [quote removed: 32 words] Jaddu and Bilokon (secondary) state that "The first ten OFI levels were used by Kolm et al."
and that performance was measured by out-of-sample R² per horizon h,

    R²_OS,h = 1 - MSE_{m,h} / MSE_{bmk,h}

with MSE_{m,h} the model's mean squared error and MSE_{bmk,h} that of a benchmark, "the average out-of-sample return
of the stock" (secondary, citing Kolm et al. page 17). R²_OS > 0 means the model beats the historical mean.

Architecture: LSTM and CNN-LSTM networks (the deepLOB architecture of Part 1 with the order-flow array entering "at
the second convolutional layer", Lucchese et al.). The weights are fit by Adam on squared error; Jaddu and Bilokon
report (secondary) a learning rate of 0.00001, batch size 256 and four hidden layers for the MLP variant [these
hyperparameters are unverified against the original].

###### 4.3 Data; one CME contract enough?

Kolm et al. used LOBSTER data for "115 stocks traded on Nasdaq" (abstract). Jaddu and Bilokon (secondary) describe
[quote removed: 18 words] So each fitted model saw four weeks of one stock. On that design, 4 months
of one CME contract's mbp-10 (about 17 weeks) is enough for roughly 12 rolling test weeks; 12 months would give
about 47. mbp-10 is the right schema (ten levels of size and price at every change); mbo is not needed.

###### 4.4 What it estimates

E[mid return over the next h events | last T events of order flow], for several h at once. It decides nothing; a
trading rule must be wrapped around it (threshold, side, size), and each wrapper is a configuration.

###### 4.5 Worked example

The input arithmetic is that of section 1.5 per level. A worked example of the output scale is more useful: if the
model's R²_OS at horizon h is 2% and the standard deviation of the h-event mid return is 1 tick, the forecasts have
standard deviation sqrt(0.02) x 1 = 0.14 tick, and their mean absolute size is about 0.14 x sqrt(2/π) = 0.11 tick
(for a normal forecast). Against the MES taker hurdle of 1.98 ticks (section 0.1) a forecast would have to be about
14 standard deviations from zero before a trade paid. This is why such forecasts are used to time or cancel passive
orders, not to cross the spread.

###### 4.6 Published results

- From the abstract: order-flow inputs beat raw-book inputs; forecastability is linked to stock characteristics
  ("'information-rich' stocks can be predicted more accurately"); the effective horizon is about two average price
  changes.
- Secondary: [quote removed: 33 words] (Jaddu and Bilokon),
  and "Kolm et al. [5] observed that price prediction accuracy falls off after six horizons".
- Lucchese et al. (2024), who reran deepOF on Nasdaq stocks with model confidence sets: [quote removed: 20 words] and the
  predictability "[quote removed: 32 words]
- Neither the abstract nor the two secondary descriptions report a cost-inclusive trading result for deepOF
  [whether the original paper contains one is unverified].

###### 4.7 Pilot hypothesis

**H-DOF-1.** A deepOF-type regression trained on the earlier part of the purchase predicts the sign of the mid change
over the next k book events (k fixed in advance, for example k = 2 average mid changes as Kolm et al. found) with
R²_OS > 0 on a later, untouched block. Statistic: R²_OS with a Diebold-Mariano test of squared errors against the
historical-mean benchmark; then the economic test, H-OFI-1's markout regression with the model forecast in place of
OFI. Sample: a predictive R² of ρ² corresponds to a forecast-outcome correlation ρ, and the t-statistic of a
correlation on n independent observations is about ρ sqrt(n); so t = 3 at R² = 1% (ρ = 0.1) needs n = 9/0.01 = 900
non-overlapping observations, and at R² = 0.1% needs 9,000 [first-order approximation that ignores estimation noise
in the coefficients, so an out-of-sample test needs more]. Four months of event-time data supply far more; the
binding sample is the economic test on fills. Trial count: architecture (1) x input depth L (1 if
fixed at 10) x horizons (1 to 6) x training window (1): 1 to 6 configurations before any trading wrapper, plus the
wrapper configurations. Training-set tuning by validation is inside the frozen pipeline and does not add to N if
the grid is declared.

###### 4.8 Compute

The deepLOB-family networks are small (Part 1 gives parameter counts). On the RTX 3050 (4 GB) an LSTM with 10-level
order-flow input of length T = 100 trains with batch 256 well inside memory; the binding limit is RAM for the event
arrays (88 million events x 20 float32 flows = 7.1 GB for 84 RTH days at the ES event rate,
`C2_OFI_examples.out` section 8), so training must stream from disk in day chunks. A rolling scheme of 12 refits
on 4 months is a guess of 1 to 3 GPU-hours per refit on the 3050 [unverified, no probe run]. If that is too slow, a
rented RTX 4090 costs $0.89 per hour and an A100 PCIe 80 GB $1.79 per hour on RunPod, and an H100 PCIe $3.29 per
hour on Lambda (1-GPU plan) (`runpod_pricing.html.txt`, `lambda_pricing.html.txt`, fetched 2026-10-21): 50 GPU-hours
would cost about $44 on a 4090, $90 on an A100 and $164 on an H100 (`C2_OFI_examples.out` section 9).

###### 4.9 Evidence at retail scale and latency

- The horizon is the problem. "approximately two average price changes", or "a few milliseconds to nearly half a second"
  in Lucchese et al., is shorter than or comparable to this program's order round trip from the operator's location (tens of
  milliseconds before any model time).
- Lucchese et al. state the practical limits plainly: "we focus on mid-to-mid returns, which are not tradable in
  practice"; [quote removed: 75 words]
- The one retail-style attempt found (Jaddu and Bilokon 2023, OFI features in a Kolm-style model feeding RL agents
  on CFDs: FX, DE40, FTSE 100, gold) is a negative result: [quote removed: 40 words] They had "Only ten weeks of order flow imbalance data" per instrument.

---

##### 5. Queue imbalance and trade-flow features

###### 5.1 Queue imbalance (Gould and Bonart 2016)

Source: Gould, M. D. and Bonart, J. (2016), [quote removed: 16 words] arXiv 1512.03492v1 (`gould_bonart2016_qi.pdf/.txt`).

**(1) Idea.** Compare the sizes of the best bid and best ask queues. When the bid queue is much larger than the ask
queue, the next mid move is more likely up (the ask queue is more likely to be depleted first). This is the simplest
order-book predictor and the one with the most direct use for a passive order: a resting bid at the front of a small
bid queue facing a large ask queue is likely to be filled just before the price drops.

**(2) Equations.** Queue imbalance (Gould-Bonart eq. 7):

    I(t) = (n_b(b_t, t) - n_a(a_t, t)) / (n_b(b_t, t) + n_a(a_t, t)),   I ∈ [-1, 1]

with n_b(b_t, t) the volume at the best bid price b_t and n_a(a_t, t) the volume at the best ask a_t. The predictor of
the direction of the next mid move y (1 = up, 0 = down) is a logistic regression

    P(y = 1 | I) = 1 / (1 + exp(-(x_0 + I x_1)))

with x_0 and x_1 fitted by maximum likelihood (the formula appears in the arXiv text as "1 + e^{-(x0 + Ix1)}"). They
also fit local (kernel) logistic regressions. Derivation sketch [standard, not from the paper]: if each queue is
depleted at a rate proportional to the opposite side's pressure, the chance the ask empties first rises with n_b /
(n_a + n_b) = (1 + I)/2, which is why a monotone S-shaped function of I is the natural first model; Stoikov's
microprice (C2_LOB.md section 5) turns the same idea into a price estimate.

**(3) Data.** Best-queue sizes at the moment before each mid change. mbp-1 is enough; mbp-10 contains it. Their data:
"10 liquid stocks on Nasdaq". One CME contract over 4 months gives tens of thousands of mid changes or more: ample.

**(4) Estimates.** P(next mid move is up | I).

**(5) Worked example** (`C2_OFI_examples.out` section 4, with illustrative coefficients x_0 = 0, x_1 = 2): bid queue
40, ask queue 10: I = 30/50 = 0.6, P(up) = 1/(1 + e^{-1.2}) = 0.769. Reversed (10 vs 40): 0.231. Equal queues: 0.5.
The paper's own example: "[quote removed: 20 words]"

**(6) Results.** [quote removed: 30 words] and
probabilistic predictions improve "by about 20–30% for large-tick stocks and about 2–6% for small-tick stocks."
MES/ES are large-tick, so the stronger number is the relevant one, with the caveat that these are 2014 Nasdaq
stocks. The prediction is of the *next* mid move, whenever it comes; it says nothing about how soon.

**(7) Pilot hypothesis. H-QI-1.** For the pilot's simulated 1-lot passive fills, the 1 s and 10 s markouts are
monotone in the queue imbalance on the order's own side at the time of the fill (fills when the own-side queue was
small relative to the opposite queue have worse markouts). Statistic: slope of markout on signed I_j with
Newey-West t, or the difference between top and bottom terciles. Sample as H-OFI-1 (about 400 to 1,600 fills per
tercile for 0.2 to 0.1 tick differences at 1-tick markout standard deviation). Trial count: 1 per markout horizon
fixed in advance. A cheaper companion that needs no fills at all: **H-QI-0**, logistic regression of the next mid move
on I across all mid changes in the test block; statistic: out-of-sample AUC against 0.5. With 2,000 events per class,
an AUC of 0.55 gives z = 5.5 and 0.52 gives z = 2.2 (Hanley-McNeil approximation, `C2_OFI_examples.out` section 7);
this replicates Gould and Bonart on a CME contract and costs 1 trial.

**(8) Compute.** Logistic regression on one feature: seconds.

**(9) Retail evidence.** Gould and Bonart themselves stress simplicity, not tradability: the methods "are extremely
simple to implement and outperform our simple null model by a considerable margin". Stoikov and Waeber (2016,
section 9.1) give the most useful retail-latency evidence for this exact feature: it still saves execution cost at
100 ms and at 1 s, but less.

###### 5.2 Trade-flow features

Trade imbalance (signed traded volume over an interval: buyer-initiated minus seller-initiated) is the older measure.
CKS tested it directly (section 4.1 of CKS): [quote removed: 16 words] and when both are included [quote removed: 19 words] The Aït-Sahalia, Fan, Xue and Zhou (2022) predictor set (section
6) mixes trade variables (TxnImbalance, PastReturn) with book variables (LobImbalance) and reports that
"TxnImbalance, PastReturn, LobImbalance are almost always used" by LASSO. For this program trade-flow features come
free with mbp-10 (`action = T` rows carry side and size) or with tbbo, so they belong in any feature set as a
control, not as a separate method.

---

##### 6. Gradient-boosted trees (XGBoost, LightGBM) on OFI features

Sources: Chen, T. and Guestrin, C. (2016), "XGBoost: a scalable tree boosting system", KDD; arXiv 1603.02754v3
(`xgboost_chen_guestrin2016.pdf/.txt`). Ke, G. et al. (2017), "LightGBM: a highly efficient gradient boosting
decision tree", NeurIPS (`lightgbm_ke2017.pdf/.txt`). Evidence: Aït-Sahalia, Fan, Xue and Zhou (2022), NBER w30366
(`afxz2022_hf_predictable.pdf/.txt`); Wang (2025), arXiv 2506.05764 (`crypto_lob_gbdt_2025.txt`); Wang (2025b),
arXiv 2509.22985 (`liq_withdraw_ml_2025.txt`).

###### 6.1 Core idea

A boosted tree model is a sum of many small regression trees. Each new tree is fitted to the errors left by the trees
before it. Trees capture thresholds and interactions automatically (for example "OFI matters only when the spread
is one tick and the own queue is small") that a linear model on OFI misses. The program has used LightGBM before on
1-minute bars; here the inputs would be event-time or second-level order-flow features.

###### 6.2 Equations (XGBoost paper, eqs. 2, 4, 5, 6)

Prediction for observation i with K trees: ŷ_i = sum_{k=1}^{K} f_k(x_i), each f_k a tree that maps x to a leaf j and
returns that leaf's weight w_j. The regularized objective (eq. 2):

    L(φ) = sum_i l(ŷ_i, y_i) + sum_k Ω(f_k),    Ω(f) = γT + (1/2) λ ||w||²

with l a differentiable convex loss, T the number of leaves in the tree, γ the cost per leaf and λ the L2 penalty
on leaf weights. At boosting step t, with g_i and h_i the first and second derivatives of the loss with respect to
the previous prediction, a second-order Taylor expansion gives (eq. 4)

    L̃^(t) = sum_{j=1}^{T} [ (sum_{i∈I_j} g_i) w_j + (1/2)(sum_{i∈I_j} h_i + λ) w_j² ] + γT

where I_j is the set of observations falling in leaf j. Minimizing each quadratic in w_j gives the optimal leaf
weight and the tree's score (eqs. 5, 6):

    w*_j = - (sum_{i∈I_j} g_i) / (sum_{i∈I_j} h_i + λ)
    L̃^(t)(q) = -(1/2) sum_j (sum_{i∈I_j} g_i)² / (sum_{i∈I_j} h_i + λ) + γT

The score is used to choose splits greedily. For squared loss l = (1/2)(ŷ - y)², g_i = ŷ_i - y_i and h_i = 1.
LightGBM optimizes the same kind of objective but speeds up the split search with two techniques the paper names:
"Gradient-based One-Side Sampling (GOSS) and Exclusive Feature Bundling (EFB)" (keep all large-gradient rows and a
sample of small-gradient rows; bundle features that are rarely non-zero together), plus histogram binning.

###### 6.3 Worked example (`C2_OFI_examples.out` section 5)

Squared loss, a leaf with three observations whose residuals ŷ - y are -0.5, -0.2, +0.1 tick (the current model is
too low on the first two): G = -0.6, H = 3, λ = 1. Leaf weight w* = -(-0.6)/(3 + 1) = **+0.15 tick** (the leaf
raises the prediction by 0.15, less than the mean residual of 0.2 because λ shrinks it), and the leaf's objective
contribution is -(1/2)(0.36)/4 = -0.045. With λ = 0 the weight would be 0.2, the plain mean: λ is a shrinkage
towards zero that matters most in small leaves.

###### 6.4 Data; one CME contract enough?

Any feature table: OFI and MLOFI over several look-back windows, queue imbalance, spread, depth, trade imbalance,
recent returns, time of day. mbp-10 for one contract supplies all of them. Trees need many observations per leaf; 4
months of 1-second or event-time rows (millions) is ample for fitting, and the limiting factor is again the weak
signal, not the row count.

###### 6.5 What it estimates

E[y | x] for a chosen label y (section 8), or P(class | x) for classification.

###### 6.6 Published results, including null ones

- **Trees add little over a linear model.** Aït-Sahalia et al. (2022), S&P 100 stocks, January 2019 to December
  2020, a horse race of OLS, ridge, LASSO, FarmPredict, random forests, gradient boosted trees and small neural
  networks: [quote removed: 32 words] same paper finds large out-of-sample predictability over very short horizons: [quote removed: 19 words] Two caveats.
  First, its return is [quote removed: 16 words] (their eq. 2.4 and section 7.3), so part of what is predicted is whether the next trades print at the
  bid or the ask, which a taker cannot capture [this interpretation is mine, from the definition]. Second, the
  predictability is very short-lived (section 9).
- Crypto (BTC/USDT, Bybit, horizons 100 ms to 1 s; a single-author working paper): [quote removed: 19 words]
  comparing logistic regression and XGBoost with DeepLOB. No cost-inclusive trading test was found in it.
- Nasdaq MBO, one hour of seven stocks, forecasting a liquidity-withdrawal index (not returns): [quote removed: 30 words]
- No published study of LightGBM or XGBoost on OFI features for CME futures was found (two WebSearch queries and two
  arXiv API queries; `work/C2_OFI/C2_OFI_arxiv_*.xml`). This is a search gap, not evidence of absence.

###### 6.7 Pilot hypothesis

**H-GBT-1.** A LightGBM model on a frozen feature list (integrated OFI over 3 look-backs, queue imbalance, spread,
depth, trade imbalance, last 3 mid changes, time of day) predicts the 10 s markout of a passive fill better than the
linear H-OFI-1 regression. Statistic: Diebold-Mariano test on squared markout errors in the test block, then the
economic test (does excluding the worst predicted decile of fills raise the mean markout by more than fees allow).
Sample: as H-OFI-1, at least about 1,500 test-block fills. Trial count: one per frozen hyperparameter set; if a grid
is searched on validation data inside the pipeline, the lead decides whether the grid counts as one configuration
or as its size (V43 says every configuration counts; a 3 x 3 grid of depth x learning rate is 9). The evidence above
(trees about equal to LASSO) argues for declaring the linear model as primary and the trees as one secondary
configuration.

###### 6.8 Compute

LightGBM on a few million rows by 20 to 40 features trains in seconds to minutes on 10 CPU threads; memory is
the feature table (about 84 days x 23 h x 3,600 = 7 million 1-s rows x 40 float32 = 1.1 GB for 4 months of near-24-hour trading). The
GPU is not needed. Event-time tables are larger (section 4.8): stream or subsample.

###### 6.9 Retail evidence

None found that is cost-inclusive on futures. The best large study (Aït-Sahalia et al.) finds the edge is in the
first milliseconds and that trees do not beat LASSO by much; both points cut against a slow trader.

---

##### 7. Contemporaneous versus predictive R-squared

This is an evaluation method, not a model, but it decides how to read every number above.

###### 7.1 Core idea

A contemporaneous regression (ΔP over [t-1, t] on OFI over [t-1, t]) measures how prices are *formed*: it is high
partly by construction, since the events that move the price are counted in OFI. A predictive regression (ΔP over
[t, t+1] on OFI over [t-1, t]) measures what a trader could *know in advance*. Only the second matters for trading,
and it is usually one or two orders of magnitude smaller.

###### 7.2 Equations and a short derivation (assumptions stated)

Assume the CKS relation holds exactly with noise independent of past flow:

    ΔP_k = β OFI_k + ε_k,   ε_k independent of OFI_{k-1},   Var(ΔP_k) = β² Var(OFI) + σ²_ε
    contemporaneous R²_c = β² Var(OFI) / Var(ΔP)

and assume OFI is autocorrelated with lag-1 correlation ρ (order flow is persistent because large orders are split).
Then Cov(ΔP_k, OFI_{k-1}) = β Cov(OFI_k, OFI_{k-1}) = β ρ Var(OFI), so the predictive R² of a regression of ΔP_k on
OFI_{k-1} is

    R²_pred = Corr(ΔP_k, OFI_{k-1})² = β² ρ² Var(OFI)² / (Var(OFI) Var(ΔP)) = ρ² R²_c

**Under these assumptions the predictive R² is the contemporaneous R² times the squared autocorrelation of the flow.**
With R²_c = 0.65 (CKS) and ρ = 0.1, R²_pred = 0.0065; with ρ = 0.05, 0.0016; with ρ = 0.2, 0.026
(`C2_OFI_examples.out` section 2). CKS report that at 10 s "the autocorrelations at a timescale of 10 seconds are
small and quickly vanish". Predictability beyond this bound must come from something else (queue imbalance,
nonlinear book state, trade-sign persistence), which is what the deep and tree models try to extract.

###### 7.3 What the literature reports on each side

| Quantity | Value | Source |
|---|---|---|
| Contemporaneous R², best-level OFI, 10 s, 50 NYSE stocks 2010 | 65% | CKS |
| Contemporaneous R², integrated OFI, 1 min, 100 Nasdaq stocks 2017-2019 | 87.14% (in sample) | CCZ Table 3 text |
| Predictive out-of-sample R², next 1-min return, own or integrated OFI | -0.37 / -0.36 (negative) | CCZ Table 8 |
| Predictive out-of-sample R², next 5-s return (trade-price based), S&P 100 2019-2020 | median about 10% | Aït-Sahalia et al. |
| Same, after a 10 ms data delay (INTC, 5 s horizon) | 14% falls to 2.5% | Aït-Sahalia et al. section 6.2 |

###### 7.4 Worked example: from R² to a trading hurdle

If the forecast explains a fraction R² of the variance of the next-horizon mid move with standard deviation σ, the
forecast's own standard deviation is sqrt(R²)·σ and its mean absolute value is sqrt(R²)·σ·sqrt(2/π) for a normal
forecast. With σ = 1 tick: R² = 1% gives a mean |forecast| of 0.080 tick; 5% gives 0.178; 20% gives 0.357
(`C2_OFI_examples.out` section 3). The MES taker hurdle is 1.976 ticks. Even a 20% R² at a horizon where the mid
moves about 1 tick leaves the typical forecast at a sixth of the hurdle, and only rare extreme forecasts could pay.
A longer horizon raises σ (more ticks of movement to forecast) but, by 7.3, R² falls fast with horizon.

###### 7.5 Pilot use and N

Every candidate hypothesis above should report both numbers: the contemporaneous fit (a data sanity check that costs
no trial and should reproduce CKS's linearity on the contract) and the predictive or markout test (the one that
counts in N). Declaring the contemporaneous check as diagnostic, not as a hypothesis, keeps it out of N.

###### 7.6 Compute

None beyond the regressions.

###### 7.7 Evidence

Covered in 7.3. The negative result is the main one: CCZ's out-of-sample R² for the next minute is below zero for
every OFI model.

---

##### 8. Label design at horizons that beat costs

Sources: López de Prado (2018), Advances in Financial Machine Learning, chapter 3 (book not fetched); described in the
mlfinpy library documentation (`mlfinpy_labelling.rst.txt`, a secondary source that cites the book). Lucchese et al.
(2024) section 3 and A.6 for event-time labels and their practical limits.

###### 8.1 The three label families, in plain words

1. **Fixed (clock) horizon.** Label = sign (or value) of the return from t to t + h seconds, with a dead band ±τ
   labelled 0. Simple, but the same h means very different things in quiet and busy periods, and it ignores the
   path (a trade stopped out at t + 2 s still gets the t + 10 s label).
2. **Event-time horizon.** Label = return over the next k book events or k mid changes (DeepLOB, Kolm et al.,
   Lucchese et al.). Comparable across activity levels, but the clock duration is random. Lucchese et al.: [quote removed: 23 words]
3. **Triple barrier.** Label = which of three barriers is touched first: an upper return barrier (+1), a lower one
   (-1), or a time limit (0). The mlfinpy documentation: [quote removed: 27 words] and the
   barriers can be set "dynamically ... for each observation based on their given volatilities". The same page says
   of fixed-horizon labels that they [quote removed: 16 words]

###### 8.2 Equations

Fixed horizon (mlfinpy, citing AFML): r_{t0,t1} = p_{t1}/p_{t0} - 1, and L = -1 if r < -τ, 0 if |r| <= τ, +1 if
r > τ.

Tradeable versions (this section's recommendation, not from a paper). For a taker buy at time t: entry at the ask
A_t, exit at the bid B_{t+h}, so the tradeable return in ticks is

    R^taker_{t,h} = (B_{t+h} - A_t)/δ - f,   f = fee per round turn in ticks (0.976 for MES, 0.302 for ES)

and for a passive buy that fills at the bid B_t and is marked at the mid M_{t+h}, the markout is

    R^maker_{t,h} = (M_{t+h} - B_t)/δ - f/2.

Lucchese et al. make the same point: [quote removed: 30 words]

Triple barrier with costs: upper barrier at B_{t+s} >= A_t + (f + g)δ for a target net gain g, lower barrier at
B_{t+s} <= A_t - Lδ for a loss limit L, vertical barrier at s = H.

###### 8.3 Worked example (MES taker)

Buy at the ask 5000.25. With f = 0.976 tick and target g = 1 tick net, the upper barrier needs the bid to reach
5000.25 + ceil(1.976) ticks = 5000.75 (2 ticks above entry: net 2 - 0.976 = 1.024 ticks = $1.28). A 4-tick loss
limit puts the lower barrier at a bid of 4999.25 (net -4.976 ticks = -$6.22). Vertical barrier 60 s. Breakeven
hit rate for the upper barrier, if every trade ends at one of the two price barriers: p x 1.024 = (1 - p) x 4.976,
so p = 4.976 / 6.0 = 82.9%. A model has to be right four times out of five in this design before costs are
covered; with symmetric 2-tick barriers (upper at +2, lower at -2: net +1.024 / -2.976) the breakeven is
2.976/4.0 = 74.4%. These hit rates are far above the accuracy of any published order-book model at
multi-second horizons (Part 1, section 4; Gould-Bonart's next-move classifier is about the next tick, not the next
two). Arithmetic: (2 - 0.976) = 1.024; (4 + 0.976) = 4.976; 4.976/(1.024 + 4.976) = 0.829.

###### 8.4 Data and whether one contract is enough

All three labels can be built from mbp-1 or mbp-10 alone. The passive-order label (markout of a fill) needs a fill
model, which mbp-10 supports only with a queue-position assumption; mbo supports it directly (order ids, so the
simulated order's place in the queue can be tracked). This is the main reason the pilot schema choice matters for
this section.

###### 8.5 Pilot use and N

The pilot's own outputs are labels already: 1/10/60 s markouts of a simulated passive fill are R^maker at h = 1, 10,
60 s. Each label definition (horizon, barrier pair) used in a test is a configuration. Overlapping labels (a 60-s
label computed every second overlaps 59 neighbours) require purged and embargoed cross-validation, which V43 already
mandates; the embargo should be at least the label horizon (60 s for the 60-s markout).

###### 8.6 Compute and evidence

Label construction is a pass over the data: laptop, minutes. Evidence that triple-barrier labels improve
out-of-sample trading results on order-book data was not found in the fetched sources; the mlfinpy page argues for
the method but reports no test. The honest statement is that label choice changes what is being predicted, and the
only label that matches this program's trade is the cost-adjusted markout of a 1-lot passive fill.

---

##### 9. Decay of predictive power with horizon and latency: what is left after 50 to 100 ms

###### 9.1 The evidence, source by source

1. **Aït-Sahalia, Fan, Xue and Zhou (2022), S&P 100 stocks, 2019-2020.** The most direct measurement found.
   [quote removed: 22 words] Delay test (INTC, 5-s horizon, delays 0.1 ms to 5 s): [quote removed: 42 words] By horizon: [quote removed: 23 words] The R² values at 30 ms and 100 ms delay are in their
   Figure 14, which was not read numerically from the PDF; the text says the decrease is monotone, so they are below
   2.5% [exact values unverified].
2. **Stoikov and Waeber (read from the 16 September 2015 SSRN version), 5-year US Treasury notes on eSpeed (cash, not futures), July 2010, Level I.** An
   execution use (sell one lot within a horizon T, using top-of-book imbalance I_t = B_t/(A_t + B_t)), with latency
   L explicitly in the model. Table 1, savings over TWAP "expressed as percentages of the minimum bid ask spread"
   (the values are fractions: 0.32 means about a third of a spread, as the text says):

   | T (trade frequency) | L = 1 ms | L = 100 ms | L = 1000 ms | L = 5000 ms |
   |---|---|---|---|---|
   | 10 s | 0.20 | 0.17 | 0.11 | 0.05 |
   | 1 min | 0.32 | 0.26 | 0.17 | 0.07 |
   | 5 min | 0.33 | 0.35 | 0.18 | 0.07 |

   At 100 ms the imbalance signal still saves 0.26/0.32 = 81% of what it saves at 1 ms for a once-a-minute trader.
   This is the key distinction for this program: **as an execution aid for a trade you were going to make anyway,
   much of the signal survives 100 ms; as a standalone alpha, almost none does** (item 1). Their own words: "the
   advantage of observing the limit order book can dissipate quickly as execution latency increases."
3. **Lehalle and Mounjid (arXiv 2016, v1 2 October 2016), NASDAQ OMX Nordic labelled transactions plus a control model.** [quote removed: 39 words] and in the numerical results
   "The latency cost increases exponentially with the latency factor τ". Also: [quote removed: 42 words]
4. **Lucchese, Pakkanen and Veraart (2024).** Predictable horizons of "a few milliseconds to nearly half a second,
   depending on the stock".
5. **Takahashi (2025), ES 2008-2013, 1-s structural VAR.** "Impulse responses indicate that shocks dissipate almost
   entirely within a second."
6. **Kolm et al. (2023).** Effective horizon "approximately two average price changes" (abstract).

###### 9.2 Plain-words answer

After 50 to 100 ms of total delay (a retail-to-Aurora round trip plus processing), the directional forecasting
power of order-flow features at second-scale horizons is mostly gone: on the one dataset that measured it, a 10 ms
delay removes about 80% of the out-of-sample R². What remains usable is the slower, smaller part: the tendency of
the queue that is much smaller to be depleted first, which helps decide *whether to keep a passive order in the
queue* or *when to execute a trade already decided*, and which Stoikov and Waeber find still worth about 80% of its
1-ms value at 100 ms for an execution problem.

###### 9.3 Pilot hypothesis

**H-LAT-1.** The predictive value of queue imbalance for the 10 s markout of a passive fill (H-QI-1's slope) is
still positive when the imbalance is measured 100 ms before the fill instead of at the fill. Statistic: the H-QI-1
slope computed with I_{t-100ms}; one-sided t > threshold set by the lead. This directly measures what a 100 ms trader
can still use. Sample as H-QI-1. Trial count: 1 per delay value; testing 0, 50, 100 and 250 ms adds 4, of which only
the 100 ms (or the measured latency of the account) should be the declared test, the rest diagnostics.
Practical note: Databento's `ts_recv` and `ts_event` (nanoseconds, in the mbp-10 schema) let the pilot apply any
delay exactly.

###### 9.4 Compute

Recomputing features with a lag is a shift; laptop.

---

##### 10. Latency races and sniping (Budish, Cramton and Shim 2015; Aquilina, Budish and O'Neill 2022; Cartea and Sánchez-Betancourt)

###### 10.1 Budish, Cramton and Shim (2015), "The high-frequency trading arms race"

Read from the NBER conference version of 17 September 2013 (`bcs2013_nber.pdf/.txt`); the QJE 2015 version (130(4),
1547-1621) could not be fetched (both the Chicago Booth and Cramton links returned HTML pages). Numbers may differ
slightly in the published version.

**Idea.** ES and SPY track the same index. At human time scales they are almost perfectly correlated; at
millisecond scales the correlation collapses, because each trades in its own continuous order book and one updates
first. [quote removed: 21 words]" When ES jumps, resting quotes in SPY become stale for a few milliseconds, and fast traders race to
hit them: "[quote removed: 38 words]"

**Equations (model section, eqs. 6.1 to 6.4 of the 2013 version).** A liquidity provider quotes spread s. Fundamental
traders arrive at rate λ_fund and pay s/2 each. The public signal jumps at rate λ_jump by J. If |J| > s/2 the N - 1
snipers and the provider race; the provider loses with probability (N-1)/N and then loses J - s/2. Zero profit for
the provider, with c_speed the cost of speed per unit time:

    λ_fund · s/2 - λ_jump · Pr(J > s/2) · E(J - s/2 | J > s/2) · (N-1)/N = c_speed        (6.1)
    λ_jump · Pr(J > s/2) · E(J - s/2 | J > s/2) · 1/N = c_speed                           (6.2)
    ⇒ λ_jump · Pr(J > s/2) · E(J - s/2 | J > s/2) = λ_fund · s/2                          (6.4)

Eq. 6.4 says the spread is set so that what liquidity providers earn from fundamental traders exactly pays for what
they lose to snipers. In the paper's words, [quote removed: 20 words]

**Worked example: a slow maker (this program) never wins the race.** Replace (N-1)/N by 1. On a 1-tick-spread
contract the passive order earns half the spread, 0.5 tick, against the mid when filled by a fundamental trader, and
loses J - 0.5 tick when sniped after a jump of J ticks; it also pays half the round-turn fee per fill. If a fraction
π of fills are snipes, the net per fill is (1 - π)·0.5 - π·(J - 0.5) - f/2 = 0.5 - πJ - f/2. Break-even π = (0.5 -
f/2)/J (`C2_OFI_examples.out` section 10):

| Contract | f/2 (ticks) | Break-even toxic share, J = 1 tick | J = 2 ticks |
|---|---|---|---|
| MES | 0.488 | 1.2% | 0.6% |
| ES | 0.151 | 34.9% | 17.4% |

On MES a slow passive order breaks even only if fewer than about 1 in 80 of its fills are picked off after a
1-tick jump. The pilot's 1 s markout distribution measures π directly (the share of fills followed within 1 s by a
mid move of a full tick against the order).

**Results.** [quote removed: 20 words] ES-SPY arbitrage duration fell "from a median of 97ms in 2005 to a median of 7ms in
2011", while profitability per opportunity stayed "at a median of about 0.08 index points per unit traded", with
"on average about a thousand such arbitrage opportunities per day in ES-SPY". Light alone needs "roughly 4
milliseconds to travel between Chicago (where ES trades) and New York".

###### 10.2 Aquilina, Budish and O'Neill (2022), "Quantifying the high-frequency trading 'arms race'"

QJE 137(1); read from NBER w29011 (`abo2022_quantifying_race.pdf/.txt`). London Stock Exchange message data for
FTSE 100 stocks, which include failed attempts, so races can be seen directly. [quote removed: 39 words] "races constitute
roughly one-third of price impact and the effective spread", and [quote removed: 19 words] "a bit more than half a tick". For a retail trader with tens of
milliseconds of latency, races are decided three to four orders of magnitude faster than it can react; every race
involving its resting order is lost.

###### 10.3 Cartea and Sánchez-Betancourt on latency

Sources: Cartea, Á. and Sánchez-Betancourt, [quote removed: 20 words] 12(1) 254-294, read as chapter 3 of Sánchez-
Betancourt's Oxford DPhil thesis "Uncertain Execution in Order-Driven Markets" (2021, `ora_ceba987f.pdf/.txt`);
and Cartea, Jaimungal and Sánchez-Betancourt, "Latency and liquidity risk" (arXiv 1908.03281,
`cjs_latency_liquidity_risk.txt`; published version on ORA, `ora_b14aafdb.txt`).

**Idea.** For a liquidity taker, latency creates a "moving target problem": [quote removed: 22 words] They define latency broadly as
the sum of four delays (exchange streams data; trader receives and decides; trader sends; exchange receives and
processes) and, for a fill-or-kill order sent against the quote seen at t_0 and processed at t_4, "our measure of
latency is t_4 − t_0". The optimal strategy adds a price "discretion" to each marketable limit order, trading off
the cost of walking the book against the target fill ratio; the control problem is solved via FBSDEs [quote removed: 25 words]

**Results (USD/JPY, two proprietary traders, December 2016 to March 2017).** Fill ratios of about 80% to 90%;
unfilled trades cluster in high volatility [quote removed: 16 words] Mapping latency to fill ratio with 50 "clones" of trader 1 with latencies of 0 to 50
ms: [quote removed: 22 words]",
and trader 1's naive strategy implied a latency of 27 ms (90% fill ratio). With the latency-optimal strategy, mean
daily fill rose to "between 98.9% and 99.5%" from 91.0%. The cost of chasing a missed trade with a market order 20
ms or 100 ms later was 2.33 and 2.88 ticks for trader 1 (USD/JPY ticks of 10^-3 JPY). The "shadow price of latency"
conclusion: trader 1 [quote removed: 18 words]

**Relevance.** This is the taker side of the same problem the pilot measures on the maker side: at tens of
milliseconds, a non-trivial share of intended trades fails or fills worse, and the effect concentrates in volatile
moments. Data: their method needs the trader's own order timestamps and the book (mbp-10 or mbo) at those times;
the pilot can reproduce the "clone" mapping on MES by replaying hypothetical marketable orders at delays of 0 to 100
ms against the recorded book.

###### 10.4 Pilot hypotheses from this section

- **H-SNIPE-1.** Among simulated passive fills, the share followed within 1 s by a full-tick adverse mid move exceeds
  the MES break-even of 1.2% (section 10.1). Statistic: binomial test of the observed share against 1.2%; sample:
  with a true share of 5%, 400 fills give a standard error of 1.1 percentage points, ample. Trial count: 1. A
  rejection in the expected direction is a *negative* result for passive MES strategies and saves later trials.
- **H-LATFILL-1.** A replayed marketable limit order at the observed best quote fills less often as the assumed
  latency rises from 0 to 100 ms (Cartea-Sánchez-Betancourt mapping). This is a diagnostic curve, not an alpha test;
  it should be reported, not counted.

###### 10.5 Compute

Replays over the recorded book: laptop.

---

##### 11. Post-publication results and decay

What was found:

- **The contemporaneous relation has not decayed.** CKS (NYSE TAQ, April 2010): average R² 65% at 10 s. CCZ (Nasdaq,
  2017-2019): best-level OFI explains "71.16%" in sample at 1 min, integrated OFI 87.14%. This is expected: it is a
  mechanical price-formation relation, not an anomaly.
- **Very-short-horizon predictability persists after publication but lives at milliseconds.** Gould and Bonart (2014
  data) and Aït-Sahalia et al. (2019-2020 data) both find it; the later paper finds 80% of it in the last 10 ms.
- **Arbitrage-type edges persist but the speed bar rises.** BCS: ES-SPY opportunity durations fell from 97 ms to 7 ms
  over 2005-2011 while profit per opportunity stayed roughly constant, "it just continually raises the bar for
  capturing them".
- **One-minute OFI forecasts already fail out of sample** in 2017-2019 equities (CCZ Table 8, negative R²), with a
  trading test that excludes costs.
- **Retail forward test failed** (Jaddu and Bilokon 2023): profitable backtest with retail costs, failed forward test
  because of processing delays.

What was not found: no study that measures the decay of an OFI or queue-imbalance *trading* signal before and after
its publication (in the style of McLean and Pontiff for monthly anomalies). Absent that, the evidence above reads as
"the signal did not disappear; it moved to time scales this program cannot reach".

---

##### 12. Evidence on futures specifically

| Market | What was found | Source (saved file) | Bearing on this program |
|---|---|---|---|
| CME E-mini S&P 500 (ES), 2008-2013 | OFI built from CME BBO files exactly as CKS; "On average, 45 events occur per second, each averaging 15 contracts"; spread at the minimum tick (mean 0.25 points); depth mean 0.63 thousand contracts; "both price and flow impacts are significant at the one-second horizon"; "shocks dissipate almost entirely within a second"; news announcements raise price impact | Takahashi 2025, arXiv 2508.06788v2 (`emini_ofi_2025.txt`) | Confirms the CKS mechanics on ES; one-second shock decay means no exploitable lag at 50 to 100 ms |
| ES versus SPY, 2005-2011 | Correlation collapse below 10 ms; ES leads; arbitrage windows 97 ms (2005) to 7 ms (2011) | BCS 2013 (`bcs2013_nber.txt`) | Any MES/ES lead-lag is a millisecond race |
| CME ES Level II, 2016; CME Eurodollar Level 1, 2018; Eurex Bund 2022 | Deep-model results | Part 1, C2_DeepLOB.md sections 5.1 to 5.3 | See Part 1 |
| US Treasuries (cash, eSpeed, 5-year notes, 2010) | Top-of-book imbalance predicts the next price move and saves about a third of the spread in execution at 1 ms latency; 0.26 of a spread at 100 ms; "this trading signal is hardly a secret in the 5 year US treasuries market" | Stoikov and Waeber 2016 (`ssrn2661618_treasury.txt`) | Cash, not futures, but the closest Treasury evidence; supports the execution-aid use, not alpha |
| US Treasury futures (ZN etc.) | Smales (2013) "Bond futures and order imbalance" (JIFMIB 26) and Fleming et al. (2018) on BrokerTec are cited by other papers | Pointers only, not fetched [unverified] | Gap |
| Crude oil (CL) | No OFI or queue-imbalance predictability study found; one 2025 Lakehead master's thesis on order-book curvature and volatility in crude futures (search result, not fetched) [unverified] | none | Gap |
| CSI 300 index futures (China), 500 ms snapshots | OFI impact modelled as an Ornstein-Uhlenbeck shock; "horizon-dependent heterogeneity" and "regime-dependent dynamics in the memory and forecasting power of order flow imbalance" | arXiv 2505.17388 (`csi300_ofi_2025.txt`) | Different market structure (snapshot data); weak transfer |
| NSE Nifty futures, September 2018 | Hawkes models forecast OFI itself (not returns) | arXiv 2408.03594 (`hawkes_ofi_forecast_2024.txt`) | Forecasting the flow is possible; says nothing about tradable returns |

Searches run for futures-specific OFI evidence: 4 WebSearch queries (E-mini, Treasury, crude, latency decay) and 2
arXiv API queries. The CME gap for Treasuries and crude is real in what this worker could reach.

---

##### 13. Verdicts (use / maybe / skip for this program)

Verdicts are this worker's recommendation to the lead; the lead decides.

| Method | Verdict | Reason |
|---|---|---|
| OFI, level 1 (CKS 2014) | **Use** as a feature and as a data check | Costs nothing to compute from mbp-10; its contemporaneous linearity is a sanity test of the purchased data; as a 1-s pre-fill feature it is the obvious first test of adverse selection of passive fills (H-OFI-1). Not a standalone signal: contemporaneous only. |
| Multi-level OFI (XGH 2018) | **Maybe** (fold into integrated OFI) | Better contemporaneous fit with ridge, especially for large-tick books; on its own it adds trials without a separate trading use. |
| Integrated OFI (CCZ 2023) | **Use** as the single depth-normalized flow feature | One frozen PCA weight vector replaces a choice among ten levels, which saves trials. |
| Cross-impact (CCZ 2023) | **Skip** for the one-contract pilot; maybe later | Needs a second contract's book; one-minute forecasts were negative out of sample even in the paper; ES/MES lead-lag is a microsecond-to-millisecond race (BCS, ABO). |
| Deep OFI (Kolm et al. 2023) | **Skip** for now; maybe after a positive H-OFI-1/H-QI-1 | Effective horizon about two price changes (milliseconds to half a second); no cost-inclusive result seen; the only retail-style replication failed in forward test because of processing delay; GPU training is feasible but adds architecture and horizon trials. Full text not read. |
| Queue imbalance (Gould-Bonart 2016) | **Use** | Simplest and most robust feature for the passive-order decision on a large-tick contract; the only feature with published evidence (Stoikov-Waeber) of retaining most of its value at 100 ms latency in an execution use. H-QI-0 replicates it on CME data for 1 trial. |
| Trade-flow features | **Use** as controls only | CKS: trades add little once OFI is in; free in mbp-10. |
| Gradient-boosted trees on OFI features | **Maybe** (one secondary configuration) | Program already runs LightGBM; Aït-Sahalia et al. find trees add little over LASSO at high frequency; declare the linear model primary. |
| Predictive vs contemporaneous R² discipline | **Use** (mandatory reporting) | Prevents reading 65-87% contemporaneous R² as forecastability; R²_pred = ρ²R²_c under the linear AR(1) assumptions of 7.2. |
| Labels | **Use** cost-adjusted markouts of a 1-lot passive fill (the pilot's outputs) as the label; triple barrier only for a taker test | Mid-to-mid labels are not tradable; MES taker barriers need 74-83% hit rates (8.3). |
| Latency-decay measurement (H-LAT-1) | **Use** | The single most decision-relevant measurement for a tens-of-milliseconds trader, and cheap given nanosecond timestamps. |
| Sniping share (H-SNIPE-1) | **Use** | Directly tests whether passive MES can break even (1.2% toxic-fill ceiling); a likely negative that would save trials. |
| Any taker strategy on MES driven by order-flow forecasts | **Skip** | Hurdle about 2 ticks; published predictability is a fraction of a tick and gone within tens of milliseconds. |

###### 13.1 Candidate hypotheses and their trial cost (for the lead)

| ID | Test | Trials if horizons fixed in advance | If all three markout horizons |
|---|---|---|---|
| H-QI-0 | Queue imbalance predicts next mid move on the CME contract (AUC > 0.5) | 1 | 1 |
| H-OFI-1 | Pre-fill signed integrated OFI predicts 10 s passive-fill markout | 1 | 3 |
| H-QI-1 | Own-side queue imbalance predicts passive-fill markout | 1 | 3 |
| H-LAT-1 | H-QI-1 still holds with the feature lagged 100 ms | 1 | 3 |
| H-SNIPE-1 | Toxic-fill share exceeds the 1.2% MES break-even | 1 | 1 |
| H-GBT-1 | LightGBM beats the linear markout model (one frozen hyperparameter set) | 1 | 3 |
| H-DOF-1 | deepOF R²_OS > 0 at a fixed event horizon | 1 to 6 | n/a |
| H-XI-1 | ES OFI leads MES (needs second contract) | 1 per lag-horizon pair | n/a |

The first five together add 5 to 11 trials to N and need only the pilot's own outputs plus the purchased book.

---

##### 14. Fetch status and gaps

- WebSearch calls used: 11 of the 60 budgeted. No budget notice was received.
- Not obtained: Kolm, Turiel and Westray (2023) full text (Wiley Cloudflare challenge; SSRN 403; no free copy found
  in two searches); Budish, Cramton and Shim QJE 2015 published version (used the 2013 NBER version); López de Prado
  (2018) book (described from the mlfinpy documentation); Smales (2013) and Fleming et al. (2018) (pointers only);
  Cartea and Sánchez-Betancourt SIAM 2021 published version (used the thesis chapter).
- Not read numerically: Aït-Sahalia et al. Figure 14 (R² at 30 ms and 100 ms delay); XGH Tables 5 and 7.
- Saved but not used as evidence: `quantpedia_deepofi.html` (secondary blog), `ofi_conditional_impact_2020.pdf`
  (a master's dissertation; not needed).
- Scrapling and Firecrawl were not used (no terms checks were needed). No market data was read; MES depth and event
  rates are not known from any fetched source and the pilot should measure them.

---

##### 15. References

1. [quote removed: 20 words] Paper 30366. `afxz2022_hf_predictable.pdf`
2. Anantha, A. N. and Jain, S. (2024). Forecasting high frequency order flow imbalance using Hawkes processes. arXiv
   2408.03594v1. `hawkes_ofi_forecast_2024.pdf`
3. [quote removed: 19 words] read as NBER Working Paper 29011. `abo2022_quantifying_race.pdf`
4. [quote removed: 27 words] read as the NBER conference version of
   17 September 2013. `bcs2013_nber.pdf`
5. Cartea, Á., Jaimungal, S. and Sánchez-Betancourt, L. (2019). Latency and liquidity risk. arXiv 1908.03281;
   published version on ORA. `cjs_latency_liquidity_risk.pdf`, `ora_b14aafdb.pdf`
6. Cartea, Á. and Sánchez-Betancourt, [quote removed: 20 words] 12(1), 254-294; read as chapter 3 of
   Sánchez-Betancourt, L. (2021), Uncertain Execution in Order-Driven Markets, DPhil thesis, University of Oxford.
   `ora_ceba987f.pdf`
7. Chen, T. and Guestrin, C. (2016). XGBoost: a scalable tree boosting system. KDD 2016; arXiv 1603.02754v3.
   `xgboost_chen_guestrin2016.pdf`
8. Cont, R., Cucuringu, M. and Zhang, C. (2023). Cross-impact of order flow imbalance in equity markets.
   Quantitative Finance; arXiv 2112.13213v4. `ccz2023_crossimpact.pdf`
9. [quote removed: 19 words] 12(1); arXiv 1011.6402v3. `cks2014_price_impact.pdf`
10. Databento (2026). Schemas and data formats: MBP-10; MBO. Documentation pages. `databento_mbp10.html`,
    `databento_mbo.html`
11. Gould, M. D. and Bonart, J. (2016). [quote removed: 16 words] arXiv 1512.03492v1. `gould_bonart2016_qi.pdf`
12. Jaddu, K. S. and Bilokon, P. A. (2023). Combining deep learning on order books with reinforcement learning for
    profitable trading. arXiv 2311.02088v1. `dl_rl_lob_2023.pdf`
13. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. and Liu, T.-Y. (2017). LightGBM: a highly
    efficient gradient boosting decision tree. NeurIPS 30. `lightgbm_ke2017.pdf`
14. Kolm, P. N., Turiel, J. and Westray, N. [quote removed: 17 words] 33(4), 1044-1081. Abstract only (`ktw2023_ideas.html`); full
    text not read.
15. Lambda (2026). GPU cloud pricing page, fetched 2026-10-21. `lambda_pricing.html`
16. Lehalle, C.-A. and Mounjid, O. (2016). Limit order strategic placement with adverse selection risk and the role
    of latency. arXiv 1610.00261v1. `lm2017_latency_placement.pdf`
17. López de Prado, M. (2018). Advances in Financial Machine Learning, chapter 3. Wiley. Not read; described via the
    mlfinpy documentation, Labelling page. `mlfinpy_labelling.rst.txt`
18. Lucchese, L., Pakkanen, M. S. and Veraart, A. E. D. (2024). The short-term predictability of returns in order
    book markets: a deep learning perspective. International Journal of Forecasting; arXiv 2211.13777v3.
    `lpv2024_predictability.pdf`
19. RunPod (2026). GPU cloud pricing page, fetched 2026-10-21. `runpod_pricing.html`
20. Stoikov, S. and Waeber, R. (2016). Reducing transaction costs with low-latency trading algorithms. Quantitative
    Finance; read as the 16 September 2015 SSRN version (copy at smallake.kr). `ssrn2661618_treasury.pdf`
21. Takahashi, M. (2025). Returns and order flow imbalances: intraday dynamics and macroeconomic news effects. arXiv
    2508.06788v2. `emini_ofi_2025.pdf`
22. Wang, H. (2025). [quote removed: 17 words] arXiv 2506.05764v2. `crypto_lob_gbdt_2025.pdf`
23. Wang, H. (2025b). Forecasting liquidity withdrawal with machine learning models. arXiv 2509.22985v2.
    `liq_withdraw_ml_2025.pdf`
24. Xu, K., Gould, M. D. and Howison, S. D. (2018). Multi-level order-flow imbalance in a limit order book. Market
    Microstructure and Liquidity; arXiv 1907.06230v2; ORA record. `xgh2018_mlofi.pdf`, `ora_9b7d0422.html`
25. Zhang, X. et al. (2025). Stochastic price dynamics in response to order flow imbalance: evidence from CSI 300
    index futures. arXiv 2505.17388v1. `csi300_ofi_2025.pdf` [author list not checked]
26. Program file: rules/products.py lines 153-154 (MES and ES tick values and round-turn commissions).

Journal names for items 11, 18, 20 and 24 are from memory of the literature, not from the fetched texts [unverified].

---

##### 16. Evidence table

All files are under `reports/stage_e28_briefs/pages/C2_OFI/` (text versions `.txt` for PDFs, `.html.txt` for HTML).

| Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|
| OFI explains short-horizon mid changes linearly, R² 65% | CKS 2014 | [quote removed: 23 words] | cks2014_price_impact.txt |
| OFI beats trade imbalance | CKS 2014 | [quote removed: 16 words] | cks2014_price_impact.txt |
| Fit survives removing price-changing events | CKS 2014 | "With this change the R2 declined, but remained in the 35%-60% region." | cks2014_price_impact.txt |
| Impact inversely proportional to depth | CKS 2014 | "the hypothesis {λ = 1} cannot be rejected for 35 out of 50 stocks" | cks2014_price_impact.txt |
| Trades add little after OFI | CKS 2014 | [quote removed: 21 words] | cks2014_price_impact.txt |
| Level-1 data suffice | CKS 2014 | "Level 1 TAQ data can be successfully used to study limit orders" | cks2014_price_impact.txt |
| 10-s autocorrelations small | CKS 2014 | "the autocorrelations at a timescale of 10 seconds are small and quickly vanish as well" | cks2014_price_impact.txt |
| Deeper levels improve out-of-sample fit | XGH 2018 | "an improvement of about 65–75% for large-tick stocks and about 15–30% for small-tick stocks" | xgh2018_mlofi.txt |
| OLS over-fits MLOFI | XGH 2018 | "we uncover evidence to suggest that the OLS regressions over-fit" | xgh2018_mlofi.txt |
| First PC carries most multi-level variance | CCZ 2023 | "the first principal component can explain over 89% of the total variance among multi-level OFIs" | ccz2023_crossimpact.txt |
| Cross-impact adds nothing contemporaneously | CCZ 2023 | [quote removed: 21 words] | ccz2023_crossimpact.txt |
| Integrated OFI in-sample R² | CCZ 2023 | "with an average adjusted R2 value of 87.14%" | ccz2023_crossimpact.txt |
| 1-minute forecasts negative out of sample | CCZ 2023 Table 8 | "OS R2 -0.37 -0.10 -0.36 -0.10 -0.36 -0.10" | ccz2023_crossimpact.txt |
| Trading test excludes costs | CCZ 2023 | "the strategy ignores trading costs, as this is not the focus of our paper." | ccz2023_crossimpact.txt |
| Lagged cross-impact decays fast | CCZ 2023 | "this lagged cross-impact mainly manifests at short-term horizons and decays rapidly in time" | ccz2023_crossimpact.txt |
| Deep OFI: order-flow inputs beat raw book | Kolm et al. 2023 (abstract) | "models trained on order flow significantly outperform most models trained directly on order books" | ktw2023_ideas.html |
| Deep OFI effective horizon | Kolm et al. 2023 (abstract) | "the effective horizon of stock specific forecasts is approximately two average price changes" | ktw2023_ideas.html |
| deepOF was a regression | Lucchese et al. 2024 | [quote removed: 16 words] | lpv2024_predictability.txt |
| Predictable horizons ms to half a second | Lucchese et al. 2024 | [quote removed: 20 words] | lpv2024_predictability.txt |
| Mid-to-mid returns not tradable | Lucchese et al. 2024 | "we focus on mid-to-mid returns, which are not tradable in practice" | lpv2024_predictability.txt |
| Edge may be eroded above lowest latencies | Lucchese et al. 2024 | "this might erode all predictive power above the lowest tradable latencies" | lpv2024_predictability.txt |
| Event clock makes horizon random | Lucchese et al. 2024 | "the prediction horizon is intrinsically stochastic, which might be a problem in execution" | lpv2024_predictability.txt |
| Kolm et al. used 10 OFI levels (secondary) | Jaddu and Bilokon 2023 | "The first ten OFI levels were used by Kolm et al. [5]" | dl_rl_lob_2023.txt |
| Kolm et al. evaluation design (secondary) | Jaddu and Bilokon 2023 | [quote removed: 18 words] | dl_rl_lob_2023.txt |
| Retail OFI forward test failed | Jaddu and Bilokon 2023 | "[quote removed: 27 words] | dl_rl_lob_2023.txt |
| Queue imbalance improves next-move classification | Gould and Bonart 2016 | [quote removed: 19 words] | gould_bonart2016_qi.txt |
| XGBoost objective | Chen and Guestrin 2016 | "where Ω(f ) = γT + λkwk2" (eq. 2; the PDF text extraction of one half lambda times the squared norm of w) | xgboost_chen_guestrin2016.txt |
| LightGBM techniques | Ke et al. 2017 | "Gradient-based One-Side Sampling (GOSS) and Exclusive Feature Bundling (EFB)" | lightgbm_ke2017.txt |
| Trees add little over LASSO at high frequency | Aït-Sahalia et al. 2022 | [quote removed: 22 words] | afxz2022_hf_predictable.txt |
| 5-s out-of-sample R² about 10% | Aït-Sahalia et al. 2022 | "The median out-of-sample R2 for predicting 5-second returns is approximately 10%" | afxz2022_hf_predictable.txt |
| 80% of predictability in last 10 ms | Aït-Sahalia et al. 2022 | [quote removed: 16 words] | afxz2022_hf_predictable.txt |
| 10 ms delay cuts R² from 14% to 2.5% | Aït-Sahalia et al. 2022 | [quote removed: 18 words] | afxz2022_hf_predictable.txt |
| Predictability gone in 5 minutes | Aït-Sahalia et al. 2022 | "predictability of returns vanishes to 0 ... in just five minutes" | afxz2022_hf_predictable.txt |
| Their return uses transaction prices | Aït-Sahalia et al. 2022 | [quote removed: 26 words] | afxz2022_hf_predictable.txt |
| Imbalance execution value falls with latency | Stoikov and Waeber | "the advantage of observing the limit order book can dissipate quickly as execution latency increases" | ssrn2661618_treasury.txt |
| Savings about 1/3 spread at 1 ms | Stoikov and Waeber | [quote removed: 20 words] | ssrn2661618_treasury.txt |
| Treasury imbalance signal well known | Stoikov and Waeber | "This trading signal is hardly a secret in the 5 year US treasuries market" | ssrn2661618_treasury.txt |
| Imbalance not a stat-arb after costs | Lehalle and Mounjid | [quote removed: 26 words] | lm2017_latency_placement.txt |
| Latency erodes imbalance value | Lehalle and Mounjid | "the added value of exploiting a knowledge on liquidity imbalance is eroded by latency" | lm2017_latency_placement.txt |
| ES OFI shocks die within a second | Takahashi 2025 | "Impulse responses indicate that shocks dissipate almost entirely within a second." | emini_ofi_2025.txt |
| ES event rate and size | Takahashi 2025 | "On average, 45 events occur per second, each averaging 15 contracts." | emini_ofi_2025.txt |
| ES-SPY correlation collapses at ms | BCS 2013 | "the median return correlation is just 0.0923 at 10 milliseconds and 0.0073 at 1 millisecond" | bcs2013_nber.txt |
| Arbitrage duration fell, profit constant | BCS 2013 | [quote removed: 16 words] | bcs2013_nber.txt |
| Arms race raises the bar | BCS 2013 | [quote removed: 20 words] | bcs2013_nber.txt |
| Liquidity providers lose races | BCS 2013 | "only the first message to reach the exchange" ... "liquidity providers usually lose the race" | bcs2013_nber.txt |
| Speed costs borne via spread | BCS 2013 | [quote removed: 20 words] | bcs2013_nber.txt |
| Races fast and frequent | Aquilina et al. 2022 | [quote removed: 21 words] | abo2022_quantifying_race.txt |
| Races one-third of spread | Aquilina et al. 2022 | "races constitute roughly one-third of price impact and the effective spread" | abo2022_quantifying_race.txt |
| Latency reduces fill ratio (FX) | Cartea and Sánchez-Betancourt | [quote removed: 23 words] | ora_ceba987f.txt |
| Missed trades cluster in high volatility | Cartea and Sánchez-Betancourt | [quote removed: 16 words] | ora_ceba987f.txt |
| Strategy beats buying speed | Cartea and Sánchez-Betancourt | [quote removed: 19 words] | ora_ceba987f.txt |
| Fixed-horizon labels ignore the path (secondary for AFML) | mlfinpy docs | [quote removed: 20 words] | mlfinpy_labelling.rst.txt |
| Triple barrier definition (secondary) | mlfinpy docs | [quote removed: 27 words] | mlfinpy_labelling.rst.txt |
| Simpler models match deep nets on crypto LOB | Wang 2025 | "simpler models can match and even exceed the performance of more complex networks" | crypto_lob_gbdt_2025.txt |
| XGBoost vs HAR on liquidity withdrawal | Wang 2025b | [quote removed: 18 words] | liq_withdraw_ml_2025.txt |
| mbp-10 fields | Databento docs | "bid_sz_N uint32_t The bid size at level N (top level if N = 00)." | databento_mbp10.html.txt |
| MBO can rebuild deeper MBP | Databento docs | [quote removed: 16 words] | databento_mbp10.html.txt |
| RunPod prices | RunPod pricing | "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr"; "A100 PCIe 80 GB VRAM 117 GB RAM 8 vCPUs $ 1.79 /hr" | runpod_pricing.html.txt |
| Lambda prices (1-GPU plan) | Lambda pricing | "NVIDIA H100 PCIe 80 GB 26 225 GiB 1 TiB SSD $3.29" | lambda_pricing.html.txt |

##### Corrections after review (Stage E.28, MathReviewer G5)

- MG5-10 (SHOULD FIX): XGH's 2,772 regressions restated as per stock (16,632 over six stocks); the pilot's 1,092 windows are about 40% of one stock's sample and 7% of their total.
- MG5-11 (SHOULD FIX): the Kolm et al. phrase at the "horizon is the problem" bullet now uses the verbatim words "approximately two average price changes".
- MG5-12 (NOTE): removed the contradicting parenthesis about the level-2 ask moving to 5000.75 in worked example 2.5.
- MG5-13 (NOTE): 12 months of rolling test weeks changed from about 45 to about 47.
- MG5-14 (NOTE): added "(sub- and superscripts restored from the PDF extraction)" after the CKS case-by-case quote.
- MG5-15 (NOTE): verdict table now reads "R²_pred = ρ²R²_c under the linear AR(1) assumptions of 7.2" instead of "bound".
- MG5-16 (SHOULD FIX): Gould and Bonart data year corrected to 2014 at both places ("2014 Nasdaq stocks").


### 2.10 Single-contract versus pooled multi-contract models

Source file: reports/stage_e28_briefs/C2_Pooled.md.

#### E.28 methods brief, deep dive C2_Pooled: single-contract versus pooled multi-contract order-book models

Worker C2_Pooled (Opus 5.5), Stage E.28, started 2026-10-21 02:41 PDT. Written section by section.
Pages: reports/stage_e28_briefs/pages/C2_Pooled/ (log.tsv lists URL, UTC and PDT fetch time, method, sha256).
Scripts: reports/stage_e28_briefs/work/C2_Pooled/. No market data was read; the only repo numbers used are
contract specifications (rules/products.py) and the A0 worker's summary statistics
(reports/stage_e28_briefs/A0_contract_stats.json, window 2022-11-01..2023-10-31, main session), cited where used.
Nothing here is registered; every "hypothesis" below is a candidate for the lead to accept, change or drop.

Notation used throughout. A contract (or stock) is indexed by i = 1..K. Time inside a contract is indexed by t
(clock time) or by k (the k-th event, for example the k-th mid-price change at time tau_k). p_a and p_b are the best
ask and bid prices, m = (p_a + p_b)/2 the mid-price, s = p_a - p_b the spread, delta_i the tick size of contract i,
q_a^(l), q_b^(l) the resting size at ask and bid level l (l = 1 is the best level). "Pooled" or "universal" means
one parameter vector theta is fit on data from several contracts; "asset-specific" means one theta_i per contract.

##### 0. Bottom line first (details and sources below)

- The universality evidence (Sirignano and Cont 2019) is real but comes from about 1000 NASDAQ stocks, billions of
  events, 25 GPU nodes for the pooled model and about 500 for the per-stock models, and a target (the sign of the next
  mid-price change) that is not a trading P&L. The paper reports no costs, no trading rule and no futures. Its useful
  lessons are structural: (a) pooling helped most where the single-instrument sample was small; (b) a test on
  instruments never seen in training, in a later period, is a clean extra out-of-sample check; (c) a longer training
  history helped rather than hurt.
- Later evidence is mixed. Lucchese, Pakkanen and Veraart (2024), with a formal model-confidence-set test on 10
  NASDAQ stocks, found that universal (pooled) models gave results "partially inconsistent" with stock-specific ones
  and found no predictability for some training stocks (CHTR, AAPL), while still finding it for some unseen stocks.
  DeepLOB's unseen-stock test cost 0.06 to 1.55 accuracy points. LOBCAST (Prata et al. 2024) found that "all models
  exhibit a significant performance drop when exposed to new data". A crypto transformer (LiT, 2025) lost about 5% two
  to three months after training. Every equity LOB study that reported trading used mid prices or ignored fees; the one crypto taker backtest (5.4) nets
  taker fees but models no latency.
- No paper was found that pools order-book models across CME futures and tests on a held-out futures contract; this is
  a literature gap found by this search, not a finding either way.
- For a 1-lot passive order the quantities that matter (fill probability, queue time, markout) are contract-specific
  in ticks and lots. Pooling needs causal normalization: prices in ticks or in each contract's own trailing sigma,
  depth divided by trailing average depth, queue position in seconds of volume, labels with per-contract thresholds
  (Section 6). On A0's numbers, main-session 1-minute sigma is 6.61 ticks on MES and 27.83 on NQ (so MNQ), a 4.2x gap.
- Pooled samples are not independent: with cross-contract correlation 0.6, three contracts carry about 1.36
  contracts' worth of independent outcome information (Section 6.4). Inference must cluster by trade date.
- Phased design (Section 7): phase 1 one contract, every configuration counted into N; phase 2 one pre-named pool of
  2 to 3 contracts matched on tick regime and sigma-in-ticks (MES with M2K and/or MYM qualify on sigma; MNQ does not),
  one frozen configuration, scored once on a later block for the pool and for a pre-named unseen contract. A
  disciplined phase 2 adds about 2 to N; an open grid could add over 100.
- Compute: all of this fits the laptop (minutes for tree models, hours per configuration for a small LSTM); cloud GPUs
  cost $0.27 to $0.89 per hour for 24 GB cards (RunPod page fetched 2026-10-21) and are optional.

##### 1. Sirignano and Cont (2019): the universal price-formation model

Source: [quote removed: 22 words] doi 10.1080/14697688.2019.1622295
(Crossref, file `crossref_sc_doi.json`); full text read from arXiv 1803.06917, file
`sirignano_cont2019_universal.pdf` / `.txt`.

###### 1.1 Core idea in plain words

Treat "how the next price change depends on the recent history of the order book" as one unknown function F. Ask
whether F is the same for every stock. Fit a single recurrent neural network on the pooled data of about 500 stocks,
then (a) compare it with one network per stock, (b) test it on about 500 other stocks it never saw, and (c) test it
months after the training period. The paper finds the pooled ("universal") network wins on (a), works on (b) and
does not decay on (c). The authors read this as evidence that price formation has common, stationary structure,
so data from many assets can be pooled to get the sample sizes deep learning needs.

###### 1.2 Data and design (as stated in the paper)

- About 1000 NASDAQ stocks, 2014-01-01 to 2017-03-31, reconstructed from NASDAQ Level III (message) data with
  LOBSTER: [quote removed: 26 words]".
- Split by stock: [quote removed: 26 words]
- Split by time: training January 2014 to May 2015; main test June-August 2015; a later test January-March 2017.
  "All results are out-of-sample in time." "Typically, the out-of-sample dataset is a 3-month time period."
- Event clock: the target is the sign of the next mid-price change, at the random times tau_1, tau_2, ... at which
  the mid-price changes; "step Δk = τk+1 − τk is on average 1.7 seconds in the dataset".
- Pooling without normalization: "Data from various stocks were pooled together for this purposes without any
  specific normalization." Normalizations the authors tried [quote removed: 27 words]
- Compute: about 500 GPU nodes for the stock-specific models; the universal model trained "across 25 GPU nodes using
  asynchronous stochastic gradient descent" (Blue Waters supercomputer grant acknowledged).

###### 1.3 Model and equations

Target. Let tau_k be the k-th time the mid-price m changes, and X_{tau_0:k} the order-book states observed up to
tau_k. The model estimates the two conditional probabilities (paper, Section 3, text)

    P[ m(tau_{k+1}) - m(tau_k) > 0 | X_{tau_0:k} ]   and   P[ m(tau_{k+1}) - m(tau_k) < 0 | X_{tau_0:k} ].

Because tau_{k+1} is by construction a time when m changes, the two probabilities sum to 1: this is a binary
up/down classification on an event clock. It says nothing about WHEN the next change happens or how big it is.

Recurrent form (paper, eq. 2.1):

    (Y_t, h_t) = f(X_t, h_{t-1}; theta)

- t: index of price changes (event time, not clock time).
- X_t: the order-book state at event t (the arXiv text does not list the exact feature vector; the companion paper,
  Section 2 below, uses sizes at the first 50 nonzero levels on each side).
- h_t: the network's hidden ("memory") state, a nonlinear summary of X_s for s <= t.
- Y_t: the predicted probability distribution of the next move (softmax output).
- theta: the network weights, shared across time AND, for the universal model, across all training stocks.
- f: 3 stacked LSTM layers then a ReLU feed-forward layer and a softmax [quote removed: 19 words] Figure 6 caption; a 150-unit version is also fit).

The LSTM cell inside f is the standard one (Hochreiter and Schmidhuber 1997; textbook form, not printed in this
paper). For input x_t, previous hidden state h_{t-1} and cell state c_{t-1}:

    i_t = sigma(W_i x_t + U_i h_{t-1} + b_i)        input gate, values in (0,1)
    f_t = sigma(W_f x_t + U_f h_{t-1} + b_f)        forget gate
    o_t = sigma(W_o x_t + U_o h_{t-1} + b_o)        output gate
    g_t = tanh(W_g x_t + U_g h_{t-1} + b_g)         candidate update
    c_t = f_t * c_{t-1} + i_t * g_t                 cell state (* is elementwise product)
    h_t = o_t * tanh(c_t)                           hidden state passed on

sigma is the logistic function 1/(1+e^-z). The forget gate f_t lets the cell keep information for many steps, which
is how the model can use "history ... over many past observations". A layer with input width d_x and H units has
4 (H (H + d_x) + H) parameters.

Training objective: "minimizing a regularized negative log-likelihood objective function using a stochastic gradient
descent algorithm", with backpropagation through time truncated at a lag T. For a binary target y_k in {0,1}
(1 = up) and predicted up-probability phat_k = Y_k, the negative log-likelihood over n events is

    L(theta) = - sum_k [ y_k log phat_k + (1 - y_k) log(1 - phat_k) ] + lambda ||theta||^2,

where lambda >= 0 is the regularization weight (the paper says "regularized"; the penalty form is not stated in the
text, so the l2 form here is an assumption).

Pooling. Stock-specific models solve min over theta_i of L_i(theta_i) for each stock i separately. The universal
model solves min over theta of sum_i L_i(theta), with mini-batches "selected at random from all stocks". Nothing in
the loss tells the network which stock a sample came from; the only way it can adapt to a stock is through the
inputs X_t themselves.

Score (paper, Section 3):

    A_i = (number of price changes where the model correctly predicts the direction for stock i)
          / (total number of price changes)  x 100%.

Baseline (paper, eq. 3.-1, a linear state-space model with probit/logit link):

    h_t = A h_{t-1} + B X_t,    Y_t = P(dP_t > 0 | X_t, h_t) = G(C X_t + D h_t),

with A, B, C, D matrices of coefficients and G a link function (logistic gives a softmax of a linear function).

###### 1.4 What it estimates or decides

It estimates a direction probability for the next mid-price change. It decides nothing about orders, size or timing;
it is a forecasting model. The test of "universality" is a comparison of out-of-sample accuracy A_i across models
(asset-specific vs universal) and across stocks (seen vs unseen).

###### 1.5 Results reported (verbatim; figures carry most numbers and were not machine-readable)

- Nonlinear vs linear: stock-specific deep model vs stock-specific linear model: "a substantial increase in accuracy,
  between 5% to 10% for most stocks"; universal nonlinear vs stock-specific linear "improves the forecasting accuracy
  by around 10%".
- Universal vs stock-specific: "the universal model consistently outperforms the stock-specific models"; it "most
  strongly outperforms the stock-specific models on stocks with less data".
- Unseen stocks, Table 1: the universal model trained only on stocks 1-464 beat the stock-specific models on 25 of 25
  held-out stocks (465-489), by an average 1.45 percentage points, and was roughly equal (-0.15 points, better on
  4/25) to a universal model that had also seen those stocks.
- Stationarity, Table 2: a model trained on 19 months beat models trained on the 1, 3 or 6 months just before the
  test, on 100% of 50 stocks, by an average 7.2, 3.7 and 1.6 points. "The message is simple: use all available data,
  rather than an arbitrarily chosen time window." Accuracy on unseen stocks in January-March 2017, "18 months after
  the training period", is described as "stable, without any adjustments" (Figure 10).
- History: 5000 lags (about 2 hours of events) beat 100 lags (Figure 12).
- Significance claim: [quote removed: 21 words]

What is NOT reported: no trading rule, no P&L, no transaction costs, no latency, no futures or FX, no confidence
intervals or multiple-comparison control for the many models compared, and no absolute accuracy levels in the text
(they are only in histograms). The validation-set design for the universal model is not described in the text.

###### 1.6 Worked examples

(a) Why "1% is significant" at their scale but needs care at ours. If predictions were independent coin flips, the
standard error of an accuracy estimate from n events is sqrt(0.25/n). For n = 1,000,000 test events,
SE = sqrt(0.25/10^6) = 0.0005 = 0.05 percentage points, so a 1-point gain is 0.01/0.0005 = 20 SE. To reach a
z of 3 on a gain d one needs n = (3 x 0.5 / d)^2: d = 0.02 needs 5,625; d = 0.01 needs 22,500; d = 0.005 needs
90,000 INDEPENDENT events. Event-clock forecasts on one contract are serially dependent (overlapping histories,
clustered activity), so the effective n is smaller than the event count; a block bootstrap by day, or a
Newey-West variance on the daily mean of correct-minus-0.5, is the honest version.

(b) Accuracy is not money. Suppose a model predicts the next MES mid-price change with 55% accuracy and the typical
mid-price change is half a tick (one side of a one-tick spread moves). The expected signed mid move per prediction
is (2 x 0.55 - 1) x 0.5 tick x $1.25 = 0.10 x $0.625 = $0.0625 per contract. A taker round trip on MES costs about
one tick of spread ($1.25) plus $1.22 round-turn commission (rules/products.py:154, MES tick 0.25 = $1.25, 122
cents), $2.47 in all: about 40 times the edge. Direction forecasts at this horizon can only matter to this program
as a FILTER for passive orders (cancel or skip a quote when an adverse move is likely), which is what Section 1.7
turns into a hypothesis.

###### 1.7 Pilot hypothesis it suggests (candidate, not registered)

H-SC1 (adverse-selection filter, one contract). On the pilot contract, a direction model fit on the training block
predicts the sign of the next mid change; among simulated 1-lot passive bid fills (and symmetric ask fills), the
10-second markout of fills where the model's predicted adverse-move probability is in its top tercile is worse than
in its bottom tercile.
- Test statistic: difference in mean 10 s markout in ticks (bottom-tercile minus top-tercile fills), with a day-block
  bootstrap or a Newey-West t on daily differences; one-sided; the pass rule (for example t > 3.0) set by the lead.
- Sample: fills, not events, are the unit. If the markout SD per fill is about 1 tick (to be measured by the pilot)
  and the true tercile gap is 0.1 tick, each tercile needs about 2 x (3 x 1 / 0.1)^2 = 1,800 fills for z = 3
  (two-sample, equal variances); about 5,400 fills in all, before allowing for dependence.
- Trial count: one model family; if the lead allows 2 history lengths (100, 1000 events) x 2 widths (50, 150 units),
  that is 4 configurations, plus 1 per markout horizon used (1, 10, 60 s) if all three are tested: up to 12 added to N.
  Fixing the horizon at 10 s in advance keeps it at 4.

###### 1.8 Data and compute for this program

Data: Databento mbp-10 gives the top 10 levels per side and every book update; that is enough for the event-clock
direction target and level-1..10 sizes. mbo adds queue position (needed for the filter's fill simulation, not for the
direction model itself). tbbo alone is not enough (top of book at trades only, no depth history). Four to twelve
months of one contract is far below the paper's scale (their one year of pooled data is "roughly equivalent to using
500 years (!) of data for training a single-stock model"), so the program should expect a smaller, LSTM-or-simpler
model and should treat a gradient-boosting or logistic baseline as the bar to beat.
Compute: a 3x50 LSTM with about 40 inputs has roughly 4(50x90+50) + 2 x 4(50x100+50) = 18,200 + 40,400 = 58,600
recurrent parameters, small enough for the RTX 3050 (Section 8 has the time and cloud-cost estimate).

###### 1.9 Honest evidence

- In-sample-free design: time-out-of-sample and asset-out-of-sample, which is stronger than most of the literature.
- But: direction of the next mid change is a "statistical" target; there is no cost-inclusive result. The program's
  own experience (E.25: limit orders rescue no earlier rule) and the taker arithmetic in 1.6(b) say this target alone
  does not pay at retail latency (tens of milliseconds from the operator's location to Aurora).
- Equities differ from CME futures in ways that matter for pooling: many NASDAQ stocks are "large tick" or "small
  tick" with very different queue sizes; the paper says partitioning by tick size did not help, but it did not pool
  across different asset classes or exchanges.
- Later independent tests (Sections 3 to 5) give a more cautious picture.

##### 2. Sirignano (2019): deep learning for limit order books (the "spatial neural network")

Source: Sirignano, J. A. (2019), "Deep learning for limit order books", Quantitative Finance 19(4), 549-570,
doi 10.1080/14697688.2018.1546053 (Crossref, file `crossref_sirignano2019.json`); full text arXiv 1601.01987v7,
file `sirignano2019_dl_lob.pdf` / `.txt`.

###### 2.1 Core idea in plain words

Predict the whole probability distribution of how many ticks the best ask and best bid will move (over 1 second, or
at the next price change), not just the direction. Instead of one big softmax over every possible move, model the
distribution as a chain of "does it stop here, given it got this far?" probabilities, each computed by a small
network that looks mostly at the book near that price level ("local spatial structure"). This uses deep-book
information well and is cheap. Important for this brief: the paper is NOT a pooled model. [quote removed: 20 words] It is the
single-asset counterpart that Sirignano and Cont later pooled.

###### 2.2 Data

489 stocks (mostly S&P 500 and NASDAQ-100), 2014-01-01 to 2015-08-31, "roughly 50 terabytes of raw data". [quote removed: 25 words] About 10 million samples per stock at the 1-second horizon (Case 1); on average 5 million per stock at the
next-price-change horizon (Case 2). Split: [quote removed: 42 words] Inputs exclude prices: they "[quote removed: 18 words]".

###### 2.3 Equations

One-sided move Y in {r_1, r_2, ...} (number of levels the best ask moves up, say). With a neural network
f_theta(x, y) that takes the book state x and a candidate level y (paper, eq. 10):

    P[ Y = y | Y >= y, X = x ] = exp(f_theta(x, y)) / (1 + exp(f_theta(x, y)))

This is a discrete hazard ("stop here") probability, [quote removed: 16 words] unconditional probabilities follow by the chain rule:

    P[Y = y_j | x] = H(x, y_j) * prod_{l < j} (1 - H(x, y_l)),   H(x, y) = P[Y = y | Y >= y, X = x].

Log-likelihood of one sample (x, y) (paper, eq. 11):

    L = log( e^{f(x,y)} / (1 + e^{f(x,y)}) ) + sum_{y' < y} log( 1 / (1 + e^{f(x,y')}) ),

so only the levels up to the observed y need evaluating. Well-posedness (Theorem 4.1): the probabilities sum to 1 if
the hidden units are bounded (tanh, sigmoid, clipped ReLU); with plain ReLU the model may have "probability mass escaping to +∞".
Several dimensions (best ask move Y_1, best bid move Y_2) are handled by "dimension splitting" (paper, eq. 12):

    P[Y = (y_1..y_d) | X = x] = P[Y_1 = y_1 | x] * prod_{i=2..d} P[Y_i = y_i | Y_{1:i-1} = y_{1:i-1}, x],

so the cost grows linearly in d (eq. 13 is the matching log-likelihood). A separate 3-way classifier for
{up, no change, down} "stitches" the positive and negative halves together.

###### 2.4 What it estimates or decides

The conditional distribution (including tails) of best-bid and best-ask moves. For a passive order, that is directly
the distribution of how far the market runs through or away from the order's price after a fill, i.e. the
distribution of the markout in ticks. It decides nothing by itself.

###### 2.5 Results (verbatim)

[quote removed: 43 words]
(error is cross-entropy). Neural networks have "on average 10% lower error" (Case 1) and "20% lower error" (Case 2)
than logistic regression. [quote removed: 16 words]
Compute: "a cluster with 50 GPUs"; "model training takes over 3,000 'GPU node hours'". The spatial network has "20,000
parameters" against "over 170,000" for the standard network. No trading or cost results.

###### 2.6 Worked example (hazard chain)

Suppose that, after a passive bid fill on MES, the model gives hazards for the best bid dropping by 1, 2, 3 ticks:
H(1) = 0.7, H(2) = 0.6, H(3) = 0.5. Then P(drop = 1) = 0.7; P(drop = 2) = (1 - 0.7) x 0.6 = 0.18;
P(drop = 3) = 0.3 x 0.4 x 0.5 = 0.06; P(drop >= 4) = 0.3 x 0.4 x 0.5 = 0.06. The four add to 1.00. The expected
drop is at least 0.7x1 + 0.18x2 + 0.06x3 + 0.06x4 = 1.48 ticks ($1.85 on MES), a lower bound because the >= 4 bin
is counted at 4. A model is useful if these numbers change with the book state enough to change a quoting decision.

###### 2.7 Pilot hypothesis it suggests

H-S1 (tail of adverse markout). Deep-book depth (levels 2-10 on the side of the fill) predicts the probability that
the 1-second markout of a filled passive 1-lot is <= -2 ticks. Test statistic: out-of-sample log-loss of the hazard
model minus log-loss of the unconditional empirical distribution of markouts (the paper's "naive empirical model"),
per day, averaged, with a Newey-West t over days. Sample: tail events are rare; if P(markout <= -2) is about 5% and
one wants about 400 tail events in the test block, that needs about 8,000 test fills. Trial count: 1 model family; 2
widths x 2 feature sets (levels 1-3, levels 1-10) = 4 configurations; mbp-10 is sufficient (no queue identity
needed because the outcome is a price move, not a fill). Compute: tiny (20,000 parameters).

###### 2.8 Evidence and caveats

Out-of-sample in time on 489 stocks, but: the 95/5 random train/validation split inside the training period lets
neighbouring (highly dependent) samples sit on both sides, so early stopping is mildly optimistic (the test block is
clean). No costs. Equities only.

##### 3. Lucchese, Pakkanen and Veraart (2024): universal models under a formal model-comparison test

Source: Lucchese, L., Pakkanen, M. S. and Veraart, A. E. D. (2024), "The short-term predictability of returns in
order book markets: A deep learning perspective", International Journal of Forecasting 40(4), 1587-1621,
doi 10.1016/j.ijforecast.2024.02.001 (Crossref, file `crossref_lucchese.json`); full text arXiv 2211.13777v3,
file `lucchese2024_predictability.pdf` / `.txt`.

###### 3.1 Core idea in plain words

Ask, with a proper statistical test, whether deep models beat a no-information benchmark at horizons of 10 to 1000
order-book events, which input representation works best, and whether one model can serve several stocks. Their
answer to the last question: sometimes, inconsistently.

###### 3.2 Data and design

LOBSTER NASDAQ data, "115 Nasdaq tickers from January 2, 2019, to January 31, 2020", of which "a subset of 10 stocks"
were used (Table 1: from LILAK with 3.77 thousand price changes a day to AAPL with 127.86 thousand). The 55 weeks are
split into W = 11 five-week windows; in each, the first four weeks train and validate (5 random days for
validation) and the fifth week tests. The universal experiment: train on the "in-sample" stocks {QRTEA, CHTR, EXC,
WBA, AAPL} and test on those plus the "out-of-sample" stocks {LILAK, XRAY, PCAR, AAL, ATVI}.

###### 3.3 Equations

Information set and target. F_t = sigma(x_t, ..., x_{t-T+1}), the information in the last T order-book feature
vectors. The h-event-ahead return uses a smoothed future mid m^(k)_{t+h} = (1/(2k+1)) sum_{i=-k..k} m_{t+h+i},
with k = 5 (the paper fixes "k = 5" for all horizons), and r_{t,t+h} is its percentage change from m_t. Labels:

    c_{t,t+h} = down if r < -gamma;  same if -gamma <= r <= gamma;  up if r > gamma,
    gamma_hat_h = ( |Q_hat_h(0.33)| + Q_hat_h(0.66) ) / 2,

where Q_hat_h is the empirical quantile function of training-set returns, so the threshold is chosen per stock, per
window and per horizon ("the choice of gamma is specific to the choice of window, horizon, and ticker").

Volume representation (Section 2.4): instead of "level 1, level 2, ..." (which jumps when a new order fills an empty
tick), use the volume at the j-th TICK from the mid, j = 1..W, on each side, giving an array in R^{T x W x 2};
it is normalized by its maximum, s -> s / max_{tau,j,x} s, "instead of the rolling window standardization" (deepLOB
and deepOF inputs use a 5-day rolling z-score). The authors give five desiderata the representation meets, among them
"all entries are in the same units" and "robust to small perturbations".

Loss and test. For model i and test window w, the out-of-sample categorical cross-entropy

    L_{i,w} = -(1/|I_w,test|) sum_{t in I_w,test} sum_{* in {down,same,up}} 1{c_t = *} log phat^i_{*,t}.

The 11 losses per model feed the model confidence set (MCS) of Hansen, Lunde and Nason (2011), which returns p-values
p_i^MCS; a model with a low p-value is statistically inferior to the best. "[quote removed: 18 words]"

###### 3.4 Results on pooling (verbatim)

- Table 8 (universal models only; low p = predictability found): for in-sample CHTR the benchmark p-value is 1.00 at
  every horizon from h = 10 to h = 1000 except 0.94 at h = 300 (no predictability found), and in-sample AAPL is 0.07
  at h = 10 and 1.00 at h = 20; but out-of-sample AAL and ATVI have p = 0.00 at h = 10 to 50.
- "[quote removed: 16 words]";
  [quote removed: 47 words]
- "It is rather remarkable that universal models can identify predictability for 'out-of-sample' stocks."
- Table 9: among universal models, the volume representation with L3 data is in the 5% MCS 92% of the time, against
  8% for deepLOB on L2 and 0% for L1 inputs: "some predictive universal patterns can be extracted only from the most
  granular data".
- On trading: "we focus on mid-to-mid returns, which are not tradable in practice"; [quote removed: 39 words]
  Their conclusion: "[quote removed: 29 words]

###### 3.5 Worked example: why per-instrument thresholds break pooled labels

Suppose a pooled MES+MNQ model uses one common return threshold gamma = 0.7 basis points (bps) to define "up". At
assumed round price levels for illustration (MES 4500, MNQ 15500; not measured), one tick is 0.25/4500 = 0.556 bps
on MES and 0.25/15500 = 0.161 bps on MNQ. So "up" means a move of more than 0.7/0.556 = 1.26 MES ticks but
0.7/0.161 = 4.34 MNQ ticks. The same label then encodes a one-tick event on one contract and a four-tick event on
the other, and the class balance differs by contract. Lucchese et al. avoid this by choosing gamma per ticker (with
quantiles: if Q(0.33) = -0.6 bps and Q(0.66) = +0.8 bps on the training set, gamma_hat = (0.6 + 0.8)/2 = 0.7 bps),
and LOBCAST (Section 4.2) names the fixed-threshold problem explicitly. For this program the natural fix is to define
labels in TICKS of each contract, or in units of each contract's own volatility (Section 6).

###### 3.6 Pilot hypothesis it suggests

H-L1 (horizon of predictability, one contract): there is order-book-driven predictability of the MES smoothed mid
return at h in {10, 50, 100} book events, in the sense of Definition 4.1 at alpha = 0.05, with the model set
{benchmark, logistic on OFI, LightGBM on the program's book features, one small deep model}. Test statistic: MCS
p-value of the benchmark over W test windows. Sample: their design uses 11 weekly test windows; 4 months of pilot
data give about 17 weeks, so about 13 test windows with a 4-week rolling train. Trial count: 3 horizons x 3 models =
9 configurations (the MCS itself handles comparison within the set, but every model-horizon pair still enters N
under V43). The lead would also need to decide whether the MCS result counts as a pass, given that it measures
mid-to-mid statistical predictability, not fill-conditional markouts.

###### 3.7 Evidence and caveats

The MCS on 11 weekly losses is a small-sample test (few windows). Only NASDAQ stocks. Pooling over 5 stocks gave
inconsistent, stock-dependent results, which is the most relevant analogue for a 2-3 contract pool.

##### 4. Independent checks on transfer and generalization (DeepLOB, LOBCAST, Briola et al.)

###### 4.1 DeepLOB's transfer test (Zhang, Zohren and Roberts 2019)

Source: [quote removed: 23 words] arXiv 1808.03668, file `zhang2019_deeplob.pdf` / `.txt`.
(The architecture itself is the subject of the C2_DeepLOB brief; only the transfer evidence is used here.)

Design: trained on five LSE stocks (LLOY, BARC, TSCO, BT, VOD), one year, three-month test; [quote removed: 20 words] (HSBC, GLEN, CNA, BP,
ITV). Normalization: z-score using "the mean and standard deviation of the previous 5 days' data".

Result (Table IV): accuracy at horizon k = 20 events 70.17% on the training stocks' test period versus 68.62% on the
five unseen stocks; at k = 50, 63.93% vs 63.44%; at k = 100, 61.52% vs 61.46%. So the unseen-stock penalty was 1.55,
0.49 and 0.06 points. Their trading illustration uses "mid-prices without transaction costs", and the authors say the
cost assumption "is not a reasonable assumption for a standalone strategy".

Reading: a small (5 + 5 stock) test, all large liquid LSE names in one market, so "unseen" is close to "similar".
That is roughly the situation of MES vs MNQ vs M2K vs MYM: same exchange, same session, similar participants.

###### 4.2 LOBCAST (Prata et al. 2024): published LOB models do not generalize well

Source: Prata, [quote removed: 18 words] (2024), "LOB-based deep learning models for stock price trend prediction: a benchmark study",
arXiv 2308.01915v2, file `prata2024_lobcast.pdf` / `.txt`. Journal version: Artificial Intelligence Review 57(5), 2024,
doi 10.1007/s10462-024-10715-4 (Crossref, file `crossref_lobcast.json`).

Design: 15 models re-run with 5 seeds on FI-2010 and on two new LOBSTER datasets (6 NASDAQ stocks, 10 trading days
each, July 2021 and February 2022), "a 6-2-2 days split", z-score normalization per stock. Note that this is
retraining on new stocks and periods, not zero-shot transfer.

Results (verbatim): "all models exhibit a significant performance drop when exposed to new data". Table 2: DeepLOB's
claimed F1 78.9 became 71.4 on FI-2010 and 59.5 on LOB-2021 and LOB-2022; the best model on LOB-2021 (BINCTABL) had
F1 61.2 against 55.5 for the trivial MAJORITY classifier. [quote removed: 24 words] Their profit check:
"the models' profitability is far from guaranteed"; in the supplement the simulation makes "the assumption of no
transaction fees".

Relevant to pooling: [quote removed: 36 words] (This is the label-threshold problem of Section 3.5.) And: [quote removed: 18 words]

Compute note: [quote removed: 41 words] consumer GPUs are adequate for this model class.

###### 4.3 Briola, Bartolucci and Aste (2024 arXiv; QF 2025): microstructure decides predictability

Source: Briola, A., Bartolucci, S. and Aste, T. (2024), "Deep limit order book forecasting: a microstructural
guide", Quantitative Finance 25(7), 1101-1131, 2025, doi 10.1080/14697688.2025.2522911 (Crossref,
file `crossref_briola.json`); arXiv 2403.09267v4, file `briola2024_microstructural_guide.pdf` / `.txt`.

Design: DeepLOB trained per stock on 15 NASDAQ stocks over three years, grouped by tick regime with a practical rule
based on the mean spread <sigma> relative to the tick theta: "[quote removed: 37 words]".

Results: [quote removed: 46 words] for small-tick stocks, "the 29% of true class 1 is misclassified as class -1". They propose scoring a model
by the probability of correctly forecasting a complete round-trip transaction, and find it is often near zero at
higher confidence thresholds (e.g. [quote removed: 16 words] one group and horizon).

Implication for pooling: the tick regime is the first thing to match. MES trades with a one-tick spread almost all
the time during the main session (a large-tick contract by this rule; the pilot will measure it); whether MNQ, M2K
and MYM are large- or medium-tick on this rule is not known from owned data (no mbp data was read) and is a
measurement the pilot or a later purchase must make before pooling.

##### 5. Other pooling, transfer and cross-asset work

###### 5.1 Cont, Cucuringu and Zhang (2023): pooled OFI regressions with depth-scaled inputs

Source: Cont, R., Cucuringu, M. and Zhang, C. (2023), "Cross-impact of order flow imbalance in equity markets",
Quantitative Finance 23(10), 1373-1393, doi 10.1080/14697688.2023.2236159 (Crossref, file
`crossref_cont_crossimpact.json`); arXiv 2112.13213v4, file
`cont_cucuringu_zhang_crossimpact.pdf` / `.txt`. (OFI itself is covered by the C2_OFI brief.)

Data: "the top 100 components of S&P 500 index, existing from 2017-01-01 to 2019-12-31", Nasdaq ITCH via LOBSTER.

Equations (paper eqs. 1-4). Order flow at level m on the bid for event n of asset i:
OF^{m,b}_{i,n} = q^{m,b}_{i,n} if the level-m bid price rose, q^{m,b}_{i,n} - q^{m,b}_{i,n-1} if it is unchanged,
-q^{m,b}_{i,n-1} if it fell (ask side mirrored). Level-m OFI over (t-h, t]:

    OFI^{m,h}_{i,t} = sum_{n=N(t-h)+1}^{N(t)} ( OF^{m,b}_{i,n} - OF^{m,a}_{i,n} )                 (eq. 2)

Depth scaling, the key normalization for pooling (eq. 3): [quote removed: 17 words]

    ofi^{m,h}_{i,t} = OFI^{m,h}_{i,t} / Q^{M,h}_{i,t},
    Q^{M,h}_{i,t} = (1/M) sum_{m=1}^{M} (1/(2 dN(t))) sum_{n=N(t-h)+1}^{N(t)} ( q^{m,b}_{i,n} + q^{m,a}_{i,n} ),

the average depth over the first M = 10 levels in the same window, dN(t) the number of events in the window. The
"integrated OFI" is the first principal component of the 10 scaled level-OFIs, weights normalized to sum to 1 (eq. 4;
the first component "can explain over 89% of the total variance among multi-level OFIs").
Findings: [quote removed: 48 words] and
"this lagged cross-impact mainly manifests at short-term horizons and decays rapidly in time." Their economic test:
"the strategy ignores trading costs, as this is not the focus of our paper."

Lesson: dividing order flow by the instrument's own recent average depth makes OFI unit-free and comparable across
instruments with very different queue sizes (the MES-vs-ES case is the extreme one). Cross-asset information is a
separate question from pooling: for MES, lagged ES/NQ order flow could be a FEATURE even in a single-contract model.

###### 5.2 Wu et al. (2021): representations that survive pooling

Source: [quote removed: 21 words] arXiv 2110.05479, file `wu2021_robust_representation.pdf` / `.txt`. Point used:
level-indexed inputs violate the assumption that each input channel "stands for signals from the same source", and
[quote removed: 17 words] Their fix
(a mid-centred moving window of volume per tick) is the one Lucchese et al. adopted (Section 3.3), and it is
naturally expressed in ticks, which is what pooling across contracts needs.

###### 5.3 Partial pooling: QuantNet (Koshiyama et al. 2020)

Source: Koshiyama, A., Blumberg, S. B., Firoozye, N., Treleaven, P. and Flennerhag, S. (2020), "QuantNet:
transferring learning across trading strategies", arXiv 2004.03445v2, file `koshiyama2020_quantnet.pdf` / `.txt`.
Daily data on "3103 assets in 58 global equity markets", not order books; included for its architecture. Each market
i has its own encoder and decoder around one shared layer omega (paper eqs. 3-4):

    z^i_t = omega(e^i_t),  e^i_t = enc_i(r^i_{t-1}, e^i_{t-1});   s^i_t = tanh(W^i d^i_t + b^i),  d^i_t = dec_i(z^i_t, d^i_{t-1})

so [quote removed: 22 words] Reported: "51% higher Sharpe and 69% Calmar ratios" than the best
baseline and "improvements of 15% and 41% in Sharpe and Calmar ratios" over the no-transfer variant. Lesson: between
"one model per contract" and "one model for all" sits partial pooling (shared core, contract-specific input and output
layers, or simply a contract indicator feature). The statistical analogue is a hierarchical (random-effects) model:
theta_i = theta + u_i, u_i ~ N(0, tau^2), which shrinks each contract's estimate toward the pooled one by an amount
the data choose (Section 6.5).

###### 5.4 Crypto: cross-asset stability with scale-free features, and decay over time

- Bieganowski and Slepaczuk (2026), "Explainable patterns in cryptocurrency microstructure", arXiv 2602.00776,
  file `crypto_explainable_patterns2026.pdf` / `.txt`. Binance perpetual futures, 1-second data, 2022-01-01 to
  2025-10-12, five coins. Models are fit per asset ("For each asset analyzed, we persist both the model ..."), with
  walk-forward cross-validation with a purge gap. Finding: [quote removed: 27 words] Their normalization advice: "[quote removed: 16 words]". Caveat: their taker backtest reports
  annualized returns on capital of 4.06 to 7.00 (that is 406% to 700%) on three small coins (gross or net of taker fee not stated in the table) while [quote removed: 17 words] such numbers are not
  credible evidence of retail tradability.
- Xiao et al. (2025), "LiT: limit order book transformer", Frontiers in Artificial Intelligence, doi
  10.3389/frai.2025.1616485, files `frontiers_frai2025_1616485.pdf`, `lit_lob_transformer_pmc.txt`. Binance L2 data,
  one model pre-trained on September 2024 and tested on later months: [quote removed: 29 words] Fine-tuning on recent data recovered performance. This is direct counter-evidence to the
  Sirignano-Cont stationarity finding, in a different market.

###### 5.5 Futures and FX: what was found, and what was not

- No paper was found (arXiv API queries for "limit order book" with futures and deep learning, with transfer
  learning, with cross-asset; 3 web searches) that trains a pooled LOB model on several CME futures and tests it on a
  held-out futures contract. This is a gap in the literature found by this search, not evidence that pooling fails
  or works on futures.
- Futures LOB studies found are single-instrument: CAC 40 index futures fill-time model (KANFormer, arXiv 2512.05734,
  abstract only [unverified]: "We evaluate the model using CAC 40 index futures data with labeled orders"), Bund
  futures queue-reactive simulator (arXiv 2501.08822, full text saved by the C2_LOB reader, pages/C2_LOB/dl_meets_qr_2025.txt:
  "trading days over three months from March to June 2022"), Eurodollar futures sizing (arXiv 2007.15982, title only [unverified]); a Chinese rebar futures CNN-LSTM
  (SPIE 2022, search snippet only [unverified]).
- Kolm, Turiel and [quote removed: 18 words] 33(4), 1044-1081 (115 NASDAQ stocks): the full text could not be fetched (SSRN
  403, Wiley returned a Cloudflare challenge; logged). From search snippets only [unverified]: stock-specific models,
  stationary order-flow inputs beat raw book states, and the effective forecast horizon is about two average price
  changes.

##### 6. How to normalize features so contracts can be pooled

The literature splits into two camps. Sirignano and Cont pooled raw inputs and found normalization did not help
(their stocks all trade in cents on one exchange). Everyone working with labels in returns or with queue sizes that
differ by orders of magnitude normalizes (Lucchese et al. per-ticker gamma and max-scaling; DeepLOB 5-day rolling
z-score; Cont et al. depth scaling; LOBCAST's warning on fixed thresholds; crypto "scale-invariant" ratios). For CME
equity-index futures the candidates for a pool share an exchange, a session and participants, but their tick values,
queue sizes and volatility in ticks differ a lot. Each normalization below must be CAUSAL: computed only from data
before the moment it is used (a trailing window), never from the full sample, or it is look-ahead leakage.

###### 6.1 The quantities and their natural units

| Quantity | Raw unit | Pool-ready form | Why |
|---|---|---|---|
| Price change, markout | index points | dm / delta_i (ticks), or dm / (delta_i sigma_i) | ticks are the exchange's own grid; sigma-units make a "big move" mean the same thing |
| Spread | points | s / delta_i (ticks) and an indicator s = 1 tick | tick regime (Briola rule: mean spread <~ 1.5 ticks is large-tick) |
| Depth, queue size | lots | q / Qbar_i (Cont et al. eq. 3), or log(1 + q / Qbar_i) | ES is 10 times MES in size (multiplier 50 vs 5, rules/products.py:153-154), so lots are not comparable; MNQ vs MES differ again |
| Queue position | lots ahead | lots ahead / queue size (fraction), and lots ahead / lambda_i (seconds of volume) | fill probability depends on how long the queue takes to clear |
| Order flow (OFI) | lots | OFI / Qbar_i (Cont et al.) | unit-free imbalance |
| Time | seconds | event time, or seconds x lambda_i (events per second) | activity rates differ by contract and time of day |
| Labels | P&L | ticks per 1-lot, per contract; class thresholds per contract (Lucchese) | a pooled common threshold mixes 1-tick and 4-tick events (Section 3.5) |

Here delta_i is contract i's tick, sigma_i a trailing volatility in ticks (for example over the previous 5 sessions
at a fixed clock or event interval), Qbar_i trailing average depth over the top M levels, lambda_i trailing traded
volume per second at one side.

###### 6.2 Worked example: volatility in ticks for the candidate contracts

The A0 worker measured main-session 1-minute mid-price volatility in ticks over 2022-11-01..2023-10-31
(reports/stage_e28_briefs/A0_contract_stats.json, field `sigma_1m_ticks`): MES 6.61, NQ 27.83, RTY 10.01, YM 12.14.
Micro and mini contracts on the same index share the price and the tick in points (rules/products.py: MNQ and NQ
0.25; M2K 0.10; MYM 1.00), so MNQ ~ NQ, M2K ~ RTY, MYM ~ YM in ticks (an inference, not a measurement of the micros).
A one-tick move is therefore 1/6.61 = 0.151 sigma on MES but 1/27.83 = 0.036 sigma on MNQ. A pooled model whose
label is "markout <= -1 tick" asks a 4.2 times (27.83/6.61) smaller question of MNQ. In dollars the per-minute sigma
is 6.61 x $1.25 = $8.26 (MES), 27.83 x $0.50 = $13.92 (MNQ), 10.01 x $0.50 = $5.01 (M2K), 12.14 x $0.50 = $6.07
(MYM) per contract. Two pool-ready choices: (a) labels in sigma units (markout / (delta_i sigma_i)); or (b) pool only
contracts whose sigma in ticks is within a factor of about 2 (MES 6.61, M2K about 10, MYM about 12 are; MNQ about 28
is not). Choice (b) is simpler and is what Section 7 recommends; it must be fixed before any pooled fit.

###### 6.3 Worked example: queue depletion time as the pool-ready queue measure

A passive 1-lot fills when the queue ahead of it is consumed by trades or cancellations. A unit-free measure is the
time the queue would take to clear at the contract's trade rate: T_clear = (lots ahead) / lambda_i. A0's median
main-session volume per minute (front month, field `vol_per_min_main_median`): MES 1637, NQ 984, RTY 255, YM 226
contracts. If about half the volume trades at one side, lambda = 1637/60/2 = 13.6 lots/s on MES. With an assumed
300 lots ahead (illustrative, not measured), T_clear = 300/13.6 = 22 s. For the minis with assumed 15 (NQ), 10 (RTY)
and 8 (YM) lots ahead, T_clear = 1.8, 4.7 and 4.2 s. Raw lots-ahead (300 vs 15) would mislead a pooled fill model;
seconds-of-volume puts the contracts on one axis. The pilot will measure the actual queue sizes for one contract;
the others need a purchase.

###### 6.4 Worked example: pooled samples are not independent

If three contracts are pooled and the per-observation outcomes (for example the 10 s markout sign) have pairwise
correlation rho across contracts at the same time, the variance of their average is sigma^2 (1 + 2 rho)/3, so the
effective number of contracts is K_eff = K / (1 + (K - 1) rho) (derivation: Var(mean of K equicorrelated variables)
= sigma^2 [1 + (K - 1) rho] / K; set equal to sigma^2 / K_eff). For K = 3: rho = 0.3 gives K_eff = 3/1.6 = 1.88;
rho = 0.6 gives 3/2.2 = 1.36; rho = 0.8 gives 3/2.6 = 1.15; rho = 0.9 gives 1.07. Equity-index futures co-move
strongly at seconds-to-minutes horizons (the correlation for the program's contracts was not measured here; it is an
assumption to be measured), so a pooled MES+M2K+MYM sample is likely worth between 1 and 2 contracts' worth of
independent outcome information. This is why the inference unit must be the trade DATE across all contracts (a
cluster), not the individual event or fill. Queue and fill dynamics may be less correlated than price moves, which
is the case where pooling can add real information.

###### 6.5 Worked example: partial pooling by shrinkage

Suppose phase 1 and a later purchase give mean 10 s markouts per passive fill of -0.30 ticks on MES (standard error
0.05), -0.45 on MNQ (0.08) and -0.20 on M2K (0.10) (illustrative numbers). The standard random-effects model
y_i = mu + u_i + e_i, u_i ~ N(0, tau^2), e_i ~ N(0, s_i^2) (DerSimonian-Laird method of moments; standard formula,
derivation not reproduced here) gives: fixed-effect mean sum(w_i y_i)/sum(w_i) with w_i = 1/s_i^2 equal to -0.320;
heterogeneity Q = sum w_i (y_i - ybar)^2 = 4.24 on K - 1 = 2 degrees of freedom; tau^2 = (Q - 2) /
(sum w - sum w^2 / sum w) = 0.0062 (tau = 0.079 ticks); random-effects mean mu = -0.322 (SE 0.063). Each contract's
shrunk estimate is B_i mu + (1 - B_i) y_i with B_i = s_i^2 / (s_i^2 + tau^2): MES B = 0.287, estimate -0.306; MNQ
B = 0.507, -0.385; M2K B = 0.616, -0.275. The noisiest contract borrows most from the pool, which is the
Sirignano-Cont observation ("most strongly outperforms ... on stocks with less data") in its simplest statistical
form. With K = 3, tau^2 is itself very poorly estimated; this is a reason to keep the phase-2 pool small and
pre-specified, and to report the per-contract results next to the pooled one.

##### 7. What this implies for a phased design (one contract, then a pooled model tested on an unseen contract)

Everything in this section is a proposal for the lead. Pass rules, caps and the contract list are lead decisions.

###### 7.1 Phase 1: one contract

- Data: the pilot schema (mbp-10 or mbo) for one contract, 2023-11..2024-02 plus any earlier extension. No pooling.
- Models: the simplest credible ones first (logistic / LightGBM on depth-scaled OFI, spread in ticks, queue position
  in seconds-of-volume), and at most one small sequence model. The Sirignano-Cont and DeepLOB results were obtained
  with hundreds of millions to billions of events; one contract for 4 months is far smaller, so a deep model is not
  expected to beat a tuned tree model and should be included only as a counted configuration.
- Targets that matter to a 1-lot passive order: fill within the order's life (yes/no), time to fill (survival),
  markout at 1, 10 and 60 s conditional on a fill, in ticks of the contract.
- Purpose for phase 2: phase 1 fixes the feature definitions, the normalizations (Section 6), the label definitions
  and the validation code, all frozen before any second contract's data is opened.

###### 7.2 Phase 2: pooled model on 2 to 3 similar contracts, tested on an unseen one

Choosing "similar" by a rule fixed in advance (candidate rule): same exchange and session (CME Globex equity index),
same tick regime by the Briola spread rule (measured on the training block only), and main-session sigma in ticks
within a factor of 2 of the phase-1 contract. On A0's numbers (Section 6.2) MES (6.61), RTY/M2K (10.01) and YM/MYM
(12.14) pass the sigma part; NQ/MNQ (27.83) does not. A second, different kind of pool is micro plus mini of one index
(MES + ES): identical price process, different queues; it adds information about fill and queue dynamics but almost
none about price direction (correlation near 1, Section 6.4).

Split (contracts A, B in the pool; C unseen; dates illustrative):

    time ->        | train + purged CV (blocks 1..k) | embargo | test block T |
    contract A     |  used                            |   gap   |  scored      |
    contract B     |  used                            |   gap   |  scored      |
    contract C     |  never opened                    |         |  scored once |

C is scored only in the test block T, which is out of time for everything. Testing C on a period used to train A and
B would leak the common index move (the same FOMC minute moves all three), so "unseen contract" must also mean
"unseen time". Sirignano and Cont did the same (unseen stocks tested in June-August 2015, after a January 2014-May
2015 training period). The sealed holdout (2024-03..2025-03) stays sealed; T must sit inside the purchased pre-holdout
window.

###### 7.3 Pre-registerable hypotheses for pooling

H-P1 (pooling helps the target contract). On contract A's test block, the pooled model's out-of-sample loss (log-loss
of the fill or markout model, or the realized markout gain of its quote filter) is lower than the phase-1
single-contract model's. Statistic: mean of daily paired differences d_t = loss_single,t - loss_pooled,t, with a
Newey-West or day-block bootstrap t (a Diebold-Mariano-type test). Sample: the detectable standardized daily effect
(mean d / SD d) at t = 3 is 3/sqrt(D): 0.67 for D = 20 test days, 0.47 for 40, 0.39 for 60, 0.34 for 80. A one-month
test block can only detect a large improvement; two months or rolling walk-forward folds are better.

H-P2 (zero-shot transfer). On unseen contract C's test block, the pooled model's quote filter improves the mean 10 s
markout of passive fills over the unfiltered baseline (or over C's unconditional fill and markout rates), with the
same statistic. A weaker, cheaper version: the pooled model's out-of-sample log-loss on C beats C's naive empirical
distribution (the Sirignano 2019 "naive empirical model" benchmark). Sample: as H-S1/H-SC1 per contract (several
thousand fills on C in T), which needs C's own fill simulation and therefore C's mbo or mbp-10 data for T only.

H-P3 (heterogeneity, descriptive, not a pass/fail test): per-contract estimates and the random-effects tau^2 of
Section 6.5, reported so a pooled pass cannot hide a contract where the model fails (Lucchese et al. found exactly
this: in-sample CHTR and AAPL showed no predictability under the universal model).

###### 7.4 Trial-count accounting (V43: every configuration counts into N)

| Item | Configurations | Note |
|---|---|---|
| Phase 1 models | per the lead's grid, e.g. 3 model families x 2 feature sets = 6 | counted when screened |
| Phase 2 pooling scheme | full pooling, contract-indicator feature, partial (shared core) = up to 3 | fix one in advance to add 1 |
| Phase 2 normalization | ticks only vs ticks + sigma scaling = 2 | can be fixed from phase 1 at no cost |
| Contract set | each candidate pool (e.g. {MES, MYM} vs {MES, M2K, MYM}) | choosing the pool after seeing results counts every pool tried |
| Unseen contract | each contract tried as C | rotating C (leave-one-contract-out) and reporting the best is a selection; pre-name C |
| Horizons | 1, 10, 60 s markouts | 3 if all tested; 1 if one is pre-named primary |

A disciplined phase 2 (one pool, one scheme, one normalization, one pre-named C, one primary horizon) adds 1 to N for
H-P1 and 1 for H-P2. An undisciplined one (3 schemes x 2 normalizations x 2 pools x 3 choices of C x 3 horizons)
adds 108, which with N already at 538 raises the deflated-Sharpe and Holm bars considerably.

###### 7.5 Leakage risks specific to pooling, and the guard for each

1. Common-time leakage across contracts: training on B in a period used to test A (or C). Guard: one calendar split
   for all contracts; folds are sets of trade dates applied to every contract at once (group = trade date).
2. Overlapping labels: 60 s markouts and look-back windows overlap fold boundaries. Guard: purge samples whose label
   window crosses a boundary and embargo at least max(label horizon, feature look-back) after each test fold.
3. Normalization statistics from the future or from the test contract: full-sample sigma, Qbar or z-score means.
   Guard: trailing windows only (DeepLOB uses "the previous 5 days' data"); for C, its normalizers are computed from
   C's own data before each test timestamp, never from the pooled training set's statistics alone.
4. Label thresholds tuned on test data or shared across contracts. Guard: per-contract thresholds from the training
   block only (Lucchese et al.: gamma from D_train); or fixed tick thresholds declared in advance.
5. Hyperparameter or early-stopping choices made on C. Guard: C is never in any validation fold; early stopping uses
   A and B validation folds only.
6. Contract and window selection: picking the pool, C or the test block after looking. Guard: pre-name them; count
   any change into N.
7. Roll handling: quarterly rolls change the front contract; queue and volume features jump at the roll. Guard: the
   program's screening contract already requires one (CLAUDE.md: every candidate goes through
   `screening.screen_candidate` with `roll_blackout` set);
   apply the same blackout to every pooled contract on its own roll calendar.
8. Random within-period validation splits (Sirignano 2019 drew validation "at random" from the training period).
   Guard: never shuffle across time for validation; use day-grouped, purged splits.

###### 7.6 Validation the pooled model needs (summary)

- Day-grouped, purged and embargoed walk-forward CV within the training block (scikit-learn's grouped splitters
  exist for this situation: [quote removed: 50 words] here the groups are trade dates, and the time order
  must also be respected, which LeaveOneGroupOut alone does not do).
- One frozen configuration scored once on the test block T for A and B (out of time) and C (out of time and out of
  contract).
- Paired per-day comparison against the phase-1 single-contract model (H-P1) and the naive benchmark (H-P2), with
  inference clustered by trade date across contracts (Section 6.4).
- The program's existing multiple-testing tools on the counted N (Holm, DSR, PBO/CSCV); with only 2 to 3 contracts,
  leave-one-contract-out gives 2 to 3 numbers, too few for any distributional claim about "universality".

##### 8. Compute: the laptop versus a bigger machine or a cloud GPU

Hardware facts. The ThinkPad's GPU is an RTX 3050 Laptop GPU with 4 GB. NVIDIA's comparison page (file
`nvidia_laptop_compare_30.txt`) lists for the "GeForce RTX 3050 Laptop GPU": "NVIDIA CUDA Cores ... 2048 - 2560",
"Boost Clock (MHz) ... 990 - 1740 MHz", "GPU Subsystem Power (W) ... 35 - 80 W", and among the last memory entries "6 GB GDDR6"
and "4 GB GDDR6" (the text extraction does not show which column each belongs to; this machine has 4 GB, per
READER_RULES.md). Peak FP32 throughput is cores x 2
operations per clock x clock: 2048 x 2 x 1.74 GHz = 7.1 TFLOP/s at the top boost, 4.1 at 990 MHz.

Cloud prices fetched 2026-10-21 (on-demand, per GPU-hour, before tax): RunPod (file `runpod_pricing.txt`): "RTX
3090 24 GB VRAM ... $ 0.5 /hr", "RTX 4090 24 GB VRAM ... $ 0.89 /hr", "L4 24 GB VRAM ... $ 0.59 /hr", "RTX A5000 24
GB VRAM ... $ 0.27 /hr", "H100 PCIe 80 GB VRAM ... $ 2.89 /hr" (whether these are the Community or Secure cloud
column could not be told from the text extraction). Lambda (file `lambda_pricing.txt`): "NVIDIA A100 PCIe 40 GB ...
$1.99", "NVIDIA Tesla V100 16 GB ... $0.79", "NVIDIA H100 SXM 80 GB ... $3.99" ("* plus applicable sales tax/VAT/GST").

Estimates (assumptions stated; the timings are guesses until a probe is run):

| Job | Size assumption | Laptop estimate | Cloud estimate |
|---|---|---|---|
| Logistic / LightGBM fill or markout model, one contract | 10^5 to 10^6 fills or events, 50 features | minutes on CPU | not needed |
| 3x50 LSTM (Section 1.8, 58,600 recurrent parameters), one contract | 5 million training sequences of 100 events, 40 inputs | 3 x 2 x 58,600 x 100 = 35 MFLOP per sequence (forward plus backward about 3x forward), 1.76 x 10^14 FLOP per epoch; at an effective 0.5 to 1.4 TFLOP/s (7 to 20% of peak, typical for small recurrent nets) that is 125 to 350 s per epoch, 0.7 to 2 h for 20 epochs | an RTX 4090 at $0.89/h is several times faster [speed ratio not verified]; cost of a few dollars per configuration |
| Same, pooled over 3 contracts | 15 million sequences | 2 to 6 h per configuration; overnight-profile job | about $2 to $5 per configuration at $0.89/h if the 4090 runs it in 2 to 5 h |
| Memory | events stored once, windows built on the fly: 5 million x 40 floats x 4 bytes = 0.8 GB per contract | 2.4 GB for 3 contracts, within the 14 GB rule; VRAM for batch 512 x 100 steps x 50 units x 3 layers is tens of MB | not a constraint |
| Sirignano (2019) scale (489 per-stock models) | the paper's "over 3,000 'GPU node hours'" | not feasible and not needed | 3,000 h x $0.89 = $2,670 as a crude upper bound on modern single GPUs (a modern GPU is much faster than a 2016 node, so the real figure would be lower) |

Verdict on compute: phases 1 and 2 at the scale this program can buy (1 to 3 contracts, months not years) fit on the
laptop under the overnight profile, one GPU job at a time. A cloud GPU is a convenience for a hyperparameter grid,
not a requirement, and every grid point it makes cheaper still counts into N. The Sirignano-Cont universal model
(about 1000 stocks, 25 GPU nodes for one model, about 500 nodes for the per-stock models) is out of scope at any
price that makes sense here, and also out of scope in data.

##### 9. Verdicts per method (for this program)

| Method | Verdict | Reason |
|---|---|---|
| Sirignano and Cont universal LSTM (full scale) | skip | Needs hundreds of instruments and years of message data; target is next-mid direction, not a fill or markout; no cost-inclusive evidence; the one transferable lesson (pool where data are thin, test on unseen instrument and unseen time) is kept in Section 7. |
| Sirignano-Cont-style small LSTM as a direction filter on one contract (H-SC1) | maybe | Cheap on the laptop; only useful as an adverse-selection filter; must beat a tree baseline; up to 4 configurations. |
| Sirignano (2019) hazard ("spatial") output layer for markout distributions (H-S1) | maybe | A good way to model the full markout distribution in ticks with few parameters; but it is a per-contract model and the tail needs many fills. |
| Lucchese et al. volume representation and per-contract thresholds | use (as feature and label conventions) | Tick-indexed volumes and per-contract label thresholds are what pooling requires; no extra trials if fixed in advance. |
| Lucchese et al. model confidence set | maybe | Sound for comparing a small model set against no-skill; overlaps the program's Holm/DSR tools; few windows in 4 months. |
| Depth-scaled OFI (Cont, Cucuringu and Zhang) | use | Unit-free across contracts by construction; also gives lagged cross-contract features (ES/NQ flow for MES) without pooling. |
| DeepLOB-style zero-shot transfer test | use (as a validation design) | A leave-one-contract-out, out-of-time test is cheap once a pooled model exists; pre-name the contract. |
| Full pooling of 2 to 3 contracts (phase 2) | maybe | Only after phase 1 passes; only contracts that match on tick regime and sigma-in-ticks; effective sample gain is limited by co-movement (Section 6.4); adds to N. |
| Partial pooling (contract indicator, shared core as in QuantNet, or random-effects shrinkage) | maybe (preferred over full pooling if phase 2 runs) | Lets each contract keep its own level while borrowing strength; shrinkage is transparent and cheap. |
| Pooling across very different contracts (e.g. MES with MNQ, or with non-equity roots) | skip | Sigma in ticks differs by 4.2x (MES vs NQ); Lucchese et al. found universal models inconsistent even within one exchange; LOBCAST warns about fixed thresholds across instruments. |
| Cloud GPU | skip for phases 1-2 | Not needed at this scale; revisit only for a grid the lead has already counted. |

##### 10. References (all full texts saved under reports/stage_e28_briefs/pages/C2_Pooled/ unless marked)

1. [quote removed: 22 words] doi 10.1080/14697688.2019.1622295. arXiv 1803.06917.
   `sirignano_cont2019_universal.pdf`.
2. Sirignano, J. A. (2019). Deep learning for limit order books. Quantitative Finance 19(4), 549-570.
   doi 10.1080/14697688.2018.1546053. arXiv 1601.01987. `sirignano2019_dl_lob.pdf`.
3. Lucchese, L., Pakkanen, M. S. and Veraart, A. E. D. (2024). The short-term predictability of returns in order book
   markets: A deep learning perspective. International Journal of Forecasting 40(4), 1587-1621.
   doi 10.1016/j.ijforecast.2024.02.001. arXiv 2211.13777. `lucchese2024_predictability.pdf`.
4. [quote removed: 23 words] [volume from general knowledge, not from a fetched page].
   arXiv 1808.03668. `zhang2019_deeplob.pdf`.
5. Prata, M. et al. (2024). LOB-based deep learning models for stock price trend prediction: a benchmark study.
   Artificial Intelligence Review 57(5). doi 10.1007/s10462-024-10715-4. arXiv 2308.01915. `prata2024_lobcast.pdf`.
6. Briola, A., Bartolucci, S. and Aste, T. (2025). Deep limit order book forecasting: a microstructural guide.
   Quantitative Finance 25(7), 1101-1131. doi 10.1080/14697688.2025.2522911. arXiv 2403.09267.
   `briola2024_microstructural_guide.pdf`.
7. Cont, R., Cucuringu, M. and Zhang, C. (2023). Cross-impact of order flow imbalance in equity markets. Quantitative
   Finance 23(10), 1373-1393. doi 10.1080/14697688.2023.2236159. arXiv 2112.13213.
   `cont_cucuringu_zhang_crossimpact.pdf`.
8. [quote removed: 21 words] arXiv 2110.05479. `wu2021_robust_representation.pdf`.
9. Koshiyama, A., Blumberg, S. B., Firoozye, N., Treleaven, P. and Flennerhag, S. (2020). QuantNet: transferring
   learning across trading strategies. arXiv 2004.03445. `koshiyama2020_quantnet.pdf`.
10. Bieganowski, B. and Slepaczuk, R. (2026). Explainable patterns in cryptocurrency microstructure. arXiv
    2602.00776. `crypto_explainable_patterns2026.pdf`.
11. [quote removed: 19 words] Frontiers
    in Artificial Intelligence. doi 10.3389/frai.2025.1616485. `frontiers_frai2025_1616485.pdf`,
    `lit_lob_transformer_pmc.html`.
12. Kolm, P. N., Turiel, J. and Westray, N. [quote removed: 17 words] 33(4), 1044-1081. doi 10.1111/mafi.12413. [full text NOT
    fetched: SSRN 403, Wiley Cloudflare challenge; details from search snippets only, unverified].
13. KANFormer for predicting fill probabilities via survival analysis in limit order books (2025). arXiv 2512.05734.
    [full text saved by the C2_LOB reader: pages/C2_LOB/dl_meets_qr_2025.txt]. Multidimensional Deep Queue-Reactive model (2025), arXiv 2501.08822
    [abstract only, unverified].
14. Hochreiter, S. and Schmidhuber, J. (1997). Long short-term memory. Neural Computation 9(8) [textbook equations;
    not fetched].
15. Hansen, P. R., Lunde, A. and Nason, J. M. (2011). The model confidence set. Econometrica 79(2) [cited via
    Lucchese et al.; not fetched].
16. DerSimonian, R. and Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3) [standard
    random-effects estimator used in Section 6.5; not fetched].
17. scikit-learn developers. Cross-validation user guide (fetched 2026-10-21). `sklearn_cross_validation.html`.
18. NVIDIA. Compare gaming laptops: GeForce RTX 30 Series (fetched 2026-10-21). `nvidia_laptop_compare_30.html`.
19. RunPod. Pricing (fetched 2026-10-21). `runpod_pricing.html`. Lambda. Pricing (fetched 2026-10-21).
    `lambda_pricing.html`.
20. Repo sources: rules/products.py lines 147-154 (tick sizes, tick values, multipliers, round-turn commission in
    cents); reports/stage_e28_briefs/A0_contract_stats.json (sigma_1m_ticks, vol_per_min_main_median; window
    2022-11-01..2023-10-31).

##### 11. Evidence table

| Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|
| Universal model data scope | Sirignano and Cont 2019 | "[quote removed: 22 words]" | sirignano_cont2019_universal.txt |
| Pooled without normalization | Sirignano and Cont 2019 | "Data from various stocks were pooled together for this purposes without any specific normalization." | sirignano_cont2019_universal.txt |
| Normalizations did not help | Sirignano and Cont 2019 | [quote removed: 33 words] | sirignano_cont2019_universal.txt |
| Universal beats stock-specific most where data are thin | Sirignano and Cont 2019 | "The universal model most strongly outperforms the stock-specific models on stocks with less data." | sirignano_cont2019_universal.txt |
| Pooled data equivalent to many years | Sirignano and Cont 2019 | [quote removed: 23 words] | sirignano_cont2019_universal.txt |
| Unseen-stock result | Sirignano and Cont 2019 | [quote removed: 27 words] | sirignano_cont2019_universal.txt |
| Longer training window better | Sirignano and Cont 2019 | "Model accuracy consistently increases as the length of the training set is increased." | sirignano_cont2019_universal.txt |
| Compute scale | Sirignano and Cont 2019 | [quote removed: 17 words] | sirignano_cont2019_universal.txt |
| 1% is significant at their scale | Sirignano and Cont 2019 | [quote removed: 21 words] | sirignano_cont2019_universal.txt |
| Sirignano 2019 is per-stock | Sirignano 2019 | [quote removed: 20 words] | sirignano2019_dl_lob.txt |
| Random validation split | Sirignano 2019 | [quote removed: 21 words] | sirignano2019_dl_lob.txt |
| Spatial vs standard network | Sirignano 2019 | [quote removed: 23 words] | sirignano2019_dl_lob.txt |
| Compute | Sirignano 2019 | "In total, model training takes over 3,000 “GPU node hours”" | sirignano2019_dl_lob.txt |
| Universal models inconsistent | Lucchese et al. 2024 | "using universal models leads to results that are partially inconsistent with those in Table 4" | lucchese2024_predictability.txt |
| Universal models fail on idiosyncratic stocks | Lucchese et al. 2024 | [quote removed: 19 words] | lucchese2024_predictability.txt |
| Transfer to unseen stocks | Lucchese et al. 2024 | "It is rather remarkable that universal models can identify predictability for “out-of-sample” stocks." | lucchese2024_predictability.txt |
| Per-ticker thresholds | Lucchese et al. 2024 | "the choice of γ is specific to the choice of window, horizon, and ticker" | lucchese2024_predictability.txt |
| Horizon | Lucchese et al. 2024 | [quote removed: 18 words] | lucchese2024_predictability.txt |
| Not tradable as is | Lucchese et al. 2024 | "we focus on mid-to-mid returns, which are not tradable in practice" | lucchese2024_predictability.txt |
| Other market structures untested | Lucchese et al. 2024 | "only Nasdaq-traded stocks were considered in this paper" | lucchese2024_predictability.txt |
| DeepLOB transfer design | Zhang et al. 2019 | [quote removed: 20 words] | zhang2019_deeplob.txt |
| DeepLOB rolling normalization | Zhang et al. 2019 | "use the mean and standard deviation of the previous 5 days’ data" | zhang2019_deeplob.txt |
| DeepLOB no costs | Zhang et al. 2019 | "we use mid-prices without transaction costs" | zhang2019_deeplob.txt |
| Generalization drop | Prata et al. 2024 | "all models exhibit a significant performance drop when exposed to new data" | prata2024_lobcast.txt |
| Hyperparameter fragility | Prata et al. 2024 | "they diverged (F1-score ⩽ 33%) during the hyperparameters search for about half of the runs" | prata2024_lobcast.txt |
| Fixed threshold across stocks distorts labels | Prata et al. 2024 | [quote removed: 26 words] | prata2024_lobcast.txt |
| Consumer GPUs used | Prata et al. 2024 | [quote removed: 22 words] | prata2024_lobcast.txt |
| Tick-regime rule | Briola et al. | [quote removed: 24 words] | briola2024_microstructural_guide.txt |
| Forecasts not actionable | Briola et al. | "their high forecasting power does not necessarily correspond to actionable trading signals" | briola2024_microstructural_guide.txt |
| Depth scaling of OFI | Cont, Cucuringu and Zhang 2023 | [quote removed: 17 words] | cont_cucuringu_zhang_crossimpact.txt |
| Lagged cross-asset OFI helps forecasting | Cont, Cucuringu and Zhang 2023 | "we show that lagged cross-asset OFIs do improve the forecasting of future returns" | cont_cucuringu_zhang_crossimpact.txt |
| Their PnL ignores costs | Cont, Cucuringu and Zhang 2023 | "the strategy ignores trading costs, as this is not the focus of our paper" | cont_cucuringu_zhang_crossimpact.txt |
| Level representation fragile | Wu et al. 2021 | [quote removed: 17 words] | wu2021_robust_representation.txt |
| Partial pooling architecture | Koshiyama et al. 2020 | [quote removed: 22 words] | koshiyama2020_quantnet.txt |
| Crypto cross-asset feature stability | Bieganowski and Slepaczuk 2026 | [quote removed: 19 words] | crypto_explainable_patterns2026.txt |
| Crypto latency caveat | Bieganowski and Slepaczuk 2026 | [quote removed: 17 words] | crypto_explainable_patterns2026.txt |
| Temporal decay (crypto) | Xiao et al. 2025 | [quote removed: 21 words] | lit_lob_transformer_pmc.txt |
| Group CV purpose | scikit-learn docs | [quote removed: 26 words] | sklearn_cross_validation.txt |
| Laptop GPU spec | NVIDIA | "[quote removed: 24 words]" (columns flattened by extraction) | nvidia_laptop_compare_30.txt |
| Cloud GPU price | RunPod | "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr" | runpod_pricing.txt |
| Cloud GPU price | Lambda | "NVIDIA A100 PCIe 40 GB 120 900 GiB 1 TiB SSD $1.99" | lambda_pricing.txt |

##### 12. Run notes

- WebSearch calls used: 5 of 60 (no budget notice seen). Discovery otherwise via the arXiv API and Crossref.
- Failures: Kolm et al. 2023 full text (SSRN 403; Wiley Cloudflare challenge); TechPowerUp spec page (bot check).
  Both logged in log.tsv; the claims that depended on them are marked [unverified] or sourced elsewhere.
- Not done: no measurement of spreads, queue sizes or cross-contract correlations (would need mbp/mbo data, outside
  this brief); the illustrative numbers in Sections 2.6, 3.5, 6.3 and 6.5 are labelled as assumptions. No timing probe
  of an LSTM on the RTX 3050 was run; the Section 8 timings are estimates from FLOP counts.
- Quote check: work/C2_Pooled/C2_Pooled_checkquotes.py matched every evidence-table quote in its saved file except 4
  split by PDF layout (hyphenation, two columns, a page number); those 4 were confirmed by hand at
  sirignano_cont2019_universal.txt:185-190, zhang2019_deeplob.txt:540-541 and 602-603, prata2024_lobcast.txt:28-29.
- Finished 2026-10-21 (PDT; see file mtime).

##### Corrections after review (Stage E.28, MathReviewer G3)

- MG3-13: sec. 0 bottom line narrowed to equity LOB studies; the crypto taker backtest nets taker fees but models no latency.
- MG3-14: sec. 5.4 notes that the table does not say whether the 4.06 to 7.00 returns are gross or net of taker fee.
- MG3-15: sec. 2.3 quote corrected to "probability mass escaping to +∞".
- MG3-16: sec. 4.3 heading now "2024 arXiv; QF 2025".
- MG3-19: sec. 1.2 quote corrected to the verbatim "step Δk = τk+1 − τk is on average 1.7 seconds in the dataset".


### 2.11 How top firms run the research process

Source file: reports/stage_e28_briefs/C2_Firms.md.

#### C2_Firms: how top trading firms run the research process (Stage E.28 methods brief, deep dive)

Worker: C2_Firms (opus, high). Started 2026-10-21 02:49 PDT. Pages ROOT: reports/stage_e28_briefs/pages/C2_Firms/
(log.tsv there lists every fetch with URL, UTC and PDT time, method, sha256). Helper scripts:
reports/stage_e28_briefs/work/C2_Firms/.

Scope and evidence rules. Everything below is what the firms themselves have published (websites, research
libraries, technical blogs, talks with a published abstract, regulatory filings) plus a few firm-affiliated papers.
Each claim carries an evidence ID (E-numbers) that points to the evidence table at the end, which holds the verbatim
quote and the saved file. Podcasts and interviews appear only as pointers and are marked so. Anything not verified
from saved full text is marked [unverified]. Most top firms publish very little about their internal research
process. A blank cell below means "nothing public found", not "the firm does not do this".

Status: complete (sections 1 to 6); finished 2026-10-21. See the "Completion" note at the end.

---

##### 1. Firm-by-firm: what is public

Each firm block uses the same headings where something is public: idea generation; data; tooling; simulation and
backtest discipline; multiple-testing and overfitting controls; holdouts and paper (test) trading; staged deployment
and capital; monitoring and decay; team structure; role of machine learning.

###### 1.1 Man AHL (Man Group, Man Institute)

The richest public record of any firm in scope, mostly through the Man AHL Academic Advisory Board write-up on
overfitting (May 2015), with Man AHL's CIO (Matthew Sargaison), the head of the AHL Dimension programme (Nick
Granger), its Chief Scientist (Anthony Ledford) and a former CERN researcher present (E1).

- Overfitting definition used in-house: a model that "describes noise rather than signal" with "little or no
  predictive power on new data" (E2).
- Controls named by the board: a range of models instead of one (model confidence set), complexity penalties,
  [quote removed: 16 words] review (E3). The parameter "heat map" test, which Campbell Harvey (board member) calls "a common approach" rather than an AHL practice: [quote removed: 16 words] (E4).
- Rejection-rate monitoring as a process metric: count how many strategies are proposed, how many die in the
  initial research phase, how many are killed in review, and how many fail test trading (E5).
- Data partitioning written down in advance: after looking at the probability of backtest overfitting (Bailey et
  al.), the CIO said AHL had [quote removed: 27 words] (E6). This is the
  closest public statement by any firm in scope to a pre-registration rule.
- Test trading on the firm's own capital before client money: "all strategies are first traded with the firm's
  capital" (E7). The test-trading window is short and is explicitly not a significance test: [quote removed: 22 words]
  but it has caught research or implementation mistakes; a model "immediately going into a large drawdown would
  certainly be a warning sign", [quote removed: 20 words] (E8, Nick Granger).
- Regime shift versus overfit: if the same breaking point shows across a range of strategies at once, a regime
  shift is likely; if only one strategy breaks, overfitting is more likely (E9).
- Expected live-versus-backtest gap as a band: [quote removed: 32 words]" (E10;
  Neil Shephard, board member, not Man staff).
- Culture and incentives (Harvey, on the board): reward high-quality research that ends in a negative result, or
  researchers will mine data; safeguards such as tracking "the number of times that researchers access the data or
  run different models" exist but can be bypassed (E11).
- The particle-physics analogy, offered by the board: CERN uses artificial data sets, control regions, strict
  in-sample and out-of-sample enforcement and replication by other teams (E12).

Firm research relevant to this program (Man-affiliated authors). Harvey and Liu (2015), "Backtesting", Journal of
Portfolio Management (Harvey sat on the Man AHL Academic Advisory Board, E1): the industry rule of thumb is a 50%
haircut to backtested Sharpe ratios (E13); the authors call that "a serious mistake" because the multiple-testing
haircut is nonlinear: the highest Sharpe ratios are only moderately penalized while marginal ones are heavily
penalized (E14). Method: take the strategy's t-ratio, adjust its p-value for the number of tests M by Bonferroni,
Holm or BHY, and convert back to a Sharpe ratio; the haircut is 1 - HSR/SR (E15). Worked example in the paper:
annualized SR 1.0 over 120 months, monthly autocorrelation 0.1, 100 tests, average correlation 0.4: the
autocorrelation-corrected SR is 0.912 and the BHY-adjusted SR is 0.438, a 52.0% haircut (E16). Their own caveat:
"we need some judgment specifying the number of tests" (E17). This is the same family of correction the program
already applies (Holm, DSR at N = 538); the paper adds the Sharpe-to-haircut mapping and the profit-hurdle function
(the minimum mean return needed at a given significance, number of tests and correlation, E94).

Man AHL on machine learning (Man Institute articles). ML "[quote removed: 16 words]", including "faster speed (e.g. daily and intra-day)"
strategies and "algorithms for trade execution and smart order-routing" (E71). The key passage for this program:
faster signals [quote removed: 39 words] (E72). The entry conditions Man states for ML: "ample amounts
of representative data, and effects that are not easily described using simpler models"; otherwise ML is "needless
and pointless complications" (E73). Bayesian ML is named as the robust choice for noisy data (E74). ML systems have
traded in AHL's multi-strategy client portfolio "since early 2014" (E75).

Pointer-grade (trade-press interview with AHL's co-CEO (its CIO at the time of E1), Risk.net 2018; journalism, not firm publication): "fewer
than one in 10 ideas make it past test trading", with a record internal reject rate (E89); an ML order router that
sends more trades to whichever route (internal algorithms, dealer algorithms, the desk) achieves better execution
(E90); and AHL has "been meticulous in recording every point at which" it has interacted with the market (E91).

Not found public for Man AHL in this pass: the internal backtest engine, the capital-allocation formula for new
models after test trading, and the decay monitoring rule beyond the board's remarks. Further Man Institute pieces on
machine learning and execution are pointers only unless listed in the evidence table.

###### 1.2 Two Sigma

- Idea generation and the scientific method: the co-founder's stated principle is [quote removed: 29 words] (E18; a Two Sigma summary of David Siegel's WSJ
  op-ed).
- Negative results as output: a well-designed experiment that disproves a hypothesis is called valuable because "it
  narrows the search space"; falsifiability is "a hallmark of good science" (E19).
- Holdout discipline, in a senior quantitative research manager's words: [quote removed: 35 words]" (E20). Failure modes he names: "I did something wrong, or I overfit,
  or the world has changed" (E21).
- Tooling and validation: researchers rely on "high-quality datasets, robust back-testing mechanisms, and sound
  validation techniques"; engineers build minimum viable products before committing to an unproven idea (E22).
- Team structure: shared feature libraries; researchers [quote removed: 16 words] (E23). Orthogonality is a stated goal: new features correlated with
  existing signals are "not usually the most valuable" (E24). Post-hoc rationalizing is named as the thing to avoid
  (E25). Source: Two Sigma's own summary of a podcast with its Head of Complex Feature Engines, so these are Two
  Sigma's published words; the podcast itself is a pointer only.
- Role of ML and AI: LLMs widen what can be studied as text; AI should "amplify" researchers' own ideas (E26).

Not found public: Two Sigma's multiple-testing rule, staged deployment and capital allocation process, and decay
monitoring.

###### 1.3 Optiver

Optiver publishes the most specific public material on order-book machine learning of any firm in scope, through
its technology blog (2025-2026).

- Data and the order-book research question: the main driver of Optiver's high-frequency strategies is "the raw
  stream of order inserts, cancellations, modifications and trades"; prediction horizons are "typically seconds to
  minutes" (E27).
- The classical pipeline, and why each idea is expensive: hand-made features, then [quote removed: 19 words] (E28). Optiver's stated move
  is to learned feature extraction from raw events, while keeping domain expertise: "The shift is from engineering
  each feature by hand towards designing architectures" (E29).
- Level 1 to Level 3: at Level 1 a weighted-average price "is probably one of the most useful signals"; deep
  learning on a single snapshot is "Probably not worth it"; the case for learned features grows with sequences and
  with Level 3 queue data, where [quote removed: 20 words] (E30).
- Four stated difficulties, each relevant to this program: low signal-to-noise ("a great model may have an accuracy
  of 52%" and "overfitting a serious concern"), non-stationarity, irregular event sampling, and long sequences (a
  100,000-event window "might cover only a minute of wall-clock time") (E31).
- Data sourcing and quality: Optiver found historical Level 3 vendor data "lacking" and became a customer, then an
  investor, of BMLL (E32). It names data defects that matter for any order-book study: 30+ near-duplicate auction
  flags, venue-specific field names, and the value of sequence numbers over timestamps for true ordering (E33).
  Backtests across "a vast range of market conditions" before live deployment are the stated purpose of the data
  (E34).
- Tooling: the research platform's single goal is to "shorten the loop from idea to validated result", and
  "Reproducibility and traceability are nonnegotiable" (E35). The research cycle is stated as [quote removed: 19 words] (E36). Feature generation is sharded by day (E37).
- Simulation-to-production parity: [quote removed: 20 words] (E38).
- Public ML competitions (pointer): Optiver ran Kaggle competitions on realized-volatility prediction and on the
  Nasdaq closing cross (2023); [unverified beyond search snippets]; Kaggle's own competition pages were not fetched; Optiver's post on the 2023 closing-cross competition was saved (optiver_kaggle_closing_cross.html) but is not used as evidence.

Not found public: Optiver's multiple-testing rule, holdout protocol, staged deployment or capital-allocation rule.

###### 1.4 Hudson River Trading (HRT)

- Role of ML: "For over a decade" HRT has integrated AI research into trading; "Deep learning is core to our
  trading" (E39). Models "drive a significant fraction of HRT's trading" (E40).
- The firm's own statement of the problem: [quote removed: 41 words] (E41).
- Data and methods (NeurIPS 2023 expo talk abstract): data that are "massive, heterogeneous, unevenly spaced,
  noisy, and bursty"; tools named are multi-task learning, sequence modeling and large language models, with
  Bayesian optimization, quasi-Newton methods and portfolio optimization for trading decisions (E42).
- Team and tooling: a "strong common technological platform", a "substantial compute cluster outfitted with
  modern GPUs", "high GPU-to-researcher ratios" (E43).

Not found public: any HRT statement on holdouts, multiple testing, staged deployment or decay monitoring.

###### 1.5 XTX Markets

- Role of ML and model history: XTX "uses state-of-the-art machine learning technology to produce price forecasts
  for over 53,000 financial instruments"; its models evolved "from econometric methods ... to trees, to neural
  networks, to modern deep learning architectures" over about 10 years (E44).
- Compute: "over 25,000 GPUs with more than 1 exabyte of usable storage" (E45; a job posting, the firm's own
  recruitment text).
- Tooling history: "The firm started out with a couple of desktops and an NFS server", and ten years later ran
  "tens of thousands of high-end GPUs" (E87; XTX's own tech blog). Its storage holds everything from "'cold'
  storage of raw market data" to short-lived data between GPU jobs (same file).

Not found public: research-process controls of any kind. XTX's UK Companies House accounts were not fetched in this
pass.

###### 1.6 Virtu Financial (SEC filings)

- Trading-day statistic (S-1, March 2014): [quote removed: 17 words] (2009-2013), attributed to "our real-time risk management strategy and technology" (E46).
  The same filing describes its trading as "designed to be non-directional, non-speculative and market neutral",
  with minimal capital at risk and "nearly instantaneous hedging" (E47). Context for this program: that P&L shape
  comes from very many small trades across many instruments with immediate hedging ("small amounts earned on
  millions of trades", E48) and co-location; it is not a benchmark a single-contract, tens-of-milliseconds retail
  program can expect. The same filing credits "top tiers of favorable brokerage, clearing and exchange fees" (E92),
  and the 10-K describes connections "through a network of co-location facilities around the world" (E93).
- Monitoring and kill rules (S-1): if the risk [quote removed: 22 words] (E49). Note: revenue outside
  limits in either direction, not only losses.
- Monitoring and kill rules (10-K FY2025): every outbound message passes preset pre-trade risk controls; "Certain
  risk controls, when triggered, result in a strategy lockdown, which requires a manual reset"; model-level limits
  on position size and exposure, with automatic exposure reduction at limits; continuous monitoring by trading and
  risk teams; daily P&L and position reconciliations; "after event reviews" of operational issues (E50).
- Adverse selection, stated as a risk factor: [quote removed: 22 words] which can leave unfavorable positions before large moves
  (E51). Competition: competitors "range from sole proprietors with very limited resources to highly sophisticated
  groups" (E52).

###### 1.7 Citadel Securities

Public material is recruitment copy only.
- Scientific framing: "Avoiding untested assumptions, we treat market problems as scientific questions"; "When the
  data supports a hypothesis, we build out large-scale strategies" (E53). Researchers "identify market signals with
  potential predictive power" with proprietary tools and large datasets, and model "the impact of trading on market
  signals" (E54).
- An FX example: a team used "machine-learning algorithms and statistical models to scrutinize a data set of
  trades", then presented to management and got "the green light" for a client proof of concept (E55): a staged,
  management-gated path, without public detail of the gate.
- Skills stressed: statistics first ("a robust statistical intuition") (E56).

Not found public: holdouts, multiple testing, deployment or monitoring rules.

###### 1.8 AQR (research library and AQR-affiliated papers)

AQR publishes papers, not process manuals. What bears on this program:
- ML in asset management (Israel, Kelly, Moskowitz 2020, "Can Machines 'Learn' Finance?"): the abstract says ML in
  asset management faces "a unique set of challenges that differ markedly from other domains" and stresses
  "economic theory and human expertise" (E68). Only the abstract was fetched; the full text (JOIM, SSRN) was not
  reachable [body unverified].
- Kelly and Xiu (2023, NBER; Kelly is at AQR and Yale): the three named difficulties are the "small data" reality
  of economic time series, weak signal-to-noise ratios, and structural instability, which "compounds" both (E69).
  These describe monthly and daily asset pricing; at order-book horizons the sample count is far larger, but the
  signal-to-noise and instability points carry over (compare Optiver E31, HRT E41).
- Replication and multiple testing (Jensen, Kelly, Pedersen 2023, Journal of Finance; AQR authors): a Bayesian
  model of factor replication finds most factors replicate and work out of sample in 93 countries, and that the
  evidence is "strengthened (not weakened) by the large number of observed factors" (E66). The paper quotes McLean
  and Pontiff: factor returns "are 26% lower out-of-sample and 58% lower post-publication" (E67). This is the
  opposing view to Harvey, Liu and Zhu (E57, E58): a Bayesian shrinkage approach to many related tests rather than a
  frequentist family-wise haircut. Its premise (economically motivated factors with a shared prior) does not hold
  for a free search over order-book configurations, so it does not license dropping the program's N-based
  corrections.
- Costs measured from the firm's own fills (Israel, Jiang, Ross 2017, citing Frazzini, Israel, Moskowitz): AQR's
  cost model is fitted on "real world execution data"; cost rises with participation rate, about 17 bps at 2% of
  daily volume versus about 28 bps at 6% (E70). The relevant practice is the method (fit the cost model on your own
  executions), not the equity numbers.

Not found public: AQR's internal holdout or staged deployment rules.

###### 1.9 Jane Street

- Role of ML: "We believe deep learning is the future of quantitative trading"; data are "mostly noise",
  "regime-y", and "our own actions influence the data we're trying to model" (E76). Models have been used "since our
  founding in 2000" and reliance has grown sharply (E78).
- Method choice is problem-driven: "large-scale machine learning, domain expertise, or pen-and-paper mathematics"
  (E78).
- Tooling: almost all software in-house, "including our critical trading and risk management systems"; team lines
  between trading, research and technology "intentionally porous" (E79). Compute went from "6 Dells stacked on the
  floor" to a 4,032-GPU data center (E77).
- Feedback loop: "Trading serves as a unique, rapid-feedback platform for ML experimentation" (E78). This is a
  firm with live capital and flow; it is not a statement about validation without live trading.

Not found public: holdouts, multiple-testing rules, deployment gates. (A 2025 SEBI interim order concerning Jane
Street's index-options trading in India exists; it concerns market conduct, not research process, and was not
fetched [pointer only].)

###### 1.10 Jump Trading

- Process statement: "Every trading strategy is grounded in research, stress-tested in real markets, and engineered
  to scale" (E80).
- The modeling problem in Jump's words: "low signal-to-noise ratio", which "demands an adaptable modeling process,
  carefully refined data, rigorous signal validation, and seamless execution" (E81).
- Decay, adverse selection and self-deception, stated as principles: "Any single source of edge erodes over time";
  "Every time you trade, it's because someone thought you were wrong"; "It's incredibly easy to fool yourself. Data
  not pristine? You'll fit the noise"; and the notebook-versus-production gap ("making it 99.9% accurate on real
  data, parsed on the fly") (E82).
- Team structure: some ML staff embedded in trading teams by market, others central (E83).

Not found public: any quantitative rule behind "rigorous signal validation" or "stress-tested in real markets".

###### 1.11 Others where public

- Capital Fund Management (CFM, Paris). Two public technical pieces bear directly on this program. (a) Rej, Seager
  and Bouchaud (2019) give a framework "to model and quantify in-sample PnL overfitting" and "compute the factor
  appropriate for discounting PnLs" (E84). (b) A 2018 technical note on execution: CFM measures implementation
  shortfall against the decision price; its rules are to benchmark against expected cost, normalize costs by trading
  activity, and accept that "conclusions should only be drawn based on sufficient data" (E85). CFM runs competing
  execution strategies live and compares their cost savings over months, framed as a multi-armed bandit where "you
  will only have your own experience" (E86). This is the clearest public example of measuring fill and cost models
  from one's own live orders, which a fill-model pilot on historical data approximates but cannot replace.
- Research Affiliates and Harvey (Arnott, Harvey, Markowitz 2018/2019, "A Backtesting Protocol in the Era of
  Machine Learning"): a seven-category checklist (research motivation; multiple testing; data and sample choice;
  cross-validation; model dynamics; complexity; research culture) (E59-E63). Items that matter most here: keep track
  of every model and variable tried, successful or not (E59); "true out-of-sample tests are only possible in live
  trading", no out-of-sample "iterations", and out-of-sample analysis must include trading costs (E60); data
  transformations and winsorization rules chosen before research starts, and only one tried (E61); minimize
  tweaking a live model; simplest practicable specification; interpret the ML model (E62); "most tests will fail"
  (E63). Also: [quote removed: 23 words] and "out of sample is not really out of sample" because
  researchers have lived through the holdout period (E64); complexity widens the gap between backtest and live
  results (E65).
- Harvey, Liu and Zhu (2016): the source of the t > 3 hurdle the program already uses: "[quote removed: 16 words]", with the authors' own caveat that 3.0 should "probably
  not" be used for every future factor (E57); and the false-discovery counts among 296 published factors (E58).
- Not covered in this pass (nothing fetched): Renaissance Technologies, D. E. Shaw, DRW, IMC, Tower Research,
  Winton. Public process material on these is believed to be sparse, but that belief is [unverified].

---

##### 2. Cross-firm view: which practices are public, and where

E-numbers are evidence IDs; "-" means nothing public was found in this pass (not that the firm lacks the practice).
"AHM" is the Arnott-Harvey-Markowitz protocol; "HL/HLZ" are Harvey-Liu (2015) and Harvey-Liu-Zhu (2016).

| Practice | Where public (evidence) | Firms with nothing public found |
|---|---|---|
| Hypothesis-first, scientific framing | Two Sigma E18-E20; Citadel Securities E53; Optiver E36; Jump E80; AHM E59 | HRT, XTX, Virtu |
| Data partition, method and expectations written down in advance | Man AHL E6 (the only explicit firm statement) | all others |
| Hidden holdout, opened once | Two Sigma E20; Man AHL E6; caution that the holdout is "not really out of sample": AHM E64 | all others |
| Count every trial; track the rejection funnel | Man AHL E5, E11 (pointer: E89); AHM E59 | all others |
| Multiple-testing haircut or shrinkage | HL E13-E17; HLZ E57-E58; JKP (AQR) E66; CFM E84 | trading firms (HRT, Jane Street, Jump, Optiver, XTX, Citadel Securities) |
| Parameter-stability ("heat map") checks | Man AHL board write-up (Harvey) E4; the write-up's own summary lists "model stability under parameter variation" (E3); AHM E61 | all others |
| Prefer the simplest model; ML only where simple models leave structure | Man AHL E3, E73; AHM E62, E65; Optiver E30; Jane Street E78 | - |
| Reproducibility; simulation honest relative to production | Optiver E35, E38; Jump E82 | - |
| Data-quality work on raw order data | Optiver E32-E33; Jump E82; Man AHL E91 (pointer) | - |
| Test trading on own capital before scale | Man AHL E7-E8; Jump E80 ("stress-tested in real markets") | - |
| Cost and fill models from own executions; live comparison of execution styles | AQR E70; CFM E85-E86; Man AHL E90 (pointer) | - |
| Real-time risk, lockdown and reconciliation | Virtu E46-E50 | - |
| Decay and regime monitoring | Man AHL E9; Jump E82; HRT E41; Jane Street E76; Optiver E31; JKP E67 | - |
| Culture that rewards good negative results | Man AHL E11; Two Sigma E19, E21; AHM E63 | - |
| ML as the traded model at short horizons | HRT E39-E42; Jane Street E76; XTX E44; Optiver E27-E31; Jump E81; Citadel Securities E55 | - |
| Shared platform, shared features, orthogonality to existing signals | Two Sigma E23-E24; HRT E43; Optiver E35 | - |

Three patterns stand out.
1. The trading firms (HRT, Jane Street, Jump, Optiver, XTX) all say, unprompted, that market data has very little
   signal, that overfitting is the central risk, and that distributions shift because other traders adapt (E31,
   E41, E76, E81, E82). None of them publishes a multiple-testing rule. Their public discipline is engineering:
   reproducibility, simulation-production parity, data quality, and fast live feedback on their own capital and
   flow.
2. The statistical controls (haircuts, written partitions, trial counts, protocols) are published by the asset
   managers and their academic circle (Man AHL, AQR, Research Affiliates, CFM, Harvey). This program already uses
   that family (Holm, DSR at N, PBO/CSCV, a sealed holdout).
3. The firms that do order-book ML at scale do it with resources this program does not have: tens of thousands of
   GPUs (XTX E45), sequence models over 100,000-event windows (Optiver E31), co-location (Virtu E93; [unverified] for the ML firms), FPGA inference (HRT E95; Optiver E96), years of
   Level 3 data across many correlated instruments (Optiver E31, E33). Two of them started small: XTX on "a couple
   of desktops and an NFS server" (E87), Jane Street on "6 Dells stacked on the floor" (E77). Neither says what
   research process it ran at that size.

---

##### 3. What transfers to a one-person retail program on a laptop, and what does not

###### 3.1 Transfers (process, not resources)

| Practice (source) | Why it transfers | Program status and gap |
|---|---|---|
| Write down data partition, methodology and expectations before looking (Man AHL E6; AHM E59-E61) | Costs nothing; the main protection a single researcher has | Already done (frozen and hashed pipeline, sealed holdout, REGISTRATION). Extend to the order-book search: labels, horizons, transforms, winsorization and the hyperparameter grid fixed before the first fit (AHM E61) |
| Count every configuration; keep a rejection funnel (Man AHL E5; AHM E59) | One person can keep a ledger; the funnel shows where ideas die | N is counted (538). Add the funnel by stage (proposed, fails CV, fails costs, fails test), which also documents nulls |
| Investigate everything on the agenda; no stop at the first good model (AHM E59) | A stopping rule is a selection rule | Declare the full grid and run all of it |
| Multiple-testing haircut at N (HL E13-E16; HLZ E57) | Arithmetic only | Holm and DSR in use. HL's mapping turns a raw Sharpe into a haircut Sharpe and a profit hurdle at N; at N = 538, marginal Sharpe ratios are cut hardest (E14) |
| Parameter heat maps; an isolated optimum is a red flag (Man AHL board write-up, Harvey E4) | Cheap on a grid already run | Report neighbors of the chosen configuration, not just its score |
| Simplest model first; ML only for structure simple models miss (Man AHL E73; Optiver E30; AHM E62) | It cuts the configuration count and the GPU need | Baseline ladder: weighted mid or imbalance, then linear or logistic, then trees, then a small sequence model |
| Simulation honest relative to production; one code path (Optiver E38; Jump E82) | Matters more for one person, with no second team to catch the gap | Build features from raw events through the same functions used live; order by exchange sequence number, not timestamp (Optiver E33) |
| Data-quality checks on raw book data (Optiver E33; Jump E82) | Defects are large relative to a weak signal | Run checks on the pilot data (flags, gaps, crossed books, sequence breaks) before any label is built |
| Expected live band, and inconsistency rules (Shephard E10; Granger E8) | A predeclared band lets a short live record falsify the model | Declare before any trading: the band and the drawdown that would be "inconsistent with" the claimed Sharpe |
| Lockdown with manual reset, including revenue outside the expected range (Virtu E49, E50) | Software only | Prop platforms enforce loss limits. Add own pre-trade limits, plus a lockdown on P&L outside the band in either direction; an unexpected gain can also mean a bug |
| Reward good negative results (Man AHL E11; Two Sigma E19) | A one-person program decides what it reports | Already the practice (nulls reported in progress.md) |
| Shard feature generation by day; resumable (Optiver E37) | The same idea at laptop scale | Matches the CLAUDE.md compute rules |

###### 3.2 Does not transfer, and why

| Practice (source) | Why not | What to do instead |
|---|---|---|
| Deep sequence models on Level 3 data across many correlated instruments (Optiver E30-E31; HRT E42; XTX E44-E45) | 4 GB VRAM and one contract over about 4 months (the USD 100 pilot cap) give far less data and compute than these firms use. Optiver's own case for deep learning rests on L3 queues and many correlated assets (E30-E31) | Small models on MBP-10 features. Deep models only if the pilot data and a larger machine allow, and only after a simple baseline shows structure |
| Alpha at horizons of milliseconds to seconds (Optiver E27, E31; HRT E41) | About tens of milliseconds to Aurora, no co-location, and a back-of-queue fill assumption. Man AHL says very fast effects are "too fast" to capture as alpha even for it, but useful in execution (E72) | Target horizons where tens of milliseconds do not decide the fill. Treat very short predictability first as an execution aid (when to post, when to pull), measured in the pilot's markouts |
| Virtu-style daily P&L (1 losing day in 1,238) (E46-E48) | Market neutral across many instruments, with immediate hedging, co-location (E93) and top fee tiers (E92) | No benchmark value for a single contract; cite only as the monitoring design |
| Test trading on own capital for 2-3 months before scale (Man AHL E7-E8) | V43 and the 2026-10-18 record: no paper trading for now, and no model trades before it passes | After a pass (the lead's decision), the prop evaluation account plays the same role: a mistake-catcher with a predeclared inconsistency rule, not a significance test (E8) |
| Live A/B and bandit comparison of execution styles (CFM E86; Man AHL E90) | Needs many of one's own orders; a 1-lot, low-frequency program fills few orders, and CFM says "conclusions should only be drawn based on sufficient data" (E85) | The pilot's historical fill and markout model, under a conservative queue rule, until there is a live record. Log every order and fill from day one (E91) |
| Independent review by other teams; CERN-style replication (Man AHL E3, E12) | One person | Already substituted: independent fable verification of every verdict number, and adversarial review of declarations |
| Shared feature libraries, orthogonality to the firm's signals (Two Sigma E23-E24) | No signal book | Partial: check new order-book features against the program's own 64-feature library and earlier failed rules, so the search does not re-find a known null |
| Bayesian replication across factor families (JKP E66) | Assumes economically motivated factors with a shared prior; a configuration search over order-book models has no such structure | Keep frequentist N-based control (Holm, DSR, PBO); a Bayesian layer could be added only as a reported extra, never in place of them |
| Proprietary execution history (Man AHL E91) | None exists yet | The pilot purchase is the substitute; live logs, once trading starts, are the only route to it |

---

##### 4. Minimum research process for the order-book ML search under V43 (draft for the lead)

This is a worker's draft for the lead to accept, change or reject. It sets no thresholds, selection rules or
verdicts: those are the lead's to pre-register. Each step cites the firm practice it borrows. V43's binding
conditions (frozen and hashed model, features, labels, window, hyperparameters and code before any outcome read;
every configuration in N; purged and embargoed CV on discovery data; one test on data that never selected the
model; Holm, net Sharpe, DSR at N and PBO; costs from the pilot's measured fill and adverse-selection model, never
touched-means-filled; no trading before a pass) are taken as given and not restated as options.

1. Economics gate before any model (AHM E59 research motivation; Optiver E31 low signal-to-noise). From the Part B
   pilot, state per state of the book what a 1-lot passive order earns before prediction: spread captured, minus
   the adverse-selection markout at 1, 10 and 60 s, minus fees. The model's job is then defined as a required edge
   over that baseline. Illustration (a worker's derivation, not from any source): if a trade wins or loses one tick
   with probability p and 1 - p, and the round-trip cost is c ticks, the expected value per trade is
   (2p - 1 - c) ticks, so the break-even p is p* = (1 + c)/2. A "great model" at 52% accuracy (Optiver E31) breaks
   even only when c <= 0.04 ticks. The real payoff of a passive order is not symmetric, so the lead should define
   the edge from the pilot's measured markouts, not from this toy.
2. A written protocol, frozen before the first fit (Man AHL E6; AHM E59-E62): discovery months, CV folds with purge
   and embargo lengths, the untouched test period; labels and horizons; the feature list and every transform and
   winsorization rule (one each, AHM E61); the model ladder and the full hyperparameter grid; the N accounting
   rule; and a commitment to run the whole grid, with no stop at the first good result (AHM E59).
3. Data-quality pass on the pilot data before labels (Optiver E33; Jump E82): ordering by sequence number, gap and
   crossed-book checks, flag inventory, session and roll handling. Defects found are fixed in code, versioned, and
   frozen with the pipeline.
4. Baseline ladder, simplest first (Man AHL E73; Optiver E30; AHM E62): (a) no-model passive baseline (step 1);
   (b) one-feature rules such as weighted mid or queue imbalance; (c) linear or logistic on a small hand-built set;
   (d) gradient-boosted trees; (e) a small sequence model sized to 4 GB of VRAM, only if (c) or (d) show structure
   net of costs in CV. Every rung counts into N. A rung advances only by a margin declared in step 2.
5. Cost-aware labels and evaluation (V43; AQR E70; CFM E85): fills from the frozen back-of-queue rule; P&L net of
   fees and markouts; costs normalized by trading activity (CFM rule 2, E85). Report gross accuracy and net P&L
   side by side, so a model that predicts well but loses to adverse selection shows up as such.
6. Robustness inside discovery data only (Man AHL board write-up, Harvey E4; Man AHL E9): neighbor heat maps around the chosen configuration;
   stability by month and by volatility regime; if every configuration breaks at the same date, record a regime
   change, not a model failure (E9).
7. Statistics at N (program bar; HL E15-E16; Shephard E10): Holm, DSR at N, PBO/CSCV as now, plus, as reported
   extras, the Harvey-Liu haircut Sharpe and profit hurdle at N with an estimated average correlation, and an
   expected live band (claimed Sharpe plus or minus a model-error margin) declared before the test.
8. One test, no iterations (V43; AHM E60; Two Sigma E20): open the untouched period once. A failure ends that
   model; no retuning on the test and no "small fix" rerun. Record the result in the funnel (Man AHL E5).
9. After a pass only (the lead's call, outside this brief): the smallest size on a prop account as a 2-3 month
   mistake-catcher with the inconsistency rule declared in advance (Man AHL E8); pre-trade limits and a lockdown
   with manual reset, including P&L outside the band in either direction (Virtu E49-E50); every order, fill and
   cancel logged to refit the fill model from own executions (AQR E70; CFM E86; Man AHL E91); decay judged against
   the declared band, never by eye (Jump E82).
10. Compute on the laptop (Optiver E37; CLAUDE.md compute rules): shard by day, resumable, nice 10, one GPU job;
    the deep rung of the ladder may need the "more powerful machine" noted in the 2026-10-18 record, which is a
    reason to keep rungs (b) to (d) first.

What the firms' public record cannot supply: none of the firms in scope publishes a holdout length, a fold
design, a multiple-testing threshold or a capital-allocation rule for short-horizon ML. Those parameters have to
come from the program's own pre-registration and the statistical briefs (C2_AFML, C2_StatsRMT), not from firm
practice.

---

##### 5. Evidence table

Every quote below was checked as a verbatim substring (whitespace and curly-quote normalized) of the saved file's
text by reports/stage_e28_briefs/work/C2_Firms/C2_Firms_verify.py (94 of 94 pass). Files are under
reports/stage_e28_briefs/pages/C2_Firms/; URLs, fetch times and sha256 are in log.tsv there. "..." joins
separate verbatim segments from the same file. Rows marked POINTER-GRADE are trade-press interviews, not firm
publications.

| ID | Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|---|
| E1 | Board participants include Man AHL CIO, Dimension head, Chief Scientist, ex-CERN analyst; Harvey on the board | Man Group, "Overfitting and Its Impact on the Investor", Man AHL Academic Advisory Board, May 2015 | [quote removed: 43 words]" | man_overfitting_investor_2015.html |
| E2 | Overfitting definition | same | [quote removed: 36 words] | man_overfitting_investor_2015.html |
| E3 | Controls named: range of models, complexity penalty, parameter stability, independent review, rejection rate | same (overview) | [quote removed: 47 words] | man_overfitting_investor_2015.html |
| E4 | Parameter heat-map test | same (Campbell Harvey, board member, describing "a common approach") | [quote removed: 48 words] | man_overfitting_investor_2015.html |
| E5 | Rejection-rate monitoring across research, review, test trading | same (Jamil Baz, Man GLG) | [quote removed: 57 words] | man_overfitting_investor_2015.html |
| E6 | Written-in-advance data partitioning, methodology and expectations at AHL | same (Matthew Sargaison, CIO Man AHL, replying to Harvey on Bailey et al.) | [quote removed: 45 words] | man_overfitting_investor_2015.html |
| E7 | Strategies first traded with firm capital | same [quote removed: 21 words] | man_overfitting_investor_2015.html |
| E8 | Test trading 2-3 months, not a significance test; catches mistakes; drawdown inconsistency | same (Nick Granger) | [quote removed: 97 words] | man_overfitting_investor_2015.html |
| E9 | Common break across strategies = regime shift; single break = overfit | same (Anthony Ledford, Chief Scientist, Man AHL) | [quote removed: 43 words] | man_overfitting_investor_2015.html |
| E10 | Expected live Sharpe band from model error | same (Neil Shephard) | [quote removed: 48 words] | man_overfitting_investor_2015.html |
| E11 | Reward high-quality negative results; data-access tracking safeguards can be bypassed | same (Campbell Harvey) | [quote removed: 48 words] | man_overfitting_investor_2015.html |
| E12 | CERN practices: artificial datasets, control regions, strict IS/OOS, replication | same | [quote removed: 28 words] | man_overfitting_investor_2015.html |
| E13 | 50% haircut is the industry rule of thumb | Harvey, C. R. and Liu, Y. (2015), "Backtesting", Journal of Portfolio Management, Fall 2015 (Duke-hosted reprint) | "[quote removed: 19 words]" | harvey_liu_2015_backtesting.pdf |
| E14 | Haircut is nonlinear; top Sharpe ratios lightly penalized, marginal heavily | same | [quote removed: 41 words] | harvey_liu_2015_backtesting.pdf |
| E15 | Method uses Bonferroni, Holm, BHY on p-values; t-ratio 3.0 may not survive multiple tests | same | [quote removed: 39 words]" | harvey_liu_2015_backtesting.pdf |
| E16 | Worked example: SR 1.0, 120 months, 100 tests, rho 0.4 -> BHY SR 0.438, haircut 52.0% | same | [quote removed: 61 words]" | harvey_liu_2015_backtesting.pdf |
| E17 | Number of tests needs judgment | same | "Finally, we need some judgment specifying the number of tests." | harvey_liu_2015_backtesting.pdf |
| E18 | Two Sigma: hypotheses then measurement, learning, adjustment across whole process | Two Sigma, "WSJ op-ed by David Siegel: Investing and the scientific method" (Two Sigma insights page) | [quote removed: 28 words] | twosigma_siegel_scientific_method.html |
| E19 | Negative results narrow the search space; falsifiability | Two Sigma, "Why Failure Is an Option—in Science" | [quote removed: 35 words]" | twosigma_failure_option.html |
| E20 | Hidden out-sample opened once | same (senior quantitative research manager) | [quote removed: 52 words] | twosigma_failure_option.html |
| E21 | Named failure modes | same | [quote removed: 21 words] | twosigma_failure_option.html |
| E22 | Datasets, back-testing, validation; MVPs before commitment | same | [quote removed: 40 words]" | twosigma_failure_option.html |
| E23 | Shared feature libraries and shared platform | Two Sigma, page on Ben Wellington (Head of Complex Feature Engines) on the Flirting with Models podcast | [quote removed: 22 words] | twosigma_wellington_feature_engines.html |
| E24 | Orthogonality: correlated features are less valuable | same | [quote removed: 38 words] | twosigma_wellington_feature_engines.html |
| E25 | Test rigorously, avoid post-hoc rationalizing | same | [quote removed: 47 words] | twosigma_wellington_feature_engines.html |
| E26 | AI amplifies researcher ideas | same | [quote removed: 18 words] | twosigma_wellington_feature_engines.html |
| E27 | Optiver HFT driven by raw order events; horizons seconds to minutes | Optiver technology blog, K. Rao, "The trading problem: why market data is a deep learning challenge", 6 Oct 2026 | [quote removed: 37 words] | optiver_blog_why-market-data-is-a-deep-learning-challenge.html |
| E28 | Classical feature pipeline: each idea requires dataset regen, retrain, backtest | same | [quote removed: 33 words] | optiver_blog_why-market-data-is-a-deep-learning-challenge.html |
| E29 | Shift to architecture design, domain expertise kept | same | [quote removed: 44 words] | optiver_blog_why-market-data-is-a-deep-learning-challenge.html |
| E30 | L1 weighted mid useful; DL on one snapshot not worth it; L3 queue position informative | same | [quote removed: 48 words] | optiver_blog_why-market-data-is-a-deep-learning-challenge.html |
| E31 | Four difficulties: SNR (52% accuracy), non-stationarity, irregular sampling, long sequences | same | [quote removed: 64 words] | optiver_blog_why-market-data-is-a-deep-learning-challenge.html |
| E32 | Optiver found vendor L3 data lacking; became BMLL customer then investor | Optiver, "Optiver and BMLL: A new approach to Level 3 market data", 13 May [quote removed: 41 words]" | optiver_bmll_level3.html |
| E33 | L3 data defects: 30+ auction flags; venue field names; sequence numbers | Optiver/BMLL case study PDF (download linked from E32 page) | "[quote removed: 44 words]" | optiver_bmll_case.pdf |
| E34 | Backtests across many conditions before live | same | [quote removed: 25 words] | optiver_bmll_case.pdf |
| E35 | Platform goal: shorten idea-to-validated-result loop; reproducibility nonnegotiable | Optiver technology blog, "Research at scale: Orchestrating ML for systematic trading" (R. Hahn talk), 18 Dec 2025 | [quote removed: 34 words] | optiver_blog_research-at-scale.html |
| E36 | Research cycle stated | same | [quote removed: 26 words] | optiver_blog_research-at-scale.html |
| E37 | Feature generation sharded by day | same | [quote removed: 38 words] | optiver_blog_research-at-scale.html |
| E38 | Simulation honest relative to production | Optiver technology blog, Daniel B., "Designing for latency and research iteration", 20 Jul 2026 | [quote removed: 20 words] | optiver_blog_designing-for-latency-and-iteration.html |
| E39 | HRT: AI for over a decade; deep learning core | Hudson River Trading, "Machine Learning at HRT" page | [quote removed: 31 words] | hrt_machine_learning.md |
| E40 | Models drive a significant fraction of HRT trading | same | "accelerate the development of models that drive a significant fraction of HRT’s trading." | hrt_machine_learning.md |
| E41 | Low signal, overfit risk, distribution shift, adversarial adaptation | same | [quote removed: 41 words] | hrt_machine_learning.md |
| E42 | HRT data properties and methods (NeurIPS 2023 expo abstract) | NeurIPS 2023 Expo Talk Panel, "Machine Learning and Optimization for Automated Trading at HRT" (abstract page) | [quote removed: 52 words] | neurips2023_hrt_expo.html |
| E43 | Common platform, GPU cluster, GPU-to-researcher ratio | HRT ML page | "[quote removed: 16 words]" | hrt_machine_learning.md |
| E44 | XTX forecasts for 53,000 instruments; models evolved econometrics->trees->NNs->DL | XTX Markets job posting (Greenhouse), firm boilerplate | "[quote removed: 49 words] | xtx_greenhouse_job.html |
| E45 | XTX compute scale | same | [quote removed: 17 words] | xtx_greenhouse_job.html |
| E46 | Virtu one losing day in 1,238 (2009-2013) | Virtu Financial, Form S-1, March 2014 (SEC EDGAR via Wayback) | [quote removed: 28 words] | virtu_s1_2014.htm |
| E47 | Market-neutral, minimal capital at risk, instantaneous hedging | same | "[quote removed: 46 words] | virtu_s1_2014.htm |
| E48 | Income from small amounts on millions of trades | same | "comprised of small amounts earned on millions of trades on various exchanges" | virtu_s1_2014.htm |
| E49 | Lockdown when revenue outside preset limits | same | [quote removed: 26 words] | virtu_s1_2014.htm |
| E50 | Pre-trade controls, lockdown with manual reset, model limits, continuous monitoring, reconciliation, after-event reviews | Virtu Financial, Form 10-K FY2025 (SEC EDGAR via Wayback) | [quote removed: 112 words] | virtu_10k_fy2025.htm |
| E51 | Adverse selection risk factor | same | [quote removed: 39 words] | virtu_10k_fy2025.htm |
| E52 | Competitors range from sole proprietors to sophisticated groups | same | "Our competitors range from sole proprietors with very limited resources to highly sophisticated groups" | virtu_10k_fy2025.htm |
| E53 | Citadel Securities: market problems as scientific questions | Citadel Securities careers, Quantitative Research page (via Wayback) | "[quote removed: 26 words]" | citsec_qr_careers.html |
| E54 | Signals and market impact modelling | same | "[quote removed: 18 words]" | citsec_qr_careers.html |
| E55 | FX ML project, management green light | Citadel Securities career perspectives, FX liquidity provision profile (via Wayback) | "[quote removed: 34 words] | citsec_fx_mm.html |
| E56 | Statistics intuition stressed | Citadel Securities, Candidate FAQs: Quantitative Research (via Wayback) | [quote removed: 36 words] | citsec_qr_faq.html |
| E57 | t > 3 hurdle for new factors; not universal | [quote removed: 19 words] 29(1) (Duke copy) | "[quote removed: 33 words] | hlz_2016_cross_section.pdf |
| E58 | Most claimed findings likely false; counts of false discoveries | same | "[quote removed: 31 words] | hlz_2016_cross_section.pdf |
| E59 | Protocol: keep track of everything tried; investigate full agenda | Arnott, R., Harvey, C. R. and Markowitz, H. (2018/2019), "A Backtesting Protocol in the Era of Machine Learning", SSRN 3275654 / J. Financial Data Science 1(1); Exhibit 2 (third-party-hosted SSRN copy) | [quote removed: 53 words] | arnott_harvey_markowitz_2018_protocol.pdf |
| E60 | Protocol: OOS only in live trading; no OOS iterations; OOS must include costs | same, Exhibit 2 | "[quote removed: 58 words] | arnott_harvey_markowitz_2018_protocol.pdf |
| E61 | Protocol: transformations, winsorization chosen in advance | same, Exhibit 2 | "[quote removed: 35 words] | arnott_harvey_markowitz_2018_protocol.pdf |
| E62 | Protocol: minimize tweaking live model; simplest specification; interpret ML | same, Exhibit 2 | "[quote removed: 47 words] | arnott_harvey_markowitz_2018_protocol.pdf |
| E63 | Protocol: culture; most tests fail | same, Exhibit 2 | "[quote removed: 27 words]" | arnott_harvey_markowitz_2018_protocol.pdf |
| E64 | k-fold tuning of 10 hyperparameters on 50 years is a terrible idea; OOS not really OOS | same, body text | [quote removed: 53 words] | arnott_harvey_markowitz_2018_protocol.pdf |
| E65 | Complexity widens backtest-live slippage | same, body text | [quote removed: 23 words] | arnott_harvey_markowitz_2018_protocol.pdf |
| E66 | JKP (AQR authors): factors replicate; Bayesian; strengthened by number of factors | Jensen, T. I., Kelly, B. and Pedersen, L. H. (2023), "Is There a Replication Crisis in Finance?", Journal of Finance 78(5) (CBS publisher version) | [quote removed: 61 words] | jkp_2023_replication_crisis.pdf |
| E67 | McLean-Pontiff decay figures as quoted by JKP | same | "are 26% lower out-of-sample and 58% lower post-publication." | jkp_2023_replication_crisis.pdf |
| E68 | AQR (Israel, Kelly, Moskowitz) ML in asset management: unique challenges; theory and expertise [abstract only] | AQR, "Can Machines 'Learn' Finance?", Journal of Investment Management 2020 (AQR abstract page; full text not fetched) | [quote removed: 39 words] | aqr_can_machines_learn_finance.html |
| E69 | Small data, weak SNR, structural instability | Kelly, B. (Yale, AQR) and Xiu, D. (2023), "Financial Machine Learning", NBER WP 31502 | [quote removed: 47 words] | kelly_xiu_2023_financial_ml_nber.pdf |
| E70 | AQR cost model from live execution data; participation rate drives cost | Israel, R., Jiang, S. and Ross, A. (AQR) (2017), "Craftsmanship Alpha: An Application to Style Investing", SSRN 3034472 (third-party-hosted copy) | [quote removed: 58 words] | aqr_craftsmanship_alpha_2017.pdf |
| E71 | Man AHL: ML useful where data abundant; used in faster strategies and execution/smart order routing | Man Institute, "An Introduction to Machine Learning" (Man AHL) | [quote removed: 66 words] | man_intro_machine_learning.html |
| E72 | Man AHL: very fast effects too fast for alpha at scale, valuable in execution | same | [quote removed: 53 words] | man_intro_machine_learning.html |
| E73 | Man AHL: ML needs ample representative data and effects simple models miss | same | [quote removed: 47 words] | man_intro_machine_learning.html |
| E74 | Man AHL: Bayesian ML for noisy data | same | [quote removed: 29 words] | man_intro_machine_learning.html |
| E75 | Man AHL trading ML systems in client multi-strategy portfolio since early 2014 | Man Institute, "The Rise of Machine Learning" | [quote removed: 21 words] | man_rise_of_ml.html |
| E76 | Jane Street: deep learning future; data mostly noise; regime-y; own actions influence data | Jane Street, "Machine Learning at Jane Street" page | "[quote removed: 43 words]" | janestreet_machine_learning.html |
| E77 | Jane Street compute history | same | [quote removed: 27 words] | janestreet_machine_learning.html |
| E78 | Jane Street: rigorous and pragmatic; ML vs domain expertise vs pen-and-paper; rapid feedback; models since 2000 | Jane Street, "What we do" overview | [quote removed: 63 words] | janestreet_what_we_do.html |
| E79 | Jane Street: in-house software incl. risk systems; porous team lines | same | [quote removed: 34 words] | janestreet_what_we_do.html |
| E80 | Jump: strategies grounded in research, stress-tested in real markets | Jump Trading home page | "Every trading strategy is grounded in research, stress-tested in real markets, and engineered to scale." | jump_home.html |
| E81 | Jump: low SNR; adaptable modeling, refined data, rigorous signal validation | Jump Trading, AI/ML page | [quote removed: 29 words] | jump_ai-ml.html |
| E82 | Jump: edge decays; adverse selection; fooling yourself; notebook vs real data | same | [quote removed: 71 words] | jump_ai-ml.html |
| E83 | Jump team structure: embedded and central ML | same | [quote removed: 24 words] | jump_ai-ml.html |
| E84 | CFM: framework to quantify in-sample PnL overfitting and discount | Rej, A., Seager, P. and Bouchaud, J.-P. (Capital Fund Management) (2019), "How should you discount your backtest PnL?", arXiv:1902.01802 | [quote removed: 33 words] | cfm_rej_seager_bouchaud_2019_discount_backtest.pdf |
| E85 | CFM execution: implementation shortfall metric; rules: benchmark, normalize by activity, need time | CFM Technical Note, "Improving Trade Execution Systematically", May 2018 | "[quote removed: 56 words] | cfm_2018_improving_execution.pdf |
| E86 | CFM: live competing execution strategies, bandit framing, own experience only | same | [quote removed: 48 words]" | cfm_2018_improving_execution.pdf |
| E87 | XTX started on two desktops and an NFS server | XTX Tech Blog, "TernFS: an exabyte scale, multi-region distributed filesystem" | [quote removed: 37 words] | xtx_ternfs.html |
| E88 | XTX storage spans raw market data to GPU job data | XTX Tech Blog, TernFS | [quote removed: 23 words] | xtx_ternfs.html |
| E89 | POINTER-GRADE (trade-press interview): fewer than 1 in 10 ideas pass test trading at AHL; record reject rate | Risk.net, "Quant hedge fund of the year: Man AHL", Risk Awards 2018 (journalist quoting M. Sargaison) | [quote removed: 40 words] | risknet_man_ahl_2018.html |
| E90 | POINTER-GRADE (trade press): ML order router allocates trades to routes by achieved execution | same | [quote removed: 35 words]" | risknet_man_ahl_2018.html |
| E91 | POINTER-GRADE (trade press): AHL records every market interaction | same | [quote removed: 22 words] | risknet_man_ahl_2018.html |
| E92 | Virtu fee tiers | Virtu S-1, March 2014 | [quote removed: 16 words] | virtu_s1_2014.htm |
| E93 | Virtu co-location network | Virtu 10-K FY2025 | "to exchanges and other electronic venues through a network of co-location facilities around the world" | virtu_10k_fy2025.htm |
| E94 | Profit hurdle function: required mean return at given significance, tests, correlation | Harvey and Liu (2015), "Backtesting" | [quote removed: 45 words] | harvey_liu_2015_backtesting.pdf |
| E95 | HRT: FPGA inference devices (job posting) | HRT, machine learning page (HAIL inference research engineer posting) | "novel inference devices like ASICs and FPGAs (both off-the-shelf and in-house)" | hrt_machine_learning.md |
| E96 | Optiver: production latency may require FPGA inference hardware | Optiver blog, "Why market data is a deep learning challenge" | [quote removed: 16 words] | optiver_blog_why-market-data-is-a-deep-learning-challenge.html |

---

##### 6. Failures, gaps and negative evidence

Negative evidence (searched for, not found in public firm material):
- No firm in scope publishes a holdout length, a cross-validation design, a multiple-testing threshold, a
  capital-allocation formula for new models, or a quantitative decay rule. The closest are Man AHL's written
  partition rule (E6), its 2-3 month test-trading window (E8), and Virtu's lockdown rules (E49-E50).
- The HFT and market-making firms (HRT, Jane Street, Jump, Optiver, XTX, Citadel Securities) publish nothing on
  multiple testing. Their public statements are about low signal, overfitting risk, non-stationarity and
  engineering discipline.
- Two Sigma: nothing public found on multiple testing, staged deployment or capital allocation.

Fetch failures and routes taken (all logged in pages/C2_Firms/log.tsv):
- hudsonrivertrading.com: curl 403 and `scrapling extract get` failed. robots.txt was read first (it allows general
  crawling except /wp-json/ and named AI bots; decision logged), then `scrapling extract fetch` succeeded.
- sec.gov: 403 to curl. Virtu's S-1 (2014) and 10-K (FY2025) came from Wayback raw (id_) captures of the EDGAR
  URLs. The first Wayback attempt saved a frame page, which was deleted (noted in the log).
- citadelsecurities.com: 403 to curl; the three pages used are Wayback raw captures.
- Not obtained in full text: AQR "Can Machines 'Learn' Finance?" (SSRN blocked per READER_RULES; JOIM needs a
  login), so only its abstract is cited (E68); Frazzini, Israel and Moskowitz "Trading Costs" (SSRN), so its figures
  are cited only as quoted in Israel, Jiang and Ross (E70); Suhonen, Lennkh and Perez (2017) on 215 bank
  alternative-beta strategies (a reported median 73% fall in Sharpe from backtest to live): secondary summaries
  only, [unverified], not used in the text.
- Third-party hosting: the Arnott-Harvey-Markowitz and Craftsmanship Alpha PDFs are SSRN working-paper copies on
  smallake.kr. The text carries SSRN's "Electronic copy available" footer, but it was not cross-checked against the
  published journal versions.
- Paywalled or not fetched: Risk.net (one profile was readable and is cited as POINTER-GRADE only, E89-E91), a 2016
  Bloomberg piece on Man AHL's ML (not used), The Pragmatic Engineer's Optiver profile (subscription), the Optiver
  Kaggle competition pages, XTX's Companies House accounts, and the SEBI order on Jane Street.
- Firms not researched in this pass: Renaissance Technologies, D. E. Shaw, DRW, IMC, Tower Research, Winton.

Budget: WebSearch 21 of 60 calls, with no budget notice received. No Firecrawl calls. Scrapling was used once
(HRT), after the robots check. No market data, keys, Databento, broker or TopstepX access.

Completion: sections 1 to 6 are written. The section 4 process is a draft for the lead's decision. It sets no
thresholds or selection rules.

##### Corrections after review (Stage E.28, MathReviewer G6)

- MG6-15: E4 speaker changed from "same (NS)" to Campbell Harvey (board member, "a common approach"); the section 1.1 sentence, the section 2 table row, the section 3 row and the section 4 step 6 cite now read "Man AHL board write-up (Harvey) E4", with the write-up's own summary item "model stability under parameter variation" (E3) in the section 2 row. The "Man AHL E4" practice claim is no longer made.
- MG6-16: "co-location" cites Virtu E93 and is marked [unverified] for the ML firms; "FPGA inference" cites new rows E95 (HRT) and E96 (Optiver). The two quotes were checked by grep against the saved pages (hrt_machine_learning.md, optiver_blog_why-market-data-is-a-deep-learning-challenge.html.txt); they are not in C2_Firms_verify.py, so the "94 of 94" statement in section 5 covers E1-E94 only.
- MG6-17: the Kaggle sentence now says Kaggle's own pages were not fetched and Optiver's saved closing-cross post is not used as evidence; the pointer stays [unverified beyond search snippets].
- MG6-18: "AHL's CIO" changed to "AHL's co-CEO (its CIO at the time of E1)".
- MG6-19: E32 quote extended with the "customers ... and, eventually, investors" sentence (the saved text splits it across lines; E32 is therefore also outside the earlier 94-of-94 script check in its extended form).
- MG6-20: E78 quote extended with [quote removed: 16 words]
- MG6-21: E9 speaker set to Anthony Ledford, Chief Scientist, Man AHL.


## Part 3 (C3). Does the missing mathematics explain the program's failures?

Draft by the lead, 2026-10-21 02:31 PDT, from C1's inventory (reports/stage_e28_briefs/C1_inventory.md sections
2 to 4) and the returns it quotes, with the C2 deep dives' evidence on latency, decay and fees (added 05:18 PDT).

### Answer

No. Costs, statistical power and data granularity were the binding constraints: by C1's tally POWER is named in
seven returns, COST in five and GRAN in three, and the cost gap is the one no estimator closes. The missing mathematics is a consequence of the data decision, not an independent cause. Almost
every method the program never used needs event-time order-book or trade data. The program never had that data
outside two sealed MES days and five cost-calibration dates per contract. On the data it did have, the methods it
used were adequate to show that there was nothing to find at retail cost.

### The evidence, item by item

1. **No return names a missing method as the cause of a failure.** C1 tabulates the binding constraint each
   return names (C1 section 3). COST (a gross edge below the round trip) appears in D.1b, D.1d, E.12, E.17 and E.20.
   POWER appears in D.1, D.1e, E.13, E.14, E.21, E.23 and E.25. GRAN (granularity) appears explicitly in D.1, D.1b
   (C-H4) and E.25. PROP and ACCESS appear in D.1g, E.13, E.15, E.19, E.21 and E.25. In C1's words: "No return names a missing
   mathematical method as the cause of a failure".

2. **The cost gap was an order of magnitude, not a modelling margin.** D.1b: "[quote removed: 17 words]" (progress.md:902), and
   "every pattern large enough to pay for costs is statistically indistinguishable from noise" (progress.md:903).
   E.20: "[quote removed: 20 words]"
   (E.20_RETURN.md:562-564). A better estimator of the same 1-minute-bar signal cannot close a gap of 20 times.

3. **Where more flexible models were used on the same data, they failed as well.** E.12's Gate 0 (ridge and
   LightGBM over 64 features, 27 products, 4.8 years) found no gross edge at 1.5 times cost after Holm: "[quote removed: 16 words]" (E.12_RETURN.md:683-685). E.20's pooled search
   failed on cost (E.20_RETURN.md:562-564). Non-linear models had their chance on the bar data and found nothing
   that pays the round trip.

4. **Several "never-used" methods reduce, on 1-minute bars, to things the program did test.** On bar closes an
   Ornstein-Uhlenbeck fit is an AR(1) reversal rule. Family C's high-frequency reversals failed on hit rate and cost:
   "[quote removed: 17 words]" (progress.md:626).
   Hidden Markov regimes stand where the deterministic volatility-regime gates stood (D-H1, the VXN bands, G9; C1
   section 2). Fractional differencing and wavelets re-express the same price series; neither adds information that
   the 64-feature library lacked. These methods would have changed the parametrization, not the information set.

5. **The powered nulls were powered.** D.1f's MES null: "[quote removed: 32 words]"
   (progress.md:2094). A method cannot find an effect that a powered test bounds below the cost of trading it.

6. **The underpowered nulls are limited by history, not by technique.** E.21: "A Sharpe of 0.5 would need about 25
   years of data to pass" and "Databento's GLBX.MDP3 has nothing before 2010" (E.21_RETURN.md:19-20; :650). E.23:
   "[quote removed: 24 words]" (E.23_RETURN.md:678-679). Bayesian shrinkage or a Romano-Wolf step-down would change the bar
   modestly. They do not create the decades of data that slow, low-Sharpe strategies need. The one place better
   statistics would have mattered is the size of the multiple-testing penalty at N = 538, and even there the best
   pre-Holm result (NG h60, t 2.51) is below the program's t > 3.0 bar on its own.

7. **The data decision was deliberate, and it is what kept these methods out.** V22 chose "more history, not finer
   data" (docs/DECISIONS.md:394-395). The ML v2 rules fixed "F13 no tick or order-book data | V2.1: one-minute OHLCV
   only, in every phase" (E.11_RETURN.md:298). The one order-book study planned, D.1g (a queue-position fill model on
   181 purchased MBO days), was closed unrun because TopstepX fills a resting limit only on a trade-through and
   Topstep prohibits exploiting sim queue position (docs/DECISIONS.md:30-46). So the program could not price passive
   execution, which is the one lever that changes the cost arithmetic.

### Where the missing mathematics does matter: the new direction

The methods that were never used matter for what comes next, not for what failed. The cost side is where they
change the arithmetic. A passive order does not pay the spread, but it is filled more often when the price moves
against it (adverse selection), and it waits in a queue. Pricing that trade-off needs the fill-probability and
queue mathematics (Cont-Stoikov-Talreja, queue-reactive models, survival models of execution time), arrival-intensity
models (Hawkes) and, if any signal is found, a quoting policy (Avellaneda-Stoikov and Gueant). None of these can
run on 1-minute bars. All of them can run on the pilot's order-book data.

Three honest limits, all already on the record:
- **Latency.** E.25: "information is priced within one to five seconds on ES, NQ, ZN and CL"
  (E.25_RETURN.md:330), below what a retail system can act on reliably. Directional order-flow
  prediction at sub-second horizons is the territory where published order-book ML works, and it is the territory
  the program cannot reach. Methods that work at retail latency must work at horizons of seconds to a minute, where
  the published predictability is much weaker. The deep dives agree: deep OFI's effective horizon is about two
  price changes, "milliseconds to half a second", and its one retail-style replication failed in a forward test
  because of processing delay (C2_OFI section 13); part of the Hawkes excitation in futures order flow, the fast localized kind
  that market orders produce, acts at about 0.3 ms (C2_Hawkes, after Bacry, Jaisson and Muzy 2016). The one feature with published evidence of keeping most
  of its value at 100 ms is top-of-book queue imbalance, in an execution use on 5-year Treasury notes (C2_OFI,
  Stoikov and Waeber).
- **Fees on a micro.** For MES the deep dive's arithmetic leaves almost nothing even before adverse selection: a
  passive round turn earns 1 tick ($1.25) if the mid is a martingale, against a $1.22 round-turn commission, "$0.03
  per round turn: 0.012 tick per fill" (C2_SDE section 7.1). Adverse selection of 0.05 tick per fill already turns it
  to -$0.095. Fees measured in ticks are therefore a first-order criterion for the contract, which is why Part A
  ranks firm-contract pairs by fees in ticks and not by contract alone.
- **The venue's fill rule.** E.25: "under TopstepX trade-through fills most passive fills are adverse" and
  "trade-through fills leave at most about 0.7 MNQ ticks of passive saving per side" (E.25_RETURN.md:25-26,
  :332). A firm whose simulator fills only on trade-through takes away most of what passive execution could save.
  This is why Part A scores each firm's sim fill rule.

So the methods brief does not say the program failed for lack of sophistication. It says the program was asking
1-minute bars a question they cannot answer at retail cost. The next question, whether a passive 1-lot order at the
back of a real CME queue earns more than its adverse selection plus fees, needs new data and the mathematics in
section C2, and the pilot measures exactly that.


## Part 4 (C4). The recommended method set and a draft design for the order-book ML search under V43

Draft by the lead, 2026-10-21 05:13 PDT, from the C2 verdict tables (C2_SDE section 9, C2_Hawkes 12, C2_LOB 13,
C2_Control 11, C2_DeepLOB 12, C2_OFI 13, C2_Pooled 9, C2_Filter 9, C2_Firms 3-4, C2_AFML 13, C2_StatsRMT 16). This is a design draft, not a pre-registration: no grid, threshold or selection rule here is frozen,
and nothing here changes N. The stage that runs the search writes its own declaration, hashes it before any
outcome read, and has it adversarially reviewed.

### C4.1 What the deep dives agree on

Eleven readers worked independently, and their verdicts converge on five points.

1. **No method in the brief is a source of edge on its own at retail latency.** No reader found an out-of-sample,
   cost-inclusive result for a slow 1-lot passive or taker strategy on a large-tick futures book. The order-book
   ML literature reports accuracy, not net profit, and accuracy overstates value (C2_DeepLOB section 12: "[quote removed: 21 words]"). Avellaneda-Stoikov has a negative cost-inclusive test (C2_Control section 11). Plain Hawkes
   direction forecasts lose to "same as last" out of sample (C2_Hawkes section 12).
2. **The first question is the economics of a passive fill, and it is a measurement.** The queue-position value
   identity is the decision framework: the value of a resting 1-lot = P(fill) x (half-spread - expected adverse
   move after a fill) - fee (C2_LOB section 13, after Moallemi-Yuan, Dahlstrom et al. and the Bouchaud et al.
   markout identity). Every model agrees that a slow order at the back of a FIFO queue on a large-tick contract is
   filled disproportionately on adverse paths. The pilot's markouts measure that term directly.
3. **The useful methods are measurement and conditioning tools.** Survival analysis with censoring for fill rates;
   markouts at fixed horizons; realized variance for the volatility state; seasonal Poisson and low-dimensional
   Hawkes intensities; queue imbalance and depth-normalized order-flow imbalance (OFI) as the conditioning
   variables; a hidden-Markov "do not post" gate. Their job is to tell a passive order when not to rest, not to
   predict direction.
4. **Simple first, and every rung counts.** Queue imbalance and level-1 OFI are the most robust features in the
   literature and the cheapest. Trees add little over linear models at high frequency (C2_OFI section 13). Deep
   models must beat simple baselines in independent replications before they earn a test (C2_DeepLOB section 12:
   "MLPLOB / MLP baseline ... Matches or beats deep models in three independent studies").
5. **Latency decides the horizon.** Much published predictability lives below 100 ms (C2_OFI: deep OFI's effective
   horizon is "milliseconds to half a second"; C2_Hawkes: excitation at about 0.3 ms). The only feature with
   published evidence of keeping most of its value at 100 ms in an execution use is queue imbalance (C2_OFI
   section 13, Stoikov-Waeber). Every feature in the search is lagged by a declared latency of at least 100 ms.

### C4.2 The recommended method set

| Role | Methods (source section) | Why |
|---|---|---|
| Fill measurement | Kaplan-Meier fill curves with censoring, and a generalized-gamma accelerated-failure-time model for covariates (C2_LOB, Lo-MacKinlay-Zhang); diffusion touch probability set against measured fills (C2_SDE) | Correct treatment of orders cancelled or still resting at the horizon; the touch-versus-fill gap measures the queue effect with no fitted model |
| Adverse selection | Markouts at 1, 10 and 60 s against the mid, with the microprice as a second reference (C2_LOB, C2_OFI); toxic-fill share (C2_OFI H-SNIPE-1); latency decay of the conditioning signal at 100 ms (C2_OFI H-LAT-1) | These are the terms of the queue-value identity |
| Arrival intensities | Seasonal (inhomogeneous) Poisson baseline, then univariate and low-dimensional multivariate Hawkes with exponential kernels, fitted by the O(N) likelihood, checked by time rescaling (C2_Hawkes) | Without the seasonal baseline, Hawkes fits read seasonality as self-excitation (C2_Hawkes measured a regime-switching Poisson process, true branching ratio n = 0, fitted as n = 0.956) |
| Conditioning features | Queue imbalance (Gould-Bonart), level-1 OFI (Cont-Kukanov-Stoikov), integrated OFI (Cont-Cucuringu-Zhang, one frozen weight vector), the Cont-de Larrard direction probability, spread and volatility state (C2_LOB, C2_OFI) | Few, robust, depth-normalized; integrated OFI replaces a choice among ten levels and saves trials |
| Policy | The bounded-inventory quoting rule of Gueant-Lehalle-Fernandez-Tapia, which on a one-tick book reduces to "touch, cap at Q": resting at the touch with the inventory capped at Q (C2_Control section 4.5c), with imbalance gating in the style of Cartea, Donnelly and Jaimungal; at most one hidden-Markov "do not post" gate, rated maybe after review (C2_Filter, MG1-18) | The control papers give inventory discipline and a gating structure, not an edge |
| Models (ladder) | (a) no-model passive baseline; (b) single-feature gates; (c) logistic or linear markout model; (d) one frozen LightGBM configuration; (e) a small MLP or DeepLOB-sized network only if (c) or (d) show structure net of costs in cross-validation (C2_Firms section 4 step 4; C2_DeepLOB) | Each rung counts into N; a rung advances only by a margin declared in advance |
| Baselines and labels | A time-of-day baseline (the Andersen-Bollerslev flexible Fourier form, harmonics fixed by the periodogram) that every model must beat, and which stratifies the fill model; triple-barrier labels with barriers declared in advance for a post-then-exit passive order; meta-labeling only as an architecture (a fixed simple primary rule plus a learned filter), never as a search over primaries (C2_AFML section 13) | C2_AFML: the periodicity form is a "mandatory baseline"; meta-labeling's published support is thin and comes from its promoters |
| Validation | Purged k-fold by trade date with session-aligned folds and gaps of H + c tau (H the label horizon, tau the longest feature memory, c a declared constant; C2_AFML), combinatorial purged CV as a diagnostic for PBO and DSR only (its paths are correlated), DSR at N, Holm; the Harvey-Liu haircut Sharpe at N and an empirical-Bayes (James-Stein) shrunken estimate of the selected configuration's net markout as reported extras, and the Marchenko-Pastur effective N of the trial matrix as a diagnostic (C2_AFML section 13; C2_StatsRMT section 16; C2_Firms section 3.1) | V43's binding conditions; one forward hold-out decides. Shrinkage estimates how good the selected configuration really is, which the DSR and Holm only gate |
| Skipped | Wavelet denoising (two-sided, no forecasting gain) and fractional differencing beyond at most one counted feature variant (C2_AFML), Avellaneda-Stoikov as a strategy, Almgren-Chriss (nothing to schedule at 1 lot), random-matrix cleaning and nonlinear shrinkage of covariances (need many assets), Lempel-Ziv and approximate entropy (biased; at most one pre-declared entropy feature), Kalman hedge ratios and particle filters, deep OFI, TransLOB and TLOB, full-scale Sirignano-Cont, neural point processes, the branching ratio as a signal | Each has a reason in its section: no edge mechanism, failed replication, sub-millisecond horizon, or scale beyond this program |

### C4.3 A phased contract plan

**Phase 0, the pilot (this stage).** One contract, one schema, measurement only, under the spec frozen in Part B
(B2). It estimates P(fill), queue times and markouts for passive orders at the touch and one tick inside. It adds
nothing to N, because no rule is selected and nothing is tested. Its months may be reused as discovery data in
Phase 1, because they selected no model. They can never be test data.

**Decision after Phase 0 (the user's, informed by the lead).** If the measured unconditional net markout of a
passive fill (half-spread captured minus the adverse move minus fees) is far below zero in every session, and the
conditional markouts by book state show no state whose upper confidence bound reaches zero, the honest
recommendation is to stop the order-book direction before buying more data. The pilot is designed to answer
exactly that. Using it to decide whether to continue is a decision about the research programme, not a trial, but
it is recorded.

**Phase 1, one contract.** The top pair's contract only.
- Discovery data: the pilot months plus the backward extension bought today, plus, if needed, earlier months bought
  in the Phase 1 stage, all before 2024-03-01.
- A written protocol, hashed before the first fit (C2_Firms section 4 steps 1 and 2): discovery months; folds,
  purge and embargo lengths; the untouched test period; labels (the net markout of a simulated passive 1-lot fill
  under the frozen fill rule, at horizons declared in advance); the feature list with every transform; the model
  ladder and its full grid; the N rule; and a commitment to run the whole grid.
- Trial counting into N: every hypothesis-configuration pair counts, including every rung of the ladder and every
  markout horizon that is tested rather than fixed. The OFI reader's first five hypotheses add 5 to 11 trials
  (C2_OFI section 13.1); the Hawkes reader's add 8 to 13 if all six run, 7 to 12 without the skipped H-C2-4 (C2_Hawkes section 11, as corrected by MathReviewer MG2-04); with a ladder of five rungs over two
  horizons, a disciplined Phase 1 lands near N = 538 + 20 to 40. The DSR is computed at the new N with the
  variance of the trial Sharpe ratios.
- Validation: purged k-fold with folds of whole trade dates. The purge removes training observations whose label
  window (at most 60 s) overlaps a test fold, and an embargo of at least one full trade date follows each test
  fold (day-level dependence, not only label overlap). Combinatorial purged CV (for example 6 groups, 2 held out:
  15 splits, 5 backtest paths) gives PBO. The selection rule is declared in advance (for example the highest mean cross-validated
  net markout per resting order, ties to the simpler model).
- Freeze: the model, features, labels, training window, hyperparameters and code are hashed before any test
  read, as E.20's pipeline was.
- One test: the frozen model is run once on data that never selected it. The candidate period is the contract's
  research window (2024-03-01 onward) under a registered read, bought in that stage. Holm across the declared
  family, net Sharpe above the bar, DSR at N, PBO. A failure ends that model, with no retune.
- Costs: the measured fill and adverse-selection model from Phase 0, never touched-means-filled (V43), applied
  both in the real-market version and under the chosen firm's simulated fill rule, which decides what the prop
  account would actually book.

**Phase 2, pooled, only after a Phase 1 pass.** Two or three contracts that match the Phase 1 contract on tick
regime (the share of time at a one-tick spread) and on sigma in ticks, with features in unit-free form (ticks,
spreads, depth-normalized OFI). Partial pooling with a contract indicator or random-effects shrinkage is
preferred over full pooling (C2_Pooled section 9). The test is out of time and on one contract named in advance
that the pooled model never saw (the zero-shot design of C2_Pooled). Pooling very different contracts is skipped:
"Sigma in ticks differs by 4.2x (MES vs NQ)" (C2_Pooled section 9). Every pooled configuration adds to N.

### C4.4 Hardware and data

- Phase 0 and Phase 1 rungs (a) to (d) run on the laptop. The Hawkes likelihood costs about 0.71 s per million
  events in one dimension and 2.95 s in four (C2_Hawkes, measured on synthetic data). LightGBM on event-sampled
  rows from a year of one contract fits in memory if features are built by trade date in shards and written to
  disk (the CLAUDE.md compute rules).
- Rung (e): a DeepLOB-sized network has about 60k parameters and takes 8 to 34 hours per configuration on the RTX
  3050 (C2_DeepLOB section 12). More than a few configurations go to a rented GPU (USD 0.69 to 1.29 per hour on the
  Lambda price page the Hawkes reader fetched), or to the "more powerful machine" the 2026-10-18 record
  anticipates.
- Data: Phase 1 needs at least about 12 months of one schema on one contract for discovery, and a separate
  research-window purchase for the test. Level-1 features (queue imbalance, level-1 OFI, the Cont-de Larrard
  probability, microprice) need only top-of-book data. Integrated OFI and depth features need mbp-10. Exact queue
  position needs mbo. Part B's schema decision (B1) sets what Phase 1 can use without a second purchase.

### C4.5 What the user should take from C4

The methods that matter next are the plain ones: fill survival curves, markouts, queue imbalance, depth-normalized
OFI, and a small, disciplined model ladder. The sophisticated mathematics (HJB, Hawkes, queue-reactive models)
earns its place as measurement and as a policy language, not as alpha. The design's real risk is not a missing
method. It is that a slow back-of-queue order on a large-tick CME book loses its half-spread to adverse selection,
and the pilot is the cheapest way to find that out.


## Part 5. Verification: MathReviewer's findings, the rulings and the fixes

Six independent MathReviewer-FableXHigh reviews (Fable 5.1, xhigh) checked every equation, derivation summary, worked
example and evidence claim, with re-derivations in sympy or numpy and a scripted check of every quote against the saved
source files. Reviews: reports/stage_e28_briefs/R_math_G1.md to R_math_G6.md; fix logs R_fix_G1.md to R_fix_G6.md;
scripts under reports/stage_e28_briefs/work/REV_G1 to REV_G6.

| Group | Files | BLOCKING | SHOULD FIX | NOTE | Outcome |
|---|---|---|---|---|---|
| G1 | C2_SDE, C2_Filter | 0 | 5 | 14 | all SHOULD FIX and 9 factual notes applied; the lead applied MG1-07 (a one-sided alternative for H-SDE-ETA) and MG1-18 (the HMM gate's verdict reads "maybe", since its cost-inclusive evidence is daily, not intraday) |
| G2 | C2_Hawkes, the lead's C0, C3 and C4 | 0 | 10 | 15 | all applied in C2_Hawkes and C1; the lead fixed its own files (C3's order of the constraints, C0's list of constraints, the 0.3 ms wording, CPCV "15 splits, 5 paths", a paraphrase in quotation marks, the Hawkes configuration count, three factual notes) |
| G3 | C2_LOB, C2_Pooled | 0 | 5 | 14 | all SHOULD FIX and 7 factual notes applied, including a flag that Cont-de Larrard's equation (5) for the duration tail is wrong in the paper itself; the lead lifted an [unverified] mark whose full text is saved by the LOB reader (MG3-18) |
| G4 | C2_Control, C2_StatsRMT | 0 | 6 | 12 | 16 of 18 applied; the lead applied the remaining verdict-row correction (MG4-14) and noted two superseded helper-script outputs (MG4-01, MG4-10) |
| G5 | C2_DeepLOB, C2_OFI | 1 | 5 | 10 | all applied except one note without replacement text; the BLOCKING item (a misread two-column table that invented a cross-paper inconsistency) is removed and changed no verdict |
| G6 | C2_AFML, C2_Firms | 2 | 7 | 14 | both BLOCKING and all SHOULD FIX applied, with 8 notes |
| Total | | 3 | 38 | 79 | |

The lead's ruling for every group: all BLOCKING and SHOULD FIX findings accepted and fixed as the reviewer proposed;
notes applied where they correct a fact, number, citation or missing [unverified] mark. No verdict in the brief changed
except the HMM gate (use to maybe). The reviewers report zero fabricated or misattributed quotes (each review file gives its
quote-check counts), and no equation or worked example wrong in the deep dives other than the items listed in their
files. The lead's synthesis (Parts 0, 3 and 4) was checked against its cited lines: 23 of 24 quotes verbatim at the
cited lines; the one paraphrase in quotation marks is fixed.

Limits of the review, from the reviewers' own reports: papers that neither the readers nor the reviewers could fetch
in full (for example Kolm, Turiel and Westray 2023 on deep OFI) are checked only against abstracts and secondary
sources, and the [unverified] marks stand; one reported result (Cont-Stoikov-Talreja Table 4) remains unreproduced
after nine readings; G4's raw quote-check appendix was cut by a usage limit, its findings and judgments complete.
Every deep dive ends with a "Corrections after review" section listing what changed.
