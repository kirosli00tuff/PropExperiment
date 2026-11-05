# Brief: SearchCoder-OpusXHigh (Stage E.36 B1: search engine, run loop and P8 selection, reused from E.33)

You are a worker (Opus 5.5, xhigh) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue.

## Objective
The prompt says: reuse E.33's frozen modules where the protocol says "as E.32" and the mirror rule leaves the code
unchanged (CV, purge and embargo, model grid, DSR, PBO, BH, Holm), and record every reused file with its E.33 sha256.
Protocol v1.1 keeps E.32's P5 (models), P6.1-P6.3 (folds, metric, PBO), P7.1 mechanics and P8 unchanged except for the
P0.4 substitutions and the values P7.2 and P8 state. So: produce search36.py, run_search36.py and select36.py as
copies of E.33's frozen search33.py, run_search33.py and select33.py (reports/stage_e33_briefs/work/pipeline/; their
sha256 are in reports/stage_e33_pipeline_freeze.sha256) whose diffs contain ONLY those substitutions and E.36
infrastructure (paths, guard36, ID prefix), and prove it.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.4 (the substitution list), P5, P6, P7 (P7.1 IDs and run
  order, the P7.2 table), P8 (G1-G5 values, terciles of sigma_ZL, set index, Tier A and B), P10.1, P10.3
- E.32 protocol reports/stage_e32_discovery_protocol.md: P3.5, P3.7, P3.8, P5 (535-615), P6 (616-682), P7.1 (685-702),
  P8 (740-787), P10 (830-865); screening/stage_e_verdict.py moments(), t_stat(), pbo(); funnel/multiple_comparisons.py
- E.33's search33.py, run_search33.py, select33.py and tests/test_search33.py, tests/test_select33.py;
  reports/stage_e33_briefs/briefs/brief_SearchCoder.md; E.33 readings lines 1-213 (the S* search readings)
- reports/stage_e32_briefs/protocol/p7_final.py and p7_thresholds.py (thresholds; P7.1 names the functions)

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/)
1. search36.py, run_search36.py, select36.py: copies with the substitutions. At least: the 43 feature columns in
   INTERFACE36 order (C_1..C_13, C_15, L1_1..L1_8, L2_1..L2_9, F10_1..F10_12; C_14 does not exist, so build the tuple
   explicitly); sets C, P, B, L (INTERFACE36 2); labels F15, F30, F60, T15, T30 with h 15, 30, 60, 15, 30; run order L,
   C, B, P and F15, F30, F60, T15, T30, grid order unchanged; ID prefixes E36 and E36A and the 200 IDs of
   INTERFACE36 3.4; 263 feature minutes, grid size 278 - h; sigma_zl in place of sigma_zm (terciles, P8 G5 d);
   DERIVED e36 roots; guard36 in place of guard33; select36's N_EXPECTED 1038, T_DISC 796, set index C 1, P 2, B 3,
   L 4, G2 0.50 (ZL tick), and the pinned b_test 0.166967 at N 1038 (b_test_at must reproduce it unrounded from
   p7_final; G3 and G4 at N 1038 must reproduce P7.2's 0.1746 and 0.2028). Model code, seeds (random_state 20261027),
   the grid of 10 settings, folds (133 x 4, 132 x 2, embargo 21; training dates 642 x 4, 643, 664), the EV rule, the
   simulation, the failed-fit rule, DONE markers, resume, process pools and stop limits stay byte-identical. If a
   change beyond the substitutions is truly needed, make it, mark it `# E36 CHANGE <reason>` and list it.
2. reports/stage_e36_briefs/work/reuse/: one unified diff per file (search33 -> search36, run_search33 -> run_search36,
   select33 -> select36, and the two test files), and REUSE.md: a table of every reused file (E.33 path and sha256,
   E.36 path and sha256, diff lines) with every hunk classified (P0.4 substitution, P7.2/P8 value, infrastructure,
   E36 CHANGE), plus the harness modules used unchanged (screening/stage_e_verdict.py, funnel/multiple_comparisons.py,
   p7_final.py, p7_thresholds.py) with their sha256.
3. tests/test_search36.py and tests/test_select36.py (copies of E.33's with the substitutions; every test passes on
   synthetic tables), plus: the 200 IDs in P7.1 order; the P7.2 values at N 1038; one end-to-end run of one
   configuration on a tiny synthetic table tree under a scratch root (no real label exists before the registration).

## Boundaries
No real labels exist and none may be read; work only on synthetic tables. The synthetic proof generator, cost36 and
the B3/B4 tests belong to later workers. Never read implB/. RULES36 binds.

## Return
Paths, a summary of at most 200 words (diff sizes, E36 CHANGE items if any, tests, the reproduced P7.2 values), what
is unfinished, and reports/stage_e36_briefs/work/SearchCoder_readings.md.
