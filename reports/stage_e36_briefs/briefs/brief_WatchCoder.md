# Brief: WatchCoder-OpusHigh (Stage E.36, lead session 3, 21:12 PDT 2026-10-29)

Objective (one): write the P10.3 stop watchdog reports/stage_e36_briefs/work/lead/p10_watch36.py and its tests
work/lead/test_p10_watch36.py, implementing the lead's ruling R-S3-E44 exactly.

Read (by section): reports/stage_e36_briefs/RULES36.md (binding); reports/stage_e36_protocol_readings.md ruling
R-S3-E44 (verbatim); protocol reports/stage_e34_zl_protocol_v1.1.md P10.3 (lines 652-662); reports/stage_e34_briefs/
P10_compute_ref.md sections 2-3 (the frozen R_ZL formula; build term A6 "measured as E.33 measured it: first to last
DONE"); work/pipeline/run_search36.py (only its log formats: fold start/finish lines, 'pausing submissions' and the
resume line of `in_collector_window`, the final rc line, the DONE markers; do not edit it); E.33's model
reports/stage_e33_briefs/work/lead/p10_watch.py (adapt it).

Lead decisions you implement (fixed; do not change):
- Measured search wall time = B + fit wall time. B = the production feature build's wall time, first to last DONE
  (passed as --build-seconds; the lead measures it). Fit wall time runs from the first real-outcome fold start in the
  runner log, minus (a) spans the runner logs as a collector-window pause (from 'pausing submissions' to its resume
  line) and (b) dead time: the gap between a runner session's last log line and the next session's first line when the
  runner was restarted (no runner alive). Parse the log; never rely on the watchdog having run continuously.
- Stop threshold = 3 x R_ZL. R_ZL from the frozen section 2-3 formula at the process counts the lead passes (--p-l,
  --p-g; the four set sizes 22, 23, 26, 43 as defaults), with the reference's own central build term B_ZL (the
  measured B enters the measured side only, never the threshold). Follow the reference literally and state in a
  docstring which inputs the formula takes. Give a function r_zl(...) and a test that reproduces 7,965 s (and
  23,895 s for 3 x) at the reference counts P_L 8, P_G 2. A --r-zl override exists for the lead.
- At the stop: SIGTERM to the runner's process group (--pgid), wait up to 30 s, then SIGKILL; write a STOP json
  (--out) with every quantity (first fit time, pauses, dead spans, B, fits net, measured, threshold, signal used,
  time) and the list of configuration ids with DONE markers at that moment (path to the DONE directory as an
  argument). It exits by itself when the runner writes its rc line or its process group is gone.
- Check every 10 s; times America/Vancouver in printed fields.
Tests (synthetic logs and a fake clock; a dummy `sleep` process group for the signal test): no stop below threshold;
stop at the threshold; a pause excluded; a restart gap excluded; rc line ends it; R_ZL reproduction; a malformed line
does not crash it (it is counted and reported). Run `uv run pytest -q -p no:cacheprovider work/lead/test_p10_watch36.py`.

Boundaries: no real data, no outcome, no Databento; do not edit run_search36.py or any pipeline file; do not touch the
running proof job. Write work/WatchCoder_progress.md (one line per step, `date` times).
Return (RULES36 rule 10): paths, summary <= 200 words (command line, threshold at the reference counts, tests), open
points.

## Restart addendum (lead session 4, 2026-11-04 03:11:05 MST; overrides the lines above where they conflict)
- Your first attempt (started 21:08 PDT 2026-10-29) was cut by the usage limit after reading only. It wrote the start
  line of work/WatchCoder_progress.md and changed no other file. Append a "restart" line there and continue.
- The 40-seed proof run ENDED (rc=0 at 22:16:28 PDT 2026-10-29); work/logs/proofs36.log shows the final rc line and
  the per-seed lines as format examples. Read "the running proof job" above as ended.
- Fix coders A and B are running (feat36.py and implB change); do not read or edit their files beyond what this brief
  names. The system clock now prints America/Vancouver as MST (UTC-7); log `date` output as printed.
