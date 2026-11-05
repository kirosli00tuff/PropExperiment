# CodeRead_Lab (Stage E.36 B7, second pass; Fable xhigh; lead session 9, 2026-11-04)

Reader: CodeRead-Lab (Fable 5.1, xhigh), fresh context, no code written by me. Brief:
reports/stage_e36_briefs/briefs/brief_CodeRead.md. Modules (code on disk at read time, 15:05-15:30 MST machine clock):
work/pipeline/lab36.py (949 lines), build_labels36.py (407), cost36.py (495). Every line of the three files was read, in
chunks of 250-340 lines; every function is in the coverage table at the end. Standard: protocol v1.1 0.3, P1.2, P1.4, P3,
P6.4 and the E.32 text they inherit (0.3, P3.2-P3.8), INTERFACE36 2-4, RULES36, the E.33 rulings R-B3-D2, R-L10 and the
appendix entries L03, L05, L16, L17 the code cites, the E.36 rulings R-S3-E30/E32/E33. First pass read: PipelineReview.md
11-30 and "Checked and found correct" (170-187); I do not repeat its checks. Runs: the three unit test files (156 passed,
2.6 s); synthetic checks in review/code_read_scratch/Lab/edge_checks.py (no real data); one counts-only scan of the 796
OOF dates (code_read_scratch/Lab/gap_scan.py, gaps.csv; run after the 16:00 MST AiTrader window, result in SF-L1 below).
No code edited, no tree built, no compare_b3.py, no label statistic, at most 1 process at nice 10.

## Verdicts

| Module | Verdict | BLOCKING | SHOULD FIX | NOTE |
|---|---|---|---|---|
| lab36.py | GO for the freeze | 0 | 1 (SF-L1: a check and a ruling, not a code change) | 9 |
| build_labels36.py | GO for the freeze | 0 | 0 | 5 |
| cost36.py | GO for the freeze | 0 | 0 | 7 |

No formula, window bound, sign, clip or fill rule in the three files departs from the protocol text or from a ruling the
lead has recorded. What the evidence chain cannot show, and this read adds, is below: three data edges no B3 date holds
(a silent feed gap, a crossed good update at a price lookup, an empty front) and the places where a count or a stop is
missing.

## Findings: lab36.py

### SHOULD FIX

SF-L1. A silent feed gap inside the session is invisible to every rule; the frozen touch labels and trades every later
minute. lab36.py:439-460 (entry_rule_fails), 480-503 (entry_fill), 521-544 (exit_fill), 641-680 (label_row). Protocol
0.3 line 85-86 ("'As of u' is the last good-or-bad book update with ts_recv <= u"), P3.6 rule 5 (E.32 line 335: only an
update "at which the book lacks a bid or an ask or is marked bad" removes a row). Scenario: the front's records stop at
10:00 CT (capture outage, exchange halt with no record, or an early close the calendar does not list) with a good
two-sided last update. Then for every later grid minute: entry_ok, both sides "made" at the frozen ask/bid with flags 0
and net = -spread - f, the FH row kept with y = 0, the TB row kept at the vertical with y = 0; nothing in _excl counts
it (book_stats holds counts, no times). Verified synthetically (edge_checks.py S1: updates every second 08:35-10:00,
none after; F15: 178 of 263 minutes after the cut-off are entry_ok, row_ok, long_made, flags 0, y = 0, n_long = -1.88;
T15: 178 rows, span_end = t + 2L + h). The 20 B3 dates cannot hold this; the B4 streams do not plant it. Tests: none
would fail (no test has a record-free stretch longer than a horizon on a non-excluded date;
test_rule5_book_at_t_without_any_update covers the no-update-at-all case, which fails r5). The behaviour is what the
text says (a halt without a record is not "marked bad"), so a label change would be a protocol change; a count is not.
Fix: (1) before the freeze, a counts-only scan of the 796 OOF dates for the longest record-free stretch inside
08:35-13:13 CT after the P1.2 drops, recorded in the readings file (I ran it; see "SF-L1 scan result" below); (2) if
any non-excluded date has a stretch longer than 15 minutes, a lead ruling on those dates (exclude under P1.4 (ii) if
the cause is an early close the calendar missed, otherwise a declared reading); (3) optionally, for the record only,
`book_stats` gains `first_update_ns`, `last_update_ns` and `max_gap_ns` in 08:35-13:13 (counts and times, RULES36 4).

