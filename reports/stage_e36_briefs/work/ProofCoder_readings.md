# Stage E.36 ProofCoder readings (B5 (i)-(ii), synthetic search proofs)

Worker ProofCoder-OpusXHigh (Opus 5.5, xhigh), restarted 2026-10-29 19:01 PDT after the first worker was stopped by a
usage limit at 17:26 (it wrote no file). Binding: protocol v1.1 (P4.2, P0.3-P0.5, P3, P5-P8), the E.32 protocol's P4.2
and P8 after P0.4, RULES36, INTERFACE36 (E.33 readings lines 1-213 apply after P0.4: cited `E33:<id>`). Every entry:
the text, the readings considered, the choice, why it is the conservative one. The lead decides each before the
freeze. Files: pipeline/synth36.py, pipeline/run_proofs36.py, pipeline/tests/test_synth36.py,
pipeline/tests/test_run_proofs36.py, work/ProofCoder/measure_spread36.py (the spread measurement), work/ProofCoder/
zl_spread_b3.json, work/ProofCoder_calibration.json.

## Inherited without change (E.33 readings apply after P0.4)
- E33:R-L3 (run once per pipeline hash; rerun all 40 after any change to a file the proof run executes; keep results
  when only files the run never executes change). run_proofs36's manifest pins the hashes; see ProofCoder-8.
- E33:R-L4 (planted success per seed = at least one of the 20 configurations in Tier A; pass at >= 14 of 20), and the
  null event "Tier A non-empty" (symmetric).
- E33:R-L8 / Q9 (Tier B continues the walk; the report-only best configuration is the first in P8 order among
  configurations that traded) are select36's; the proofs only report them.
- Compiled P12 (the counting rule): a seed with any failed configuration counts against the null proof and never
  toward the planted pass count; both raw counts are printed (B5_proofs.md header).
- E33 P15-P22 (generator design: three sample points per minute, barrier checks once a minute at the B points, the
  log-volatility AR(1), the synthetic book with both sides always and no limits so P3.6 rules 5-6 and P3.2's fallbacks
  never fire, row_ok = entry_ok, mid_move NaN on excluded dates) are carried over with the ZL substitutions below.

## New readings

