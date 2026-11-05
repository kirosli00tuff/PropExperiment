# TestCoder (E.36 B3 agreement and B4 leakage tests): readings

TestCoder-OpusXHigh, 2026-10-29. RULES36 rule 8: where the protocol or the brief leaves open a detail of a test that
can change a count, the reading below was implemented and marked; the lead decides each. None of these changes a
feature, a label or a selection; they fix how the tests count. Code: reports/stage_e36_briefs/work/pipeline/tests_b3/
and tests_b4/.

TestCoder-1 (B3 label tolerance). Text: E.32 P4 G7 (lines 393-394) "labels and classes exactly equal (prices are
integer ticks)"; the brief: "integer fields and classes exactly; nets and weights within 1e-9". Readings: (a) every
label column exactly (G7 literal); (b) nets and weights within 1e-9 absolute; (c) nets, weights and mid_move within
G7's numeric rule |a - b| <= max(1e-9 max(|a|, |b|), 1e-12). Chosen: (c), with every agreement that is not bit-equal
counted in its own column ("inexact"). Why conservative: the report answers (a) as well; runs r1 and r2 show 0
inexact label cells, so all three readings give the same verdict. Code: compare_b3.LABEL_TOL_COLS.

TestCoder-2 (LT1 and LT8 draw order). Text: lead rule R-B4-1 (STATE 16:52): "[quote removed: 21 words]".
Readings: (a) vectorised, all 200 date indices first, then all 200 minutes (rng.integers(0, 796, 200), then
rng.integers(0, 263, 200)); (b) interleaved, one date and one minute per draw. Chosen: (a); integers equals
choice(796, size) with replacement for this generator (checked). Neither reading uses any data; (a) is the plain
reading of two draws over the set. Files written before any LT1 or LT8 computation: work/LT1_draw.json (200 times on
180 dates, 9 on excluded dates), work/LT8_draw.json (200 times on 182 dates, 9 on excluded dates). Code: draws36.py.

TestCoder-3 (LT8 count report). Text: P4.1 LT8 "[quote removed: 20 words]"; R-S1-3 adds the same share with bar membership by ts_recv. Readings and choices:
grid minutes = every G_15 minute (263 a date) of the dates given (all 796 OOF dates for the report), not only the 200
draws; bar membership by ts_event = ts_event in [t - 1 min, t); "the last" = the largest ts_event, and among T records
sharing it the largest ts_recv (the minute counts if any of them arrives after t: the larger count, so conservative);
T records of D's front after the P1.2 drops; shares given over all grid minutes and over the minutes whose bar holds a
T record. By ts_recv membership the share is 0 by construction; it is computed as a check of the code path.
Code: lt8_bars36.count_minutes.

TestCoder-4 (LT2 scope). Text: E.32 P4.1 LT2 "[quote removed: 24 words]". Chosen: every kept row (row_ok) is checked against the row rules
over its whole possible span (FH [t, t + L + h], TB [t, t + 2L + h], E33:R-L10), the realised span end (FH exactly
t + L + h; TB in (t + L, t + 2L + h]), D's ts_recv window, the release windows, P1.4, every book update in the span
two-sided and not bad, M_ZL(t) defined, the limit band (exact rationals), one front (the table's _excl front id
equals the checking calendar's, and both calendars agree), TB m0 = M_ZL(t + L) defined, and row_ok implies
entry_ok; every entry minute against the entry rules on [t, t + L + h] (R-B3-D2). Each implementation is checked
against the OTHER implementation's book and calendar. Added (power): removed rows and non-entry minutes that no rule
explains are counted (expected 0). The feature half checks every feature row's t_ns = 08:35 CT + i min and its date;
LT1 tests what enters before the cut-off. Code: lt2_span36.py.

TestCoder-5 (LT8 run 2). Text: "[quote removed: 20 words]". Chosen: the columns that read no bar (C_1..C_10, C_13, C_15, F10_1..F10_12) must equal
production; the 17 F09 columns and their validity flags C_11 and C_12 may differ (G3 ties the flags to F09 validity,
and a missing rule-B bar can make a root stale); the changed F09 cells are counted as the test's power. Run 1 must
equal production in all 43 columns. Code: lt8_bars36.judge.

TestCoder-6 (LT8 bar deletion). Neither builder has a bar-only cut-off (INTERFACE36 3.1's cutoff_ns truncates the book
as well, which would change F10 and C at t). Chosen: lt_patch36.py replaces data36.load_bars_raw in the builder's own
process before the builder is imported (a later `from data36 import load_bars_raw` binds the filtered loader) and
drops every bar with ts_event >= the deletion instant; the book and the definitions stay whole; a run whose patch saw
no loader call is reported "not_exercised", never passed. The builders' files are not edited. Limit: a builder that
reads bars another way, or in a spawned (not forked) child, is not reached; the hit counts show it.

TestCoder-7 (LT1 comparison). Brief: "[quote removed: 20 words]". Chosen: each implementation's rebuilt row against the same implementation's
production row (A vs A, B vs B), 43 columns within G7 and t_ns exactly; rows after t in a rebuilt table are counted
and reported (only the row at t is tested). Builders run through their own CLIs: A `build_features36.py --cutoff-ns t
--prior recompute --root <scratch>` (D and its 20 history dates re-streamed from the truncated inputs, E.33's
stricter prior), B `build_featB36.py --dates D --cutoff-ns t --out <scratch>`. Code: lt1_truncation36.py.

TestCoder-8 (LT11 window ids and fit samples). Text: P4.1 LT11 and P4 G2. Chosen: the bars a window uses at t are the
latest bar stamped <= t - (k + 1) min (which gives X(t - k)) and every bar stamped up to t - 1 min; L1.7's volume
window the bars stamped t - 15 .. t - 1; if they carry two instrument_ids for a root the feature uses, the feature must
be 0 and its family flag 0 (a valid value of exactly 0 is accepted as invalid); the L1.3 fit is non-null only with
3 <= n_dates <= 10 and n_dates <= the trade dates before D in D's segment; a change of the _day fronts between two
trade dates must start a segment; each ZL front change and the next trade date are P1.4 exclusions. Code:
lt11_fronts36.py.

TestCoder-9 (B3 records). Stricter than E.33 (which saved mismatching label cells with both values): label
mismatches are saved and printed as locations only (label, date, i, column); feature mismatches keep both values
(features are allowed on real data). Code: compare_b3.compare_labels.

TestCoder-10 (LT12 hand semantics). P4 F10.7 and F10.9 read literally for TestCoder's own hand streams: every F_LAST
record is a book state (0.3), the states "with ts_recv in [t_c, t]" include all states sharing t_c, the state before
a batch is the last F_LAST record before its first record, D_b(p) sums over consecutive record pairs from that state
to the batch's F_LAST record, side-N T records count on both sides. Code: lt12_cases36.py (hand values and a direct
reference computation that reproduces them).
