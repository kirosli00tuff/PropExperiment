# WatchCoder readings (Stage E.36, p10_watch36.py; RULES36 rule 8). The lead decides each.

W1 Stop comparison. P10.3: "The search stops when its measured wall time exceeds 3 x R_ZL". Readings: > or >=.
   Chosen: measured > threshold (literal "exceeds"); with 10 s checks the difference is at most one check.
W2 Before the first fold start the fit term is 0 and measured = B; the rule is still evaluated, so a B above
   3 x R_ZL alone would stop at once. Conservative (stops compute sooner); not reachable at B near 1,200-3,600 s.
W3 Session boundary and dead time. A session starts at "INFO registration checked for" (or a "INFO manifest {"
   line not directly after it). Dead span = previous runner line (any timestamped non-rc line, wrapper lines
   included) to that start. Literal to the brief ("last log line ... next session's first line"); it also excludes
   any time the old runner was alive but silent after its last line, which is the less conservative side; the
   lead's definition, not changed. Consequence: a wrapper that runs several sessions back to back in one process
   group (the proof run: 40 sessions, 54.5 s of gaps) has those gaps excluded; the real search is one runner.
W4 A collector pause still open when its session ends closes at that session's last line (the dead span takes
   over); an open pause in the live session runs to now.
W5 rc line. Ends the watch only when its time is at or after the latest session start (an rc line left by a
   crashed earlier run in an appended stdout file does not end the watch of the restart). An rc line with no time
   takes the time of the timed line before it in its file. The process-group check is the backstop either way.
W6 Same line in two inputs (run_*.log and the runner's stderr copy in the stdout file) counts once (multiset
   union keyed on time, kind and text).
W7 Process counts. R_ZL uses --p-l/--p-g as passed; the manifest's max_procs and min(max_procs, 8 // lgbm_threads)
   are only reported (process_counts_match), never applied.
W8 Naive log times are read as America/Vancouver (tzdata on this machine has [location removed] on permanent UTC-7 since
   2026-11-01; the repeated-hour logic only matters for pre-2026-11 logs). main() prints system_tz_is_vancouver.