### ProofCoder-1. ZL volatility: a martingale matched at h = 15
- Text: brief "[quote removed: 27 words]"; P4.2 "Null: no feature carries signal".
- Readings: (a) a random walk matched at h = 1 (E.33's choice, which had one number); (b) matched at h = 15; (c) a
  martingale plus a mean-reverting component that reproduces all five (the measured variance ratio at 60 minutes is
  (38.21 / (5.52 sqrt 60))^2 = 0.80).
- Chosen: (b). The latent price is a martingale with E[sigma_D^2] = (20.37^2 - 1/6) / 15 (the 1/6 is the variance of
  two independent uniform mid roundings), so the pooled SD of 15-minute mid changes is 20.37 in expectation. Implied:
  5.27 / 11.78 / 20.37 / 28.80 / 40.74 at h 1 / 5 / 15 / 30 / 60 (-4.5%, -2.3%, 0, +2.5%, +6.6%); the test
  test_volatility_matches_p05_at_h15 checks this on 6 full draws.
- Why: (c) makes every feature that is a function of ZL's past path (L1, L2.7-L2.9, F10.4-F10.6, F10.12) carry
  reversal signal under the null, which P4.2 forbids; any sub-diffusive mid is predictable from its past. Among
  martingales, h = 15 is the horizon of the calibration label (the oracle is calibrated at FH15) and of the first
  proof label, and it understates the per-trade edge at a fixed oracle Sharpe relative to matching h = 1 (a smaller
  sigma_15 gives a smaller net per trade at the same Sharpe, so G2's 0.50 tick is harder). T30's barrier uses the
  synthetic sigma_ZL(D) (about 5.3), so b / sigma_30 is 1.00 here against about 1.08 on the standard numbers: slightly
  more barrier hits than in the real data.

### ProofCoder-2. ZL touch spread: the B3 distribution, kept within a minute, fresh across minutes
- Text: brief "[quote removed: 26 words]".
- Measurement (work/ProofCoder/measure_spread36.py -> zl_spread_b3.json, 2026-10-29 19:12 PDT): the production book
  replay (data36.load_zl, lab36.replay_mbp1) as of t and t + 1 s at the 278 minute marks 08:35..13:12 of the 20 B3
  dates (none excluded by P1.4): 11,120 states, all with a defined mid (no one-sided, bad, locked or crossed state at
  those instants). Spread 1 / 2 / 3 / 4 / 5+ ticks: 3426 / 6029 / 1435 / 186 / 44 (0.308 / 0.542 / 0.129 / 0.017 /
  0.004; mean 1.86 ticks, against P0.5's assumed planning spread of 1.0). Same spread 1 s later: 0.682 (t to t + L),
  0.699 (t + L to t + 2L); 60 s later 0.496 (independent draws would give 0.406). Only spreads and counts were
  computed: no mid change, return or label.
- Readings: (a) i.i.d. draws per sample point (E.33's model); (b) the empirical marginal with the 1-second persistence
  (keep-or-redraw chain A -> B -> C inside a minute; a fresh draw at each minute's A); (c) (b) plus the minute-to-minute
  persistence.
- Chosen: (b). Support {1, 2, 3, 4, 5} with 5 = "5 or more" (the 44 states of 5-18 ticks are folded to 5: mean cost
  understated by about 0.008 tick, and C.3 = min(s, 5) is unchanged); keep probabilities 0.4648 (A -> B) and 0.4936
  (B -> C) solve p + (1 - p) sum(pi^2) = the measured equal shares, so every point keeps the marginal pi.
- Why: the marginal sets the label costs (2.74 ticks a round trip on average with f), which drive G2 and the class
  shares, so it is taken as measured. The 1-second persistence makes C.3 informative about the entry spread, as in
  the data. Omitting the weak minute-to-minute persistence (c) removes information a fitted model could use to avoid
  wide-spread entries; that can only make the planted proof harder, and spread information has no direction, so it
  cannot create a null false positive.

### ProofCoder-3. Sample points and barrier monitoring (E33 P15-P16 carried over)
- Three points per minute: A_j = t_j, B_j = t_j + L, C_j = t_j + 2L; 1/60 of a minute's variance and drift per L
  step. FH: entry at ask(B_i) or bid(B_i), exit at B_{i+h}; TB: barrier checks at B_{i+1}..B_{i+h}, exit fill at
  C_{i+k} (tau + L). The grid G_h(D) = {0..277-h} (278 - h rows) on the real decision times (cal36.grid_ns; the test
  test_schema_and_engine_load compares the written t_ns with cal36.grid_ns(D, 15)).

### ProofCoder-4. The plant on F10_1 (OFI_5)
- Text: brief "one feature, F10_1 (OFI_5; the lead's declaration, chosen by position), carries a signal"; protocol
  F10.1 OFI_5 / Obar_5 (the trailing reference mean of abs(OFI_5)), clipped to [-5, 5].
- Chosen: a unit-variance Gaussian AR(1) latent z over minutes with phi = exp(-1/5) (E.33's 5-minute memory);
  F10_1 = clip(z / sqrt(2/pi), -5, 5) (division by E|z|, the analogue of / Obar_5); the drift of minute (t_j, t_j+1]
  is beta z_j. F10_2 and F10_3 (OFI_15, OFI_30) are window sums of an independent per-minute flow, not of z.
- Readings considered: F10_2 and F10_3 built from the same flow as F10_1 (nested windows, as in the data). Not
  chosen: they would then carry part of the plant, and the declaration names one feature (E.33 kept its OFI columns
  independent of the planted IOFI5 the same way). An AR(1) rather than a 5-minute window sum keeps the true class
  probabilities a function of the current feature value alone (the oracle is exact given z_j).

### ProofCoder-5. The other 42 columns
- Text: brief "the 43 S_pool feature columns ... generated to match ZL's rates"; E.32 P4.2 "generated to match the
  data facts' rates".
- Chosen: (i) where the definition uses ZL's own book, the column is computed from the synthetic ZL path with the
  protocol's formula: C.3 (spread), C.6 (log sigma_ZL(D)), L1.1-L1.6 and L1.8 (crush C = 11 O + 2.2 M - S, O the ZL mid
  in cents/lb), L2.7-L2.9 (gR_k with b_S, b_M from L1.3), F10.4-F10.6 (TI_k from a signed volume sv = dM + 8 e, the
  contemporaneous minute's mid change plus noise), F10.12 (lam60: the OLS slope of dM on sv over the 60 intervals
  ending at t, divided by the absolute trailing 20-date reference median of the slope over the marks 08:35-13:13, as
  E.32 0.3 defines a trailing reference); (ii) ZS and ZM enter as independent Gaussian bar-close walks (1-minute SD 2.2
  and 3.15 of their ticks, rounded to the tick) for L1 and L2.1-L2.6, with sigma_ZS(D), sigma_ZM(D) as P0.3 on them;
  volumes are log-normal AR(1) per root (means 25, 120, 50 contracts a minute) for C.5 (Vbar at the same minute over
  the 20 prior dates) and L1.7; (iii) calendar columns from cal36: C.7 = min(expiry_trade_dates(D), 60) / 60 (the real
  value; E.33 used a proxy), C.8-C.10, C.15; (iv) noise processes independent of everything else for C.4, F10.2,
  F10.3, F10.7-F10.11 (F10.8 = the mean of F10.7 at the 5 minute marks ending at t, standing in for the 300 one-second
  marks); C.11-C.13 = 1 (every family valid, E33 P-FLAGS). L1.3 fits on the 10 previous dates (there are no segments
  in the synthetic world; release marks [R - 2, R + 30] excluded); each date has its own price levels, so its fit is
  noise and zRL behaves as a slowly varying noise column. G4 clipping as P4.
- Why: under the null the ZL path is a martingale and every input other than the path is independent of it, so no
  column carries signal (test_null_features_carry_no_signal: |corr| < 0.02 with the 15-minute mid move for each of
  the 43 columns on a full draw). Under the plant the path columns carry derived information from the planted
  drift (z is persistent, so the past move correlates with the current z), as order flow would in the data; the
  summary says so (as E.33 ProofReview N1). Columns that the protocol builds from ZL's own book are path functions so
  that this dependence is realistic rather than absent.

### ProofCoder-6. The oracle and the calibration of beta
- Text: E.32 P4.2 "[quote removed: 38 words]"; brief "[quote removed: 16 words]".
- Chosen: the true class probabilities given the time-t state that sets the label's law: z_i (through
  E[Delta | z_i] = beta g z_i and Var = sigma_D^2 h + beta^2 vz, synth36.drift_moments), the day's true sigma_D, and
  the spread at A_i (through the keep-or-redraw chain to the entry spread at B_i); the exit spread is independent with
  law pi; the fractional part of X(B_i) is uniform. Closed form: synth36.fh_class_probs (checked against a 1.5 million
  draw Monte Carlo per case in test_oracle_probabilities_closed_form_vs_monte_carlo). mu_k are the P3.7-weighted class
  means over all rows of the seed's series; P3.8 simulation with the 20-entry cap; EV <= 0 means no trade.
  beta solves mean over the 60 draws 70001-70060 of the oracle's daily Sharpe = 0.35 (bisection, common random
  numbers), checked on 60 fresh draws 80001-80060. The result is in ProofCoder_calibration.json.
- Why: the spread at A_i is known at t and changes the class probabilities, so leaving it out would not be the
  generator's true probabilities; including it raises the oracle at a given beta, so the calibrated beta is smaller
  and the planted proof harder for the fitted models. The oracle is an anchor, not a ceiling (E.33 ProofReview N3).

### ProofCoder-7. Thresholds at N 1038
- Text: P0.4 "The synthetic proofs (P4.2) run at the thresholds of P7.2"; E.32 P4.2 "[quote removed: 19 words]".
- Chosen: select36.select(..., n_trials = 1038) (b_test from p7_final.py at N 1038, unrounded); B5_proofs.md prints the
  N and repeats that a different registered N does not trigger a rerun. P0.4's P7.2-derived figures (0.898 and 0.905
  at N 1038) and the binomial figures (0.91, 0.26) are printed in the header; they are explanatory, never used in code.

### ProofCoder-8. Run-once pin: stricter than E.33's
- Text: P4.2 "each run exactly once per pipeline hash"; E33:R-L3 "[quote removed: 17 words]".
- Chosen: the manifest hashes the pipeline/ closure of the entry modules (as E.33), p7_final.py and p7_thresholds.py,
  and every repository module outside pipeline/ and .venv that the run imports (screening/stage_e_verdict.py,
  funnel/multiple_comparisons.py, the E.31 library cal36 uses, ...), plus library versions, uv.lock, beta and the
  generator constants. A resume with any difference stops.
- Why: E.33 pinned the program functions only through the harness freeze; listing them in the manifest proves the
  executed code by hash. It can only make the rule stricter.

### ProofCoder-9. Test seeds never touch the production proofs folder
- run_proofs36 refuses test seeds (any seed outside 1-20 and 101-120) in DERIVED/proofs/ and without their own summary
  path, refuses production seeds with --configs, --kind, --n-oof or N other than 1038, and runs the 40 together
  unless --allow-partial. The smoke run used DERIVED/probes/proofs_smoke/ (INTERFACE36 lists probes/), so the
  production run_manifest.json is first written by the lead's launch.

### ProofCoder-10. sigma_ZL(D) on the synthetic series
- P0.3 / E.32 0.3: the SD over the 1-minute intervals inside 08:35-13:13 of the 20 trade dates before D. The synthetic
  book has a valid mid at every mark, so every interval of every previous date (excluded dates included: they are
  trade dates) enters. TB barriers (P3.4) and the G5 terciles (P8) read this value from the _day json, as on real data.

### ProofCoder-11. Seed order of the production run
- Text: P4.2 "Seeds 1-20 for null searches and 101-120 for planted searches, each run exactly once".
- Chosen: the default order alternates 1, 101, 2, 102, ..., 20, 120 (E.33's launch used the same order). Each seed's
  result is independent of the order; a run cut short leaves both proofs equally advanced.

## Calibration (2026-10-29 19:16:58-19:30:20 PDT; work/ProofCoder_calibration.json)
- beta = 0.6224 ticks per minute per unit of z (bisection on [0.1, 1.5], tol 5e-4, 13 steps). Calibration draws
  70001-70060: mean oracle SR_d 0.3496 (se 0.0048, SD 0.037); fresh check draws 80001-80060: 0.3530 (se 0.0046).
  d SR / d beta about 0.67 near the target. The JSON holds the generator's equations, the target, the constants and a
  recheck of all 60 check draws with the final synth36.py (sha256 1eb9d7c0...): max abs difference 0.0.
- The calibration process loaded synth36.py 0a46b24e... (copy kept in the session scratchpad); later edits changed
  only the feature code, the writer, a refactor of the path builder into build_path (same arithmetic) and strict
  zips; the recheck (0.0 difference on 60 draws) and test_calibration_reproduces_with_this_code prove it.

## Smoke run and timing (throwaway seeds outside 1-20 and 101-120; at most 2 processes; nice 10)
- Smoke (19:32:08-19:33:09 PDT; work/ProofCoder/smoke36.sh, smoke.log, smoke_B5.md; DERIVED/probes/proofs_smoke):
  seed 9001 planted, E36-LF15L100E end to end through run_proofs36 (generate 2.98 s; search 28.7 s wall at 2
  processes; folds 7.24 / 5.25 / 6.17 / 7.06 / 6.09 / 5.73 s; finalize 2.8 s; total 31.7 s). Result: SR_d 0.3510,
  11.7 trades a date, 2.16 ticks a trade, G1-G5 all pass, Tier A [LF15L100E]; the seed's oracle 0.3987 (10.6 trades
  a date, 2.53 ticks a trade). Fold-6 probes (1 process): LF15G3050 2.5 s (4 threads), LT30L100E 11.1 s,
  LT30G3050 2.3 s (4 threads).
- Full 20-configuration timing seeds (work/ProofCoder/timing36.sh, timing.log, timing_B5_null.md,
  timing_B5_planted.md; DERIVED/probes/proofs_timing_{null,planted}), 2 processes, LGBM 4 threads:
  seed 9002 null 19:33:44-19:37:59: search 4.2 min; fit seconds LOGIT 275, LGBM 179 (989 thread-seconds); Tier A
  empty; funnel 6 / 0 / 0 / 0 / 0; best LF15G3050 SR_d 0.0039.
  seed 9003 planted 19:37:59-19:43:45: search 5.7 min; fit seconds LOGIT 351, LGBM 268 (1,422 thread-seconds); Tier A
  [LF15L001E, LF15L010A, LF15G2200]; all 10 F15 configurations pass G1-G5 (SR_d 0.23-0.35, 1.6-2.5 ticks a trade),
  no T30 configuration passes G2 (SR_d -0.02 to 0.08); best SR_d 0.3448 against the seed's oracle 0.3302.
  Slowest folds: LT30L100E (12-18 s null, about 20 s planted).
- Memory (seed 9004 null, 4 configurations, 2 processes, RSS sampled each second; rss.log): peak 559 MB in one
  worker, 2,135 MB summed over the 7 processes of the run (uv, run_proofs36, run_search36, 2 workers, helpers).
  Projected at 8 workers: about 8 x 0.56 + 1.0 = 5.5 GB.
- Disk: about 0.42 GB per seed (features, labels, fold outputs): about 17 GB for 40 seeds.

## Projection for the 40-seed run (8 threads: LOGIT 8 folds at a time, LGBM 2 at a time with 4 threads)
- Per seed: the LOGIT part shrinks by 4 against the 2-process run (275 / 8 = 34 s null, 351 / 8 = 44 s planted), the
  LGBM part does not (it already ran 2 at a time: 89 s null, 134 s planted), plus about 30 s of table loading,
  finalize and selection: about 2.6 min null and 3.5 min planted, or 3.1 and 4.2 min with a 1.2 contention factor
  for 8 concurrent processes. 40 seeds: about 2.0 to 2.5 h (an upper bound is the 2-process measurement itself:
  20 x 4.2 + 20 x 5.7 min = 3.3 h). E.33's proof seeds took 7-16 search minutes each (59 columns, its own data):
  this run is faster because every fit here took 2-20 s.

## Launch (the lead; production seeds; never run by this worker)
Before: `free -m` shows at least 8 GB available; not 15:30-16:00 PT on a weekday (run_search36 also pauses itself);
no other heavy job. The run writes DERIVED/proofs/run_manifest.json at its start, DERIVED/proofs/seed<s>/, and
rewrites reports/stage_e36_briefs/work/B5_proofs.md and DERIVED/proofs/summary.json after every seed. Resume: the
same command (finished seeds skipped; the manifest must match the code). Do not kill it repeatedly inside one seed: a
fold started twice without finishing fails its configuration (P5, run_search36), and a failed configuration counts
against the null proof (compiled P12).

    cd /home/kiros-li/Documents/GitHub/PropExperiment && mkdir -p reports/stage_e36_briefs/work/logs && \
    setsid nohup bash -c 'nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/run_proofs36.py \
      --max-procs 8 --lgbm-threads 4 >> reports/stage_e36_briefs/work/logs/proofs36.log 2>&1; \
      echo "rc=$? $(date "+%Y-%m-%d %H:%M:%S %Z")" >> reports/stage_e36_briefs/work/logs/proofs36.log' \
      > /dev/null 2>&1 < /dev/null &

Check: `tail -3 reports/stage_e36_briefs/work/logs/proofs36.log` (a final `rc=0 <time>` line when done), and
`ls /mnt/large-storage/market_data/PropExperiment/derived/e36/proofs/seed*/selection.DONE | wc -l` (40 when done).

## Tests (2026-10-29 19:47 PDT)
`uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests/test_synth36.py
reports/stage_e36_briefs/work/pipeline/tests/test_run_proofs36.py`: 42 passed in 11.3 s (26 + 16). They cover the
rates (P0.5 volatility on 6 full draws, the B3 spread counts and the chain's marginal and persistence, the unbiased
touch), the plant's calibration on the full series (the pinned beta reproduces the check draws exactly), the closed
form against Monte Carlo, determinism per seed and the prefix property, the schema read by search36.load_tables and
the grid against cal36.grid_ns, the P3.6 calendar rules, the FH and TB labels against independent arithmetic, the
P3.7 weights against lab36, no look-ahead (within a date, across dates, and in the plant's drift), the null's absence
of signal in all 43 columns, the oracle's simulation against search36.simulate_date, and run_proofs36's refusals,
manifest pin (code, harness, E.31 library, versions, settings), run-once skip, stop on a search failure and summary
counts.

## Hashes (final, 2026-10-29 19:47 PDT)
- pipeline/synth36.py 1eb9d7c0a144d5795b57faaa47d9838331b4289d1b52f10969a5ac9d950f8f70
- pipeline/run_proofs36.py 2ac005a950fcb68d499c2bc6f072f1d78eba52a7abb0d43c27f3417324e37894
- pipeline/tests/test_synth36.py 5e27529ae01991d99c0b6aa667280d37a7fe228e032a7e07b645dbde0a61e47f
- pipeline/tests/test_run_proofs36.py eb769bfa6100eb7191fbcd71c060e911cd4ba13eefb9cd8aa1d07d7d91e81a46
- ProofCoder_calibration.json 3abbacd787b0e6dca19fea463965b74593277326efde28c535df802c4ff0e78c
Any edit to a file the proof run executes after the launch triggers E33:R-L3's rerun of all 40 seeds in a new folder.
