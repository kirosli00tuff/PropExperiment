# Brief: FixCoderB-OpusXHigh (Stage E.36, lead session 3, 21:05 PDT 2026-10-29)

Objective (one): apply the lead's rulings R-S3-E02, R-S3-E06 and R-S3-E08 to implementation B (Coder-B's features),
with tests, then rebuild the 20 B3 dates. You are a fresh worker continuing FeatureCoder2's code; FeatureCoder2's
session cannot be messaged.

Read first (by section): reports/stage_e36_briefs/RULES36.md (all; binding, including the lineage rule) and
INTERFACE36.md (the parts you touch); reports/stage_e36_protocol_readings.md, sections "B3 rulings" and "Ruling-sheet
rulings (lead session 3...)" (the rulings you apply, verbatim; R-B3-F1, F3, F4 are already in B's code); protocol
reports/stage_e34_zl_protocol_v1.1.md lines 85-100 (0.3) and 355-445 (G1-G4, F09, C, F10); the ruling sheet
reports/stage_e36_briefs/work/readings_ruling_sheet.md entries E02 (lines 161-178), E06 (205-220), E08 (228-241) for
the readings' wording only; work/FeatureCoder2_readings.md and work/FeatureCoder2_progress.md (your predecessor's
choices, build commands and test names). Code: work/implB/ (bookB36, barsB36, dayB36, featB36, build_featB36 and
work/implB/tests/).

Do:
1. R-S3-E02: staleness of a ZS or ZM close at F09 window sample points uses the wall clock: a close stamped earlier
   than s - 2 min, s the sample's wall instant, is stale and that sample undefined (replace the open-time-axis test in
   `at_pos`; staleness stays tested at t and at every sample point). R-S3-E06: in QI1s, when t_c is the time of the
   last change of bid_1, the state set starts at the change's own state in record order; states at the old price that
   share that ts_recv are not in the minimum (ask symmetric). R-S3-E08: QI1s is invalid unless M_ZL is defined at the
   instant (both sides, bid_1 < ask_1, update not bad); an invalid mark is skipped by F10.8. Mark each change
   `# READING R-S3-Exx`.
2. Hand-built tests, one or more per ruling, answers computed by hand inside the test, each failing on the old code
   (say so). Run implB's whole test set: `uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/implB/tests`.
3. Rebuild the 20 B3 dates with the new code (same command form as FeatureCoder2's last 20-date rebuild; `nice -n 10`,
   ONE process: the lead's 8-process proof job is running). Report: new code sha12, output tree under
   /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/<sha12>/, and changed cells per column
   against tree 055a6b743dcc (counts and locations only); sigma, L1.3, segment, fronts equal or not.
4. Append a section "R-S3 fixes (FixCoderB)" to work/FeatureCoder2_readings.md: what changed, tests, any new
   sub-choice (rule 8; the lead rules it). Keep work/FixCoderB_progress.md current (one line per step, `date` times).

Boundaries: implementation B only. Lineage: from work/pipeline/ you may use only guard36 and data36's raw loaders;
never open work/pipeline/feat36.py, lab36.py, build_features36.py, build_labels36.py, their tests,
work/FeatureCoder_*, work/LabelCoder_*, work/FixCoderA_*, or derived/e36/features/ and derived/e36/labels/
(implementation independence). Labels are not changed by these rulings. Never touch derived/e36/proofs/ or the
running proof job. No label statistic, no model fit (rule 4). Superseded trees stay in place.
Return (rule 10): paths, summary <= 200 words (new sha12, tests, changed cells per column), anything unfinished,
readings added.

## Restart addendum (lead session 4, 2026-11-04 03:11:05 MST; overrides the lines above where they conflict)
- Your first attempt (started 21:06-21:09 PDT 2026-10-29) was cut by the usage limit after reading only. It wrote the
  start lines of work/FixCoderB_progress.md and changed no other file (the lead checked every action in its
  transcript). Append a "restart" line to that progress file and continue there. A backup copy, if you want one, goes under work/FixCoderB_scratch/, never /tmp.
- The 40-seed proof run ENDED (rc=0 at 22:16:28 PDT 2026-10-29). Read "the running proof job" above as ended; never
  touch derived/e36/proofs/ or run_proofs36.py all the same.
- Step 3 compute: up to 3 processes at nice 10 (replaces "ONE process"), `free -m` first; stop if available memory
  falls below 2 GB. The other fix coder may rebuild at the same time (at most 2 heavy jobs at once).
- The system clock now prints America/Vancouver as MST (UTC-7, the same offset as PDT); log `date` output as printed.
