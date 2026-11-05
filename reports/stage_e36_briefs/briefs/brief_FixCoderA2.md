# Brief: FixCoderA2-OpusXHigh (Stage E.36, lead session 5, written 08:24:56 MST 2026-11-04)

Objective (one): apply the lead's fix-round rulings to implementation A (feat36), with tests, then rebuild the 20 B3
dates and re-run DC3. You continue FixCoderA's code (code sha12 7017fed5ef61); earlier workers cannot be messaged.

Read first (by section): reports/stage_e36_briefs/RULES36.md (all; binding, including the lineage rule);
reports/stage_e36_protocol_readings.md section "Fix-round rulings (lead session 5 ...)" (verbatim; binding) and
R-S3-E06, -E08, -E11, -E88 in "Ruling-sheet rulings"; protocol reports/stage_e34_zl_protocol_v1.1.md lines 155-163
and 355-445 (G1-G4, F10); work/FeatureCoder_readings.md section "R-S3 fixes (FixCoderA)" (FixCoderA-1..4, its
worked case and counts); work/FixCoderA_progress.md (build and DC3 commands: work/FixCoderA_scratch/run_dc3_r2.py).
Code: reports/stage_e36_briefs/work/pipeline/feat36.py, build_features36.py, tests/test_feat36*.py.

Do:
1. R-S5-A3: keep R-S3-E11's test; count each set's sweep results and not-computable flags at c_S = max(ts_recv of
   the test point, ts_recv of the closing record), each refill and not-computable refill test at max(its batch end,
   c_S of every set it depends on), and leave uncounted a set with no closing record in its open interval (v);
   report how many such sets. Mark `# READING R-S5-A3`. R-S5-B1: check A at the tie (last change at exactly q - 1 s);
   change A only if it differs. R-S5-B2: QI1s invalid unless M_ZL is defined at every state entering either minimum
   (`# READING R-S5-B2`). R-S5-A1, -A2, -A4 are A's own choices: confirm the code still does them.
2. Hand-built tests, answers computed by hand inside each test; each test of a changed rule fails on 7017fed5ef61
   (say so). Include one truncation test: FixCoderA's worked two-batch case gives the same SW15 at 09:01 on the full
   stream and on the stream truncated at ts_recv <= 09:01. Run `uv run pytest -q -p no:cacheprovider
   tests/test_feat36.py tests/test_feat36_rs3.py` plus your new file; all pass. Do not edit or run tests_b3/tests_b4.
3. Rebuild the 20 B3 dates (same command form as FixCoderA; `free -m` first; up to 3 processes at nice 10; stop if
   available memory < 2 GB; the other fix coder may build at the same time). Report: new code sha12, tree under
   /mnt/large-storage/market_data/PropExperiment/derived/e36/features/<sha12>/, changed cells per column vs
   7017fed5ef61 (counts and locations only), _day sigma/fronts/segment/l13/refs equal or not, the stream stats
   (sets moved to a later mark, sets with no closing record). Re-run DC3 on the new code as FixCoderA did (r3 output
   beside r2) and report bucket differences.
4. Append "R-S5 fixes (FixCoderA2)" to work/FeatureCoder_readings.md: changes, tests, any new sub-choice (rule 8; the
   lead rules it). Keep work/FixCoderA2_progress.md current (one line per step, `date` times as printed).

Boundaries: implementation A only. Never open work/implB/, work/FeatureCoder2_*, work/LabelCoder2_*, work/FixCoderB*,
or derived/e36/implB/. Labels are not changed. Never touch derived/e36/proofs/ or run_proofs36.py. No label
statistic, no model fit, no outcome read (rule 4). Superseded trees stay. Do not run graphify (the lead does). Backups
under work/FixCoderA2_scratch/, never /tmp.
Return (rule 10): paths, summary <= 200 words (new sha12, tests, changed cells per column, DC3), anything unfinished,
readings added.
