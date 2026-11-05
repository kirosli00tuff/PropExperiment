# Restart note for B3Check-OpusXHigh (lead session 7, 14:22:38 MST)

Read after brief_B3Check.md; this note wins where they differ. This is round r3; earlier outputs stay.
Final code: A feat36 b6c0249d60c7, tree derived/e36/features/b6c0249d60c7/ (B3 scope complete; a detached full build of the
same sha is filling the other dates, so read B3 dates only and never start a build of A or B). B implB eee7b1119e28,
tree derived/e36/implB/features/eee7b1119e28/ (full build done). derived/ = /mnt/large-storage/market_data/PropExperiment/derived/e36.
Rulings since your brief was written: reports/stage_e36_protocol_readings.md, sections "Fix-round rulings" (R-S5-*) and
"Session 7 rulings" (R-S7-*); read those two sections only. The proof run is done (B5 PASS). At most 2 processes, nice 10.
Target: 0 disagreements on the 20 B3 dates, every column and every _day key. Trace any difference to a record and name
the ruling that decides it; report it for the lead to rule. Do not change either implementation.
Also reconcile the two coders' stream counts on the 319 pass-1 dates, which differ:
- A (work/FixCoderA2_scratch/diag_7017_vs_b6c0.json, work/FixCoderA2_progress.md): sets to a later mark 9,167; unclosed 49.
  FixCoderA's tested-set count at the earlier code was 5,971,792.
- B (work/FixCoderB2_scratch/compare_bce1_vs_eee7.json, stream_stats): tested 5,996,582; later mark 9,279; no closing 50.
Say for each count whether the gap is a definition (which sets each one counts) or a real difference. A real difference
that can enter a window or a trailing reference is a disagreement even if the 20 dates' cells agree: trace it to the sets
and the dates. Return per the brief's last line.
