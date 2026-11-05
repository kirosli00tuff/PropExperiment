# Brief: FixCoderB2-OpusXHigh (Stage E.36, lead session 5, written 08:25:26 MST 2026-11-04)

Objective (one): apply the lead's fix-round rulings to implementation B (implB), with tests, then rebuild the 20 B3
dates. You continue FixCoderB's code (code sha12 bce18c22a887); earlier workers cannot be messaged. You learn the
rules from the ruling text only (implementation independence).

Read first (by section): reports/stage_e36_briefs/RULES36.md (all; binding, including the lineage rule);
reports/stage_e36_protocol_readings.md section "Fix-round rulings (lead session 5 ...)" (verbatim; binding) and
R-S3-E06, -E08, -E11, -E17, -E88, -E89 in "Ruling-sheet rulings"; protocol reports/stage_e34_zl_protocol_v1.1.md
lines 155-163 and 355-445 (G1-G4, C, F10); work/FeatureCoder2_readings.md (your predecessors' choices, section "R-S3
fixes (FixCoderB)" last) and work/FixCoderB_progress.md (build commands, scratch scripts in work/FixCoderB_scratch/).
Code: reports/stage_e36_briefs/work/implB/ (bookB36, barsB36, dayB36, featB36, build_featB36, tests/).

Do:
1. For each of R-S5-A3, -A1, -A2, -A4, -B1, -B2: state in your progress file what B's code does now, and change it
   where it differs from the ruling. R-S5-A3: keep the one sweep test per set at the first F_LAST record at or after
   its last T; count each set's results and not-computable flags at c_S = max(ts_recv of the test point, ts_recv of
   the closing record), each refill and not-computable refill test at max(its batch end, c_S of every set it depends
   on); a set with no closing record in its open interval is not counted and invalidates nothing; report how many.
   Mark each change `# READING R-S5-xx`.
2. Hand-built tests, answers computed by hand inside each test; each test of a changed rule fails on bce18c22a887
   (say so); a rule B already met gets one test that pins it. Include a truncation test of your own design: a set of
   two event batches with a minute mark between them gives the same SW15 on the full stream and on the stream
   truncated at ts_recv <= the mark. Run `uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/implB/tests`;
   all pass.
3. Rebuild the 20 B3 dates (same command form as FixCoderB; `free -m` first; up to 3 processes at nice 10; stop if
   available memory < 2 GB; the other fix coder may build at the same time). Report: new code sha12, tree under
   /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/<sha12>/, changed cells per column vs
   bce18c22a887 (counts and locations only), day files equal or not, the stream stats (sets moved to a later mark,
   sets with no closing record).
4. Append "R-S5 fixes (FixCoderB2)" to work/FeatureCoder2_readings.md: changes, tests, any new sub-choice (rule 8;
   the lead rules it). Keep work/FixCoderB2_progress.md current (one line per step, `date` times as printed).

Boundaries: implementation B only. Lineage: from work/pipeline/ you may use only guard36 and data36's raw loaders;
never open work/pipeline/feat36.py, lab36.py, build_features36.py, build_labels36.py, their tests,
work/FeatureCoder_*, work/LabelCoder_*, work/FixCoderA*, or derived/e36/features/ and derived/e36/labels/. Labels
are not changed. Never touch derived/e36/proofs/ or run_proofs36.py. No label statistic, no model fit, no outcome
read (rule 4). Superseded trees stay. Do not run graphify. Backups under work/FixCoderB2_scratch/, never /tmp.
Return (rule 10): paths, summary <= 200 words (new sha12, tests, changed cells per column), anything unfinished,
readings added.
