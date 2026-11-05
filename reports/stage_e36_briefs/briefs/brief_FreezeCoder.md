# Brief: FreezeCoder-OpusXHigh (Stage E.36, lead session 3, 21:12 PDT 2026-10-29)

Objective (one): write the pipeline freeze tool reports/stage_e36_briefs/work/lead/freeze36.py and its tests
work/lead/test_freeze36.py, adapted from E.33's freeze33.py and test_freeze33.py, and prove it with a dry run.

Read (by section): reports/stage_e36_briefs/RULES36.md (binding); docs/prompts/STAGE_E.36.md B7 ("Freeze the pipeline:
reports/stage_e36_pipeline_freeze.sha256 (every code file, config, the readings file and uv.lock)") and C1; protocol
reports/stage_e34_zl_protocol_v1.1.md P0.2, P5, P7.1, P10.4 (by grep); E.33's reports/stage_e33_briefs/work/lead/
freeze33.py (57 KB: read by section; its docstring states the method: files found by measuring imports and opens
under an audit hook, a derived-inputs manifest, documents and verification-evidence sections, build / verify /
check-proofs) and test_freeze33.py; work/lead/c1_freeze36.py (it takes the pipeline sha256 = sha256 of the freeze
file); work/pipeline/run_proofs36.py and work/ProofCoder_readings.md ProofCoder-8 (the proof run's run-once pin: which
modules, versions and constants it hashes, and where it writes that manifest under
/mnt/large-storage/market_data/PropExperiment/derived/e36/proofs/).

Adapt for E.36: pipeline = work/pipeline/*.py (A) and every repo file they import or open (harness included, found by
measuring); guard36 replaces guard33 for refused paths; derived inputs = the ZL split store, the Z4 ZL definitions, the
117 ohlcv-1m bar files, the release calendars and any other file outside the repo that the loaders read (hash with
ONE process at nice 10 while the proof job runs; resumable); documents = every work/*_readings.md, INTERFACE36.md,
RULES36.md, reports/stage_e36_protocol_readings.md, the protocol v1.1 file and its sha256 file; verification evidence =
work/implB/, every tests directory (pipeline/tests, implB/tests, tests_b3, tests_b4); tools = freeze36.py,
c1_freeze36.py, p10_watch36.py when present. check-proofs: every module and constant the 40-seed proof run pinned must
equal its freeze entry (exit 1 otherwise), with E.33's exit-2 rule for a file the proof run can execute that the pin
does not cover and that changed after the proof run started or differs from git HEAD.

Dry run: build to work/lead/dry/ (never the final reports/stage_e36_pipeline_freeze.sha256), then verify against it,
and report counts per section and anything the build stopped on (a constant needing a class, a refused path). The
pipeline code is still changing (fix workers are running): the dry run proves the tool, it freezes nothing. Run
check-proofs only after the proof run's log has an rc line (check `grep -c '^rc=' work/logs/proofs36.log`); if it has
not ended when you finish, leave that step to the lead with the exact command.

Boundaries: read-only on pipeline code (edit nothing in work/pipeline/ or implB/); probes open data only through the
guarded loaders and print counts only (RULES36 rules 2 and 4); no outcome, no Databento; do not touch the proof job.
Write work/FreezeCoder_progress.md (one line per step, `date` times).
Return (RULES36 rule 10): paths, summary <= 200 words (commands, sections and counts in the dry run, tests), open points.

## Restart addendum (lead session 4, 2026-11-04 03:11:05 MST; overrides the lines above where they conflict)
- Your first attempt (started 21:08 PDT 2026-10-29) was cut by the usage limit after reading only. It wrote the start
  line of work/FreezeCoder_progress.md and changed no other file. Append a "restart" line there and continue.
- The 40-seed proof run ENDED: work/logs/proofs36.log has its rc line (rc=0 at 22:16:28 PDT 2026-10-29), so run
  check-proofs in this dry run and report its exit code and every mismatch.
- Fix coders A and B are running (feat36.py, its tests and implB change; WatchCoder may add p10_watch36.py): the dry
  run proves the tool, it freezes nothing. Hashing stays ONE process at nice 10.
- The system clock now prints America/Vancouver as MST (UTC-7); log `date` output as printed.
