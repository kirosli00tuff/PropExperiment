# Brief: FD2Trace-OpusXHigh (lead session 9, 2026-11-04)

Objective (one): find the cause of every differing cell in the A-vs-B full-tree comparison, and say what the protocol text decides. You change no
code and make no ruling.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work,
D = /mnt/large-storage/market_data/PropExperiment/derived/e36.
A = D/features/b6c0249d60c7 (code W/pipeline/feat36.py, build_features36.py). B = D/implB/features/d9190daf0083 (code W/implB/).

The finding (W/FullCompare_r3full.md, W/b3_runs/r3full.md): 2,588 of 9,001,964 cells beyond G7, 164 rows, 8 dates, all FD2.
- 53 rows each, nearly every row: 2021-11-26 (980 cells), 2022-11-25 (670), 2023-11-24 (930). Columns C_11, C_12, L1_1-L1_8, L2_1-L2_9; the
  per-date table shows some columns 0 on some of these dates (C_11, C_12, L1_3, L2_7-L2_9 on 2022-11-25; L2_4 on 2023-11-24). Explain that too.
- 1 row each: 2021-07-06, 2022-07-05, 2023-07-05, 2023-12-26, 2024-01-02. L1_4 on all five, C_11 on three.
- The other 788 dates: 0 cells. _day: 0 of 4,896 keys. No F09 or F10 column differs.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you).
- W/B3_agreement.md lines 425-448 (what is known about FD2 axes; those stream differences were shown not to reach F10 windows; it says nothing
  about these columns, and FD2 dates had no cell-level comparison).
- Protocol R/stage_e34_zl_protocol_v1.1.md: G3 (line 369), lines 373 and 403-420 for the L1 and L2 rows, the C.11 and C.12 rows; find by grep the
  text on the lookback across dates, "in segment", and closed or short sessions. Inherited text: R/stage_e32_discovery_protocol.md, by grep only.
- R/stage_e36_protocol_readings.md by grep: R-B3-FD2 and any ruling naming a lookback, segment, FD2, half day or early close. W/*_readings.md by grep.
- Code by grep and line ranges. `graphify query "<question>"` answers where a name lives.

Steps. Keep W/FD2Trace_progress.md, one line per step, times from `date`.
1. A small script of yours, in W/FD2Trace_scratch/ (not under W/pipeline/ or W/implB/), that loads the 8 dates from both trees and prints, per date
   and column: the marks that differ, the size of the gaps, and which side is 0 or invalid. Write it to a file; keep what enters your context short.
2. Trace each kind of difference to its first cause: the first differing intermediate quantity (bar series, axis, segment boundary, the rows inside a
   lookback, a mean or sd, a sigma, a validity flag), with file:line on each side. Every one of the 2,588 cells must fall under a named cause;
   give the count per cause and per date. Say why the 3 half days differ on most rows and the 5 other dates on one row, and why F09 and F10 do not.
3. For each cause, compute the correct value of at least 2 cells by hand from the protocol text with a short script of your own that reads raw
   records through W/pipeline/data36.py's raw loaders (every read passes guard36) and imports no feature code from either side. Give both sides' values
   beside it. If the text leaves the case open, say so: state each reading, the line it rests on, and which is the more conservative under the binding
   order, and compute the value under each. Do not choose between open readings: the lead rules.
4. For each cause, the blast radius if the less correct side were fixed: only the code it needs (file:line, not a patch), and whether it would change
   any cell outside these 8 dates (count it if you can). Also give, per date, the number of the 164 rows with row_ok and with entry_ok true per label
   (flags only, from A's label tree D/labels/04a866e75225): the protocol's exclusion may already keep some of them out of training or decisions.
5. Write W/FD2Trace_report.md: the causes with their counts, hand values, the text, each cause's verdict (A departs, B departs, both depart, or open
   reading), and what you could not settle.

Boundaries: read only on code and trees. Edit nothing under W/pipeline/, W/implB/, the protocol readings or the freeze. Build no tree. Do not run
compare_b3.py on all dates (it has run). Feature values go to your scratch files and the report, as few as make the case. No label value and no label
statistic (rule 4); the flags in step 4 are the only label-tree columns you read. At most 2 processes, nice 10, `free -m` first; two reviewers and an LT
worker run beside you, so small per-date scripts only. No heavy run 15:30-16:00 MST. No commits. Holdout stays sealed; report `unlocks_logged` at the end.

Return (rule 10): the path, a summary of at most 200 words (causes, cells per cause, verdict per cause, row_ok counts), and anything unfinished.
