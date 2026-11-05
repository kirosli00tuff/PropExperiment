# Brief: TestCoder-OpusXHigh (Stage E.36 B3 agreement and the real-data B4 leakage tests)

You are a worker (Opus 5.5, xhigh) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. You test; you do not fix the builders. For every disagreement or failure, trace the
cause to the protocol line and to the code lines on each side, and report; the lead rules and the owners fix.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3 (rule B), P1.2, P1.4, P3.6, P4 (G1-G7), P4.1 (all: LT1-LT13)
- E.32 protocol reports/stage_e32_discovery_protocol.md P4 G7 (lines 393-394) and P4.1 LT1-LT7 (lines 466-503)
- E.33's tests_b3/ and tests_b4/ (compare_b3.py, lt1_truncation.py, lt2_span.py, lt7_causality.py, run_lt1_lt7.py,
  test_lt3_embargo.py, test_lt4_labels_handbuilt.py, test_lt5_canary.py) and work/B3_agreement.md, work/B4_leakage.md
- reports/stage_e36_protocol_readings.md (R-B3-1, R-B4-1: the B3 dates and the LT1/LT8 draw rules)
- You may read BOTH implementations' code (pipeline/ and implB/): your job is to compare them. Never edit them.

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/tests_b3/ and tests_b4/; outputs under DERIVED/b3, b4)
1. B3 (tests_b3/compare_b3.py): on the 20 B3 dates (reports/stage_e36_briefs/b3_dates.json) compare A's and B's
   feature tables (43 columns, within G7: 1e-9 relative, 1e-12 absolute near 0), day statistics (sigma_zl, sigma_zs,
   sigma_zm, l13, fronts, segment) and label tables (every column of INTERFACE36 3.2; integer fields and classes
   exactly; nets and weights within 1e-9). Inputs: the newest complete A and B trees under DERIVED (features/,
   implB/features/, labels/, implB/labels/; take code shas from their manifest.json). For features print counts and
   up to 10 mismatch locations with both values; for labels print ONLY counts and locations (date, i, column), never
   values (RULES36 rule 4). Write reports/stage_e36_briefs/work/B3_agreement.md with a run id (r1, r2, ...), the code
   shas compared, the per-column tables, and for each disagreeing column the traced cause (protocol line; A file:line;
   B file:line) and which side the text supports.
2. B4 real-data tests (tests_b4/): LT1 (200 draws per R-B4-1, seed 20261027: rebuild that date with cutoff_ns = t in
   BOTH implementations and compare the row at t with production within G7); LT2 (every label row of the 20 B3 dates:
   span inside [08:35, 13:13] on D, one ZL front, clear of P3.6; no feature window past t); LT4 (clock unit tests);
   LT8 (200 draws per R-B4-1, seed 20261029: recompute every F09 feature after deleting every bar stamped t - 1 min or
   later except the rule-B bar, which must equal production within G7, then after deleting the rule-B bar too, which
   may differ only in features that use it; plus the count report: the share of grid minutes at which the last ZL T
   record inside the rule-B bar's minute by ts_event has ts_recv > t; also report the same share with bar membership
   by ts_recv, per R-S1-3); LT12 cross-run (both implementations on the LT12 hand-built streams from the coders'
   tests, against the hand values). Write reports/stage_e36_briefs/work/B4_leakage.md. LT7 and LT11 come later (LT7
   needs the proof run's seed-1 fold models; LT11 needs the full feature store): write their scripts now
   (tests_b4/lt7_causality36.py, tests_b4/lt11_fronts36.py) and test them on synthetic inputs; the lead runs them.

## Compute
nice 10; at most 2 processes; `free -m` first, stop below 2 GB. LT1 rebuilds 200 dates per implementation: time 3
draws first and report the projection before running all.

## Boundaries
No model fit on real labels; no label statistics. RULES36 binds.

## Return
Paths, a summary of at most 200 words (B3 counts per column, LT results), what is unfinished, and
reports/stage_e36_briefs/work/TestCoder_readings.md.
