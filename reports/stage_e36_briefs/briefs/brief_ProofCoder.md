# Brief: ProofCoder-OpusXHigh (Stage E.36 B5 (i)-(ii): synthetic search proofs)

You are a worker (Opus 5.5, xhigh) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. The proofs show, before any real outcome exists, that the selection rule P8 is not
fooled by noise at the search's N and that it finds a signal of the protocol's size.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3, 0.4 (the P4.2 figure substitutions: 0.90 and 0.905, or
  0.898 and 0.905 at N 1038; the binomial figures 0.91 and 0.26 stay), 0.5 (standard numbers), P3.3-P3.8, P4.2, P5,
  P6.1-P6.2, P7.2 (thresholds at N 1038), P8
- E.32 protocol reports/stage_e32_discovery_protocol.md P4.2 (lines 505-534; the declared scale and criteria), P3.5,
  P3.8, P8 (740-787)
- E.33's synth33.py, run_proofs33.py, tests/test_synth33.py, tests/test_run_proofs33.py, briefs/brief_ProofCoder.md,
  work/B5_proofs.md and work/ProofCoder_calibration.json (E.33's synthetic proofs: no real outcome), E.33 readings
  lines 1-213 (R-L3 and the proof readings)
- E.36's search36.py, run_search36.py, select36.py (SearchCoder is writing them now; poll
  reports/stage_e36_briefs/work/reuse/REUSE.md) and cal36.py (grid_ns, excluded, oof_dates)

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/)
1. synth36.py (adapted from synth33 with the P0.4 substitutions): per seed, synthetic tables in the INTERFACE36 3.1 and
   3.2 schemas under DERIVED/proofs/seed<s>/ on the real decision grid G_h(D), the 796 OOF dates with the 20 burn-in
   dates as history, and the P3.6 exclusion calendar of cal36; the 43 S_pool feature columns, and labels F15 and T30
   with their per-side outcome fields, generated to match ZL's rates: tick 0.01 cents/lb, f 0.880, the day-session
   mid volatility of 0.5 (5.52 / 12.05 / 20.37 / 28.10 / 38.21 ticks at h 1 / 5 / 15 / 30 / 60), and ZL's touch-spread
   distribution, which you may measure as a book state on the 20 B3 dates (RULES36 rule 4 allows book states; never a
   forward return). Null seeds 1-20: no feature carries signal. Planted seeds 101-120: one feature, F10_1 (OFI_5; the
   lead's declaration, chosen by position), carries a signal sized so that the oracle (P3.5's rule applied with the
   generator's true class probabilities, with P3.8's costs and the dead zone) has a mean daily Sharpe of 0.35 net in the
   selection variant (Topstep market, L = 1 s, f 0.880) at F15 on the synthetic series; the same plant serves T30.
   Calibrate the plant on seeds outside 1-20 and 101-120; write the calibration to reports/stage_e36_briefs/work/
   ProofCoder_calibration.json. No look-ahead in the generator.
2. run_proofs36.py: for each seed, generate, run the 20 configurations S_pool x {F15, T30} x the 10 grid points through
   run_search36 on the proof root (P6.1 folds and embargo, models, EV rule, simulation), then select36 (G1-G5 with the
   thresholds of P7.2 at N 1038 and the Tier A walk). DONE marker per seed; each seed runs exactly once per pipeline
   hash (a run manifest with code hashes and library versions that a resume must match, as E.33's R-L3); resumable;
   nice 10; process counts as run_search36 (at most 8 threads in all). It writes per seed: Tier A members, the funnel,
   failed configurations, best SR_d; and a summary file DERIVED/proofs/summary.json plus reports/stage_e36_briefs/work/
   B5_proofs.md with: null Tier A non-empty count (the proof FAILS at 2 or more of 20), the SD of the 400 null daily
   Sharpes each centred on its configuration's mean against 1/sqrt(796) = 0.0354, planted seeds with at least one
   S_pool F15 or T30 configuration in Tier A (PASSES at 14 or more of 20), the best planted SR_d per seed beside the
   oracle's, failed fits.
3. tests/test_synth36.py and tests/test_run_proofs36.py: rates, the plant's calibration on a long series, determinism
   per seed, no look-ahead, the resume and run-once rules.
4. A smoke run: one configuration end to end on one throwaway seed outside the declared ranges (e.g. 9001), at most 2
   processes; report its wall time and the per-fold times. Do NOT run any declared seed (1-20, 101-120): the lead
   launches the full 40-seed run once the code is final.

## Boundaries
Synthetic data only, except the spread measurement above (book states on the 20 B3 dates). No real labels. Never read
implB/. RULES36 binds.

## Return
Paths, a summary of at most 200 words (calibration, smoke timing, tests, the exact launch command for the 40 seeds),
what is unfinished, and reports/stage_e36_briefs/work/ProofCoder_readings.md.
