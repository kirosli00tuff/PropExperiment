# Restart note for FixCoderA2-OpusXHigh (lead session 7, 14:04:35 MST)

Read after brief_FixCoderA2.md; this note wins where they differ. You continue a stopped predecessor: read
work/FixCoderA2_progress.md first, keep its edits, do not redo finished steps. Brief steps 1-2 are done on
b82b3cae3383; steps 3-4 remain, plus the one code change below. No build of yours is running (checked by the lead).

Lead rulings on the predecessor's sub-choices: reports/stage_e36_protocol_readings.md, section "Session 7 rulings"
(grep -n "Session 7 rulings"; read that section only).
- R-S7-1 (FixCoderA2-1): (a) stands. No code change.
- R-S7-2 (FixCoderA2-2): OVERRULED, code change. A side that is 0 by F10.7's change rule is still checked: QI1s is invalid
  unless M_ZL is defined at every state of that side's set, from the change's own state through the state as of t.
  The state before the change stays out of the set. RED first: a hand-built test of the ruling's discriminating case
  (bid_1 rises at t - 0.5 s, ask_1 falls to lock at t - 0.3 s and rises back at t - 0.1 s: invalid at t; b82b3cae3383
  gives -1) in tests/test_feat36_rs5.py, plus a case where the same side's states are all defined and the value stays
  valid. Then change feat36.py with a `# READING R-S7-2` mark. Keep qi_b2_wide_extra as a report-only count of the
  instants this ruling newly invalidates, and report it on the B3 dates.
- R-S7-3 (FixCoderA2-3): no code change; cite it in the readings.
- R-S7-4: check that `wall_is_open` is true at 12:05:00 and false at 12:06:00 on an early-close date, and that the closed
  decision minutes are 52 per date, 208 on the 4 early-close dates. If A differs, apply the ruling and log it.

Then:
1. Run the tests (`pytest -q`, tail only).
2. Brief step 3 on the NEW sha12. The code change changes the sha12, so the build is a new tree. The partial
   b82b3cae3383 tree stays as it is, superseded; do not resume it. The comparison base stays 7017fed5ef61. DC3 r3 uses the
   predecessor's scratch run_dc3_r3.py and diff_dc3_r3.py. Report rf_unclosed and qi_b2_wide_extra.
3. Brief step 4: finish the section "R-S5 fixes (FixCoderA2)" in work/FeatureCoder_readings.md: drop "PARTIAL", fill in
   the pending counts, cite R-S7-1 to R-S7-4.

Beside your build runs one detached build of the other pipeline (2 processes, started by the lead): keep to the brief's
3 processes, nice 10, stop if available memory < 2 GB. Never kill a process you did not start. Return per the
brief's last line.
