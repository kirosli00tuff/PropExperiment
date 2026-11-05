# Brief: MathRecheck-FableXHigh (Stage E.36 B7 re-check; lead session 11, 2026-11-05)

You are an independent checker in a fresh context. You wrote none of this code. Do not spawn workers; do not ask questions. R/stage_e36_briefs/RULES36.md binds you (firewall rule 1, no outcomes rule 4).

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36. Protocol: R/stage_e34_zl_protocol_v1.1.md. Readings: R/stage_e36_protocol_readings.md lines 414-end, and earlier rulings by grep.

Objective (one): from raw records and the protocol text, recompute by hand the values the rulings R-S9-5 to -8 moved, and say whether A (D/features/bf1ff5ecb006, D/labels/04a866e75225) and B (D/implB/features/a7a3cff0a685, D/implB/labels/2f79e9945403) hold them.

"By hand" has the meaning of R/stage_e36_briefs/briefs/brief_MathReviewer.md section 1 (read that section): your own short script, raw records through the raw loaders of W/pipeline/data36.py, P1.2 drops applied yourself, no import or copy of feature or label code from W/pipeline/ or W/implB/. Earlier work you may read: R/stage_e36_briefs/review/MathReview.md (its findings and its list of what it did not reach) and R/stage_e36_briefs/review/math_work/ (its scripts are a starting point, written by a reviewer and not by the coders; note they computed the old rule). W/FD2Trace_report.md sections 1-5.

Cover at least:
(a) sigma_ZL (R-S9-7 (i)) on 3 of the changed dates, one after each of 2021-11-26, 2022-11-25 and 2023-11-24: the pool with 210 intervals from the early-close date, the interval (12:05, 12:06] out. Say what the old value was (D/features/b6c0249d60c7/_day) and the relative change. Give the pool size. W/B3_agreement.md "Run r5" lists the changed dates.
(b) the L1.3 fit (R-S9-7 (ii)) on one date whose fit history holds an early-close date: samples, a, b_S, b_M, sd_e.
(c) C_6, L1_3, L2_7, L2_8 and L2_9 at 2 rows of a changed date, one of them outside the B3 dates.
(d) closed rows of a half day: i = 211 (O undefined; rS_k, rM_k and L1_7 as R-S9-5 and R-S9-6 say), i = 212, and i = 262; the flags C_11 and C_12 on those rows. What the raw record shows at those minutes.
(e) L1_4 at i = 0 and i = 5 on an FD2 date (R-S9-8, R-S9-11 (c)), with the valid L1_1 at t.
(f) one regular date with no early close in its history: 3 values unchanged from the old tree, as the control.
(g) labels: if a B3 date's sigma changed, one T15 and one T30 row on that date with the barrier from the new sigma, by hand, against both trees. Label values appear only inside these equality checks, and only on the 20 B3 dates: never a class share, a mean net or any other statistic.
(i) Crossed states (R-S11-6, N-L1, E33:L03; review/CodeRead_Lab.md lines 54-61): on the 6 dates 2021-06-30, 2021-09-30, 2021-11-24, 2022-08-12, 2023-06-16, 2023-11-08, list each two-sided good front update with bid_1 >= ask_1 inside the session (ts_recv, the state, how long it lasts). Say for each whether any row of the 5 labels has a price lookup on that state: the mid at t, the entry and exit touch lookups of the FH labels, a barrier check on the TB span. Grid times and record states only: no label value. Say which dates are excluded dates.
(h) If it costs little, reach what MathReview names as not reached: R-S3-E88, R-S5-A1/A2, R-S3-E11 as a value. R-S3-E16 has no real case. Say which you reached.

Tolerance (G7): features within 1e-9 relative (1e-12 absolute near 0); labels and classes exactly. A disagreement is a finding for the lead; fix nothing.

Rules: nice 10, one process, `free -m` first; a long LT job may be running: never stop one. No builds; no compare_b3.py; no edits under W/pipeline/, W/implB/ or the readings. Work files under R/stage_e36_briefs/review/recheck_scratch/Math/. Times from `date`, America/Vancouver.

Output: R/stage_e36_briefs/review/MathRecheck.md, written as you go: a table (date, time or i, ID, your value, A, B, old tree, agree or not), then findings graded BLOCKING, SHOULD FIX or NOTE with file:line where code is at fault, and what you did not reach. Return the path, the counts and a summary of at most 200 words. The lead confirms your model from the transcript.