SF-L1 scan result (filled in by the lead, session 10, from gaps.csv: this reader was cut off by the usage limit at 16:28:42 MST, seconds after the scan ended and before it could write this line; the reader's own last output shows the same counts): 796 dates, 50 excluded. Non-excluded: 0 dates over 300 s, 1 over 120 s, 3 over 60 s, 60 over 30 s; longest 207.248 s on 2023-06-21 from 11:51:32 CT. No date with 0 updates; no first record over 60 s after 08:35 and no last record over 60 s before 13:13. Excluded: 3 over 1,800 s, each 4,079.7 s from 12:05 (the half days). SF-L1's 15-minute trigger is not met. Ruling R-S9-10.

### NOTE

N-L1. A crossed good update at a price lookup keeps the row unless the P3.3 assertion fires. lab36.py:226-235
(any_not_both_ok), 649-659 (label_row FH), 673-680 (TB). E33:L03 LOCKED-LITERAL (ruled): a two-sided good update with
bid_1 >= ask_1 inside the span does not remove the row. The P3.3 stop (line 656-657) fires only when the two spreads sum
below -2f = -1.76 ticks; a milder cross keeps the row with a label driven by the crossed state (verified: S3, crossed by
2 ticks at t + h + L, no error, N_long > 0 from the cross). R-B3-D2 forbids a crossed book at t only. On CME MBP-1 a
crossed update after F_LAST should not occur (0 on the 20 dates, L03); the per-date `book_stats.updates_crossed_or_
locked_good` already bounds it, so the lead can verify post hoc, with no code change, that its sum over the 796 _excl
files is 0. Tests: test_fh_both_positive_is_asserted covers the stop; none covers the kept-row case.

N-L2. An empty front history on a non-excluded date builds 0 rows without a stop. lab36.py:756-815 (compute_label)
and build_labels36.py:193-250 (build_date). Verified (S4): entry_ok 0, rows 0, rows_removed_first_rule.r5_book_at_t =
263, no error; build_date prints `updates=0` and goes on. A wrong front id or an empty day file would therefore pass
as "a date with no rows". Fix: build_date raises LabelError when `hist.n == 0` (or `stats["front_records"] == 0`) on a
date that is not excluded. Tests: test_rule5_book_at_t_without_any_update asserts the current function-level behaviour.

N-L3. P3.7 interval count differs by kind at the vertical: an FH15 span covers 15 one-minute intervals, a TB15 row at
the vertical (span [t, t + 2L + h]) covers 16 (the (t + h) interval is met by 2 s > 1 s), a TB row with tau = t + L + 1 s
covers 1 (verified on a minute-aligned t; my first run gave 16/16 only because my synthetic t was not a minute mark).
lab36.py:690-698, 701-715. This is the literal P3.7 ("the realised span [t, tau + L]", "> 1 s"); both implementations
agree (B3 0 cells) because both read the same text. Recorded for the lead's awareness; no change proposed.

N-L4. Ties at t + L: several updates at ts_recv == t + L with the last one bad fire the entry fallback (flags 1) even
though an earlier update at the same instant was good (verified S2b: filled at the next good update, 5 s later).
lab36.py:491-500. Correct under 0.3's "as of u" (the last update) and R-L11's logic; no entry fallback fired on the 20
dates (L05), so this path is untested on real data. Tests: test_replay_keeps_every_update_at_one_ts_recv_in_record_order
and test_bad_update_triggers_the_fallback_even_with_both_sides_shown would catch a wrong order.

N-L5. `"lt2_span_violations": 0` (lab36.py:856) is a literal, not the measured count. compute_label raises at 811-813
whenever span_violations > 0, so the written value is always right, but a reader may take the key for a measurement.
Fix: pass `violations` through, or drop the key.

N-L6. Dead-on-purpose branches: r1_open, r2_close (446-447) and the TB row rules r2/r3 (629-638) cannot fire on the
grid (L17: t >= 08:35, t + 2L + h <= 13:12:02); check_grid (build_labels36.py:133-138) guards the grid against cal36.
Fine; the counts show 0 by construction.

N-L7. exit_fill's `hist.t[j] < day.session_end_ns` (535) is always true when the history is truncated at 13:20 - 1 ns
(build_labels36 cutoff, L16), so the limit/last-touch marks are reached only with no later valid update at all; the
check is load-bearing for callers that replay without end_ns (LT7's entry_fill_from_records with its own cutoff; the
unit tests' hand tapes). Keep it.

N-L8. A dropped F_LAST record (P1.2 rules 1-2) merges its batch into the next kept F_LAST's (LabelCoder-1): the next
snapshot is the cumulative state, so the as-of book is right; a bad flag in the merged part marks the later update bad
(conservative); the dropped record's own snapshot never becomes an update. Counted per date by drop_report
(of_which_f_last_in_0830_1320). Tests: test_dropped_f_last_record_merges_its_batch_into_the_next.

N-L9. The fallback walker is correct on its edges. _next_true/_prev_true (238-250): checked by hand on
mask = [F,T,F,F,T] (next = [1,1,4,4,4,n], prev = [-1,1,1,1,4]); n = 0 gives next = [0], prev = []. entry_fill (497):
`nxt[k + 1]` with k = asof(u) in [-1, n-1] indexes the n+1 slots; k = -1 cannot reach entry_fill (entry_ok needs
mid_ok at asof(t)); exit_fill (541) guards `prv[k]` with k >= 0; first_barrier with k0 = n - 1 returns (-1, 0).
Negative-index aliasing (`ok[-1]`) is prevented by the `k >= 0 and` short-circuit at 493 and 532.

## Findings: build_labels36.py

N-B1. drop_report (141-160) re-loads the raw day (load_zl_raw) after load_zl already read it (build_date 201, 206):
double I/O per date, counts only, no effect on values.

N-B2. Resume semantics (182-190, 169-179): parquet, _excl then DONE are written atomically in that order; a parquet
without DONE is rebuilt, a DONE whose code_sha12 or sigma_source differs stops with RuntimeError. Correct. Tests:
test_main_end_to_end_resumable_with_manifest, test_main_refuses_a_different_sigma_source_for_done_tb_labels.

N-B3. sigma (357-359, 109-115) is read for excluded dates too; on an excluded date a null sigma is harmless (b not
computed, 774); on a non-excluded date null stops the worker (R-B3-D5). The sigma VALUE used is written to _excl
(`sigma_zl`, lab36 841), so provenance survives even though the DONE marker records only the source path. Tests:
test_main_tb_needs_sigma_and_stops_on_null_sigma.

N-B4. code_identity (84-92) hashes the eight code files and not the release calendars, the Z4 definitions or the
data/ harness modules (the manifest says so, 313-314); cal36 asserts the calendars' sha256 and counts (P3.6 rule 3).
Fine.

N-B5. `order_log` in a date's _excl (227) snapshots data36.ORDER_LOG, a per-process global that accumulates across
the dates one pool worker handled, so a date's entry can list other dates' feeds. A reporting quirk, counts only.

(N-L2's stop belongs in build_date as well.)

## Findings: cost36.py

N-C1. No TB m0 rule in cost36. market_round_trip (279-295) applies the P3.2 fallback and NOT_MADE (1|16) but never
P3.2's "if M is undefined at the entry fill update, the entry is not made" (lab36 flag 32). This is right only under
E33:K07 (variants differ in execution alone; the exit decision tau is the selection variant's), which the docstring
cites: a variant never re-decides a barrier, so m0 is not needed. The lead should confirm the P6.4 runner (not in my
scope) never re-simulates a TB barrier through cost36 at L = 0.3 s. Tests:
test_tb_entry_deadline_bounds_the_fallback_not_the_exit_decision covers the deadline, not m0.

N-C2. limit_px orientation is the caller's (254-267, 279-281): nothing checks that limit_px[LONG] is the low limit and
limit_px[SHORT] the high one (lab36 derives both from DayInputs, 537-540). A caller passing them swapped marks every
blocked exit at the wrong limit silently. Fix: a helper `limit_px_of(hl, ll)` or an assertion
`limit_px[SHORT] > limit_px[LONG]` in _exit. Tests: test_market_exit_fallback_limit_mark_and_last_touch builds the
mapping by hand, so it would not catch a swapped caller.

N-C3. (ii-b) conversion bound (444-447, StatsCostCoder-2): the converted market entry's fallback is bounded by
exit_decision even for a TB signal whose `market` comparison uses entry_deadline = t + L + h. For TB the selection
variant's exit decision tau <= t + L + h, so the conversion's bound is the tighter one (conservative); declared.
Tests: test_iib_conversion_fallback_must_fill_before_the_exit_decision.

N-C4. trades_from_mbp1 (319-363): batch index = cumsum(F_LAST) - F_LAST, complete = batch < n_batches, bad batch by
logical_or.at: all correct; prints in a bad or unfinished batch never fill and undefined prices drop, each counted
(StatsCostCoder-1). `action` and `side` are u1 in the split store (data36.py:94-95), so the int64 comparisons against
ord codes are right; Trades.of would raise on a bytes dtype (int(b'A')), which cannot come from the store.

N-C5. through_fill (372-385): window (start, end] by searchsorted right/right; "strictly through" = px < limit for a
buy, > for a sell; side-N excluded; a print at exactly t + L excluded (K02); ties at one ts_recv go to the first in
record order. Correct.

N-C6. Touch.from_history (177-180): bad = ~good; side_ok = not bad and px != NO_PX = lab36's bid_ok/ask_ok; mid_ok
adds bid < ask. The same book as the labels (P3.2). A limit order "placed" at a locked or crossed own-side touch
(side_ok true, mid_ok false at t + L) rests at that price; P6.4 and K06 do not forbid it; the selection entry required
mid_ok at t only (R-B3-D2). Rare; recorded. Tests: test_touch_from_lab36_replay_is_the_same_book,
test_limit_not_placed_without_own_touch_or_on_a_bad_update.

N-C7. limit_summary (470-486): mean_net_iib averages the finite net_iib values, so a conversion not made (NaN) leaves
the mean without its own count; n_signals - n_iib recovers it. Minor.

## Edge cases, per function (brief item 3)

| Edge | What the code does |
|---|---|
| Short session / early close | Nothing in lab36 knows the session length; P1.4 (ii) must exclude the date (cal36.excluded: 2021-11-26, 2022-11-25, 2023-11-24 are excluded as cme_holiday_or_early_close; 4 such dates in 816). An early close the calendar misses behaves as SF-L1. |
| Closed minutes, halt, feed gap | SF-L1: the frozen touch is "as of" every later instant; no rule, flag or count. |
| First dates of the store | Labels only on OOF dates (resolve_dates refuses others); the first batch of a day starts at the day's first kept record (D-1 16:00 CT), hours before 08:35. |
| Look-backs across dates or segments | None in these modules (sigma comes from the feature _day json; the book is one date's). |
| Empty batches / unfinished batch | Records after the last F_LAST make no update, counted (trailing_records_without_f_last); a batch with no bid/ask change still makes an update (one per F_LAST). |
| Ties at one ts_recv | All updates kept in record order; "as of" = the last; first_barrier by index (L09); N-L4. |
| NaN / zero denominators | None: nets are integer differences minus f; weights divide by c_m >= 1 and len(s) >= 1 (raises if a span meets no interval, impossible for h >= 15); barrier_half_width refuses sigma <= 0, NaN, None. |
| A side going empty | Entry: fallback to the first later update with that side, else not made (1|16); exit: fallback, else limit mark (ll long / hl short), else last valid touch, else LabelError. Row: removed (r5_locked_span) if the empty update lies in the span. |
| Bad update | Treated as a missing book for fills and rows (bid_ok/ask_ok require good); M undefined (mid_move NaN, r5_book_at_t at t, tb_m0 at t + L). |
| Crossed or locked good update | Entry refused at t (R-B3-D2); allowed inside a span (L03, N-L1); ignored by the barrier (mid_ok false). |
| Contract roll | The history holds one front (cal36.zl_front(D)); other instruments counted and ignored; roll dates excluded by P1.4 (i). |
| Empty history | N-L2: 0 rows, no stop. |
| Limits None / malformed | Rule 5 limit part skipped and counted (limits_none); UNDEF/0 or hl <= ll stop in DayInputs (L18). |
| Prices off-tick | _to_ticks / limit_ticks / trades_from_mbp1 raise. |

## Look-ahead (brief item 2)

ts_event is never read in the three modules (grep: only build_labels36.drop_report through data36.drop_masks, for a
count). Every lookup is searchsorted on ts_recv with side="right" - 1 (as of) or side="left" (first from). The only
future-conditioned decisions are the ones P3.2 prescribes for the simulation (an entry not made when no valid update
precedes the planned exit; the TB tau). The row label is forward-looking by definition. At equal timestamps the last
record is the state (0.3) and earlier same-instant records are inside the span for the row rule (N-L4).

## Tests (brief item 5)

For each finding the test that would fail on wrong code is named in the finding; the gaps: SF-L1 (none), N-L1's
kept-row case (none), N-L2 (none; the existing test asserts the no-stop behaviour), N-C2 (none for a swapped caller).
The 156 tests of test_lab36.py, test_cost36.py and test_build_labels36.py passed in my run (2.64 s).

## Coverage table

lab36.py (every function read):

| Function | Lines | Read |
|---|---|---|
| module constants, LABELS, flags, COLUMNS, DTYPES loop | 1-134 | yes |
| LabelError | 137-138 | yes |
| BookHistory (fields) | 142-165 | yes |
| BookHistory.of | 167-207 | yes |
| BookHistory.n | 209-211 | yes |
| BookHistory.asof | 213-215 | yes |
| BookHistory.first_from | 217-219 | yes |
| BookHistory.mid_defined_at | 221-224 | yes |
| BookHistory.any_not_both_ok | 226-235 | yes |
| _next_true | 238-243 | yes |
| _prev_true | 246-250 | yes |
| px_defined | 253-258 | yes |
| _to_ticks | 261-268 | yes |
| _field | 271-272 | yes |
| replay_mbp1 | 275-327 | yes |
| _replay_stats | 330-364 | yes |
| DayInputs, __post_init__ | 368-401 | yes |
| _minutes | 404-405 | yes |
| grid | 408-410 | yes |
| limit_ticks | 413-420 | yes |
| release_hit | 424-427 | yes |
| near_limit | 430-436 | yes |
| entry_rule_fails | 439-460 | yes |
| EntryFill | 464-470 | yes |
| planned_exit_ns | 473-477 | yes |
| entry_fill | 480-503 | yes |
| entry_fill_from_records | 506-511 | yes |
| ExitFill | 514-518 | yes |
| exit_fill | 521-544 | yes |
| barrier_half_width | 547-552 | yes |
| first_barrier | 555-576 | yes |
| SideOutcome | 579-585 | yes |
| simulate_side | 588-606 | yes |
| RowLabel | 610-617 | yes |
| _row_removed | 620-621 | yes |
| tb_row_end | 624-626 | yes |
| tb_row_rule_fail | 629-638 | yes |
| label_row | 641-680 | yes |
| _check_both | 683-686 | yes |
| interval_set | 690-698 | yes |
| uniqueness_weights | 701-715 | yes |
| mid_move | 718-728 | yes |
| empty_table | 732-753 | yes |
| compute_label | 756-815 | yes |
| _exclusion_report | 818-860 | yes |
| span_violations | 863-896 | yes |
| flag_counts | 899-902 | yes |
| check_invariants | 905-927 | yes |
| _check_side | 930-949 | yes |

build_labels36.py (every function read):

| Function | Lines | Read |
|---|---|---|
| module constants, CODE_FILES, imports order | 1-73 | yes |
| file_sha256 | 76-81 | yes |
| code_identity | 84-92 | yes |
| available_mb | 95-100 | yes |
| lower_priority | 103-106 | yes |
| sigma_from_features | 109-115 | yes |
| day_inputs | 118-130 | yes |
| check_grid | 133-138 | yes |
| drop_report | 141-160 | yes |
| _atomic_write_bytes | 163-166 | yes |
| write_outputs | 169-179 | yes |
| is_done | 182-190 | yes |
| build_date | 193-250 | yes |
| parse_args | 253-267 | yes |
| resolve_dates | 270-281 | yes |
| _sigma_source | 284-294 | yes |
| _manifest | 297-325 | yes |
| main | 328-390 | yes |
| _report | 393-403 | yes |
| __main__ | 406-407 | yes |

cost36.py (every function read):

| Function | Lines | Read |
|---|---|---|
| module constants, flags, fee constants | 1-79 | yes |
| FirmFee, per_fill_ticks | 83-102 | yes |
| _a3_pair | 105-110 | yes |
| load_topstep_fee | 113-127 | yes |
| fee_report | 130-144 | yes |
| g2_usd_check | 147-149 | yes |
| Touch.of | 164-174 | yes |
| Touch.from_history | 176-180 | yes |
| Touch.asof | 182-183 | yes |
| Touch.side_ok | 185-186 | yes |
| Touch.mid_ok | 188-191 | yes |
| Touch.mid | 193-195 | yes |
| Fill | 198-202 | yes |
| _side_px | 205-206 | yes |
| market_fill | 209-223 | yes |
| _last_valid_touch | 226-233 | yes |
| RoundTrip, NOT_MADE | 236-251 | yes |
| _exit | 254-271 | yes |
| _net | 274-276 | yes |
| market_round_trip | 279-295 | yes |
| Trades.of | 299-316 | yes |
| trades_from_mbp1 | 319-363 | yes |
| limit_cancel_decision | 366-369 | yes |
| through_fill | 372-385 | yes |
| LimitOutcome, net_iib | 388-407 | yes |
| limit_entry_through | 410-449 | yes |
| entry_leg_net | 453-459 | yes |
| exit_leg_net | 462-466 | yes |
| limit_summary | 470-486 | yes |
| _check_side | 489-491 | yes |
| __main__ | 494-495 | yes |

Functions not read: none.

## Scratch

review/code_read_scratch/Lab/edge_checks.py (synthetic; its S6 line used an unaligned t and is superseded by the
aligned re-run quoted in N-L3), gap_scan.py and gaps.csv (counts and times only).
