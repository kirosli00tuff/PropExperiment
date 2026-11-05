# FD2Trace report: every differing cell of A vs B on the full trees

Worker FD2Trace-OpusXHigh, 2026-11-04, MST per `date` (start 15:12:43). A = features/b6c0249d60c7, B = implB/features/d9190daf0083.
No code, protocol reading or tree was changed. No ruling is made here. Scripts and full outputs: `work/FD2Trace_scratch/`.

## 1. Result

All 2,588 cells fall under three causes. None is left over.

| cause | what differs | rows | cells | verdict |
|---|---|---|---|---|
| K1 | L1.4's lagged term at 08:35 on an FD2 axis: A tests segment continuity at t - 5 min, B at the row | i=0, 8 dates | 13 (L1_4 8, C_11 5) | open reading |
| K2 | O(t) at the closed minute 12:06: A reads the 12:05 mark, B the wall as-of state | i=211, 3 dates | 25 | A departs on every reading with text; open between B's value and invalid (both depart) |
| K3 | staleness at the closed minutes 12:07-12:57: A tests at the 12:05 mark (fresh), B at wall t (stale) | i=212..262, 3 dates | 2,550 | A departs |

Cells per date (s5_out.txt; the totals reproduce FullCompare's per-date table with G7's rule):

| date | K1 | K2 | K3 | total |
|---|---|---|---|---|
| 2021-07-06 | 2 | 0 | 0 | 2 |
| 2021-11-26 | 2 | 9 | 969 | 980 |
| 2022-07-05 | 1 | 0 | 0 | 1 |
| 2022-11-25 | 1 | 6 | 663 | 670 |
| 2023-07-05 | 2 | 0 | 0 | 2 |
| 2023-11-24 | 2 | 10 | 918 | 930 |
| 2023-12-26 | 1 | 0 | 0 | 1 |
| 2024-01-02 | 2 | 0 | 0 | 2 |
| total | 13 | 25 | 2,550 | 2,588 |

Cells per column:

| cause | C_11 | C_12 | L1_1 | L1_2 | L1_3 | L1_4 | L1_5 | L1_6 | L1_7 | L1_8 | L2_1-3 each | L2_4 | L2_5-6 each | L2_7-9 each |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K1 | 5 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| K2 | 0 | 0 | 3 | 3 | 1 | 3 | 3 | 3 | 0 | 3 | 0 | 0 | 0 | 2 |
| K3 | 102 | 102 | 153 | 153 | 102 | 153 | 153 | 153 | 153 | 153 | 153 | 102 | 153 | 102 |

No row of these dates can enter training or a decision: row_ok and entry_ok are 0 on all of them (section 6). No fix reaches a cell outside the 8 dates (section 5).
One side consequence is not an A-vs-B difference and comes to the lead separately: the same closed-time book state sits in sigma_ZL and the L1.3 fit on both sides (section 7).

## 2. Why the pattern has this shape

- All 8 dates have no overnight session (scheduled late opens), so their axis starts with the previous trade date's day session (R-B3-FD2). All 8 show K1 at i=0.
- The 3 half days are the only feature dates with closed decision minutes: 52 rows each, 12:06-12:57 (`marks[map_pos] != wall`, counted on all 796 dates, s5_out.txt). The 5 other dates run to 13:20. So 53 rows = i=0 (K1) + i=211 (K2) + 51 rows i=212..262 (K3); 1 row on the 5 others.
- The half days being FD2 dates is a coincidence of the calendar. K2 and K3 come from the early close and have nothing to do with the FD2 axis. The only other early close, 2020-12-24, has an overnight session (it is not an FD2-axis date, though B3_agreement.md:448 and FullCompare list it with them) and lies before the feature trees.

Columns at 0 on some dates (brief line 12), each checked:

- [removed], C_11, C_12, L1_3, L2_7-L2_9: `_day` l13 is null on both sides. D's segment 33 began on the previous date (segments of D-5..D: 31, 31, 32, 32, 33, 33), so fewer than 3 fit dates (v1.1:405). L1.3 and gR_k are invalid on every row, flags 0, on both. The same null explains why C_11 has no K1 cell on [removed], [removed] and [removed].
- [removed], L2_4: M at mark 12:05 equals M at mark 12:00 ([market data removed] both), so A's rM_5 is exactly 0 and equals B's invalid 0.
- [removed], L1_3 has 51 cells, not 52: at i=211 both sides clip to -5.
- L1_7 and L2_1-L2_6 have no K2 cell: they do not use O, and at 12:06 the 12:04 bar is not stale, so both sides agree.

The brief's line 14 and step 2 say no F09 column differs. L1_* and L2_* are F09 (v1.1:401-416) and they are the columns that differ. I read it as "no F10 column, and no C column but the flags C_11, C_12". F10 and those C columns do not differ for these reasons:

- F10 windows and C.5 run on the mapped mark on both sides, so a closed row uses the 12:05 window on both (E33:F31; B3_agreement.md:443-445). They read no bar and no segment test.
- F10.7, C.3 and C.4 are invalid at a closed wall minute on both (R-S5-A4). C.1, C.2, C.9 use the wall index on both (E33:F32). C.6, C.7, C.8, C.10, C.15 are day-level. C.13 follows F10.
- `_day`: 0 of 4,896 keys differ. The half days' non-F09 columns were rechecked: none differs (s5_out.txt).

## 3. The causes

### K1: 13 cells, L1.4 at i=0 and its flag

First differing quantity: the validity of zC30(t - 5 min) at 08:35. Every price input is equal on both sides.

- A: `feat36.py:1420` calls `d.zc(p - 5, 30)`, whose `win_ok(p - 35, p - 5)` at `:1281` tests `seg_cont[b]` with b = p - 5, the junction mark (previous date 13:20). `seg_cont` (`:1054-1073`) needs a bar of D's at that mark, and `seen[:n_prev] = False` means there is none. Invalid, so L1_4 = 0, C_11 = 0.
- B: `featB36.py:242-245` tests the lattice samples with `seg_ok` by the sample's trade date (`:192`). Previous date and D are in one segment. Valid.
- At the row's own t, A's continuity holds: bars of all 3 roots stamped 08:30-08:34 are usable. i=0 is the only row on each date where it holds at t and fails at t - 5 (s5_out.txt, A's rule recomputed from pass-1 slots). From i=1 the lagged mark is on D with the 08:30 bar usable.
- L2_1's change from t - 5 is valid on both: `win_ok(p - 5, p)` tests continuity at p. Only L1.4 has a second window end.
- F10 and every other F09 feature have no lagged term, so nothing else moves.

Text:

- v1.1:407 "dzC5 = zC30(t) - zC30(t - 5 min) | 35 min".
- G2 v1.1:362-366 invalidates only "a window or fit sample that would cross a segment boundary or a front change"; these windows cross none.
- R-S3-FC19 (readings:263-265) "[quote removed: 27 words]", reason "no real-data value changes (every root trades on D before 08:35)".
- FeatureCoder-19's own note (FeatureCoder_readings.md:214-217) says "no B3 target is an FD2 date". No reading names L1.4's lagged term (grep of the readings files).

Open readings, computed under each (section 4):

- (a) t in FC19 is the row's decision time. Rests on v1.1:407's single 35-minute look-back, G2, FC19's "at t" and its "no real-data value changes". Value: B's, hand equal to 11 digits on all 8 dates.
- (b) zC30(t - 5 min) is L1.1 as known at t - 5, so FC19 applies at that instant. Rests on L1.4 being written as a difference of L1.1 values. Value: invalid, 0, A's.
- More conservative under rule 8: (b), it computes nothing. The (a) evidence: at t no bar after t is read, and the boundary is ruled out by evidence available at t; (b)'s result contradicts FC19's stated "no real-data value changes" on 8 rows. The lead rules.

### K3: 2,550 cells, 51 rows on each half day

First differing quantity: the staleness of ZS and ZM at t.

- A: `feat36.py:1475` sets p = map_pos[i] (12:05) with the comment "a closed t maps back; ruling R-B3-FD1", and `_f09c`, `_f09p` (`:1478-1479`) get only p. Every F09 input and test reads that mark: `c_ok`, `raw2`, `zs`, `zm` (`:1310-1313`, `:1323-1325`, `:1368-1370`), `bstale[p]` for L1.7 (`:1337`). Result: A's rows 211..262 equal row 210 on every F09 column and both flags (checked on all 3 dates). All F09 valid, flags 1.
- B: `dayB36.py:230` `at_wall(g)`, `barsB36.py:51-66` stale when the bar is stamped before t - 2 min. `featB36.py:195-198` takes s_ok_t, m_ok_t from that. At t >= 12:07 both are false, so every F09 feature is 0 and the flags are 0 (rows 212..262 all 0, checked).
- Raw: on all 3 half days the last bars of ZS, ZM and ZL are stamped 12:04. No bar is stamped at or after 12:05 up to +80 min (s4_out.txt).

Text. All 17 F09 features use S or M (L1.7 through V_ZS and V_ZM).

- v1.1:94 "[quote removed: 20 words]"
- G3 v1.1:370-371 "[quote removed: 19 words]"
- R-S3-E02 (readings:192-197): staleness "with the wall clock"; "the open-time axis maps windows, not stamps"; "the wall clock never admits a close 47 wall minutes old". A admits a close 53 wall minutes old at 12:57.
- E33:F30 (e33 readings:654) gives "a closed t maps to the last open mark" for windows. E33:F31 (:662-672) separates it: "only windows and their sample points use the mapped mark". R-B3-FD1/FD2 itself (:64-69) does not say a closed t is evaluated at the halt.
- R-S3-E17 and R-S5-A4 name C.3, C.4 and F10.7, which is why A's fix stopped there, but their stated principle is F31's.
- A's own L1.7 docstring (`feat36.py:1331`) says "stale at t".

Verdict: A departs. No reading I can find keeps a non-stale root at these t. R1 and R3 below both give 0, B's value.

### K2: 25 cells, i=211 (12:06) on the 3 half days

First differing quantity: O(t). S(t), M(t) and all samples are equal: at 12:06 the 12:04 bar is t - 2 min, not stale, and both sides use it.

- A: `raw2[p]`, the state at the 12:05 mark (`feat36.py:1299-1303`, `:1312`, `:1323`, `:1370`).
- B: `m_mid2[i]`, the state as of wall 12:06 (`dayB36.py:218`, `featB36.py:195`).
- Raw: on each half day exactly one ZL update falls in (12:05:00, 13:05:00], with no T record: action C, side N, F_LAST, a fraction of a second after the halt. It leaves a wide book. So every wall minute from 12:06 on reads this state:

| date | offset after 12:05:00 | mid before -> after, cents/lb | move, ticks | spread after, ticks |
|---|---|---|---|---|
| [rows removed] |

Text and readings:

- R1, B's: O(t) as of wall t. v1.1:85 "'As of u' is the last good-or-bad book update with ts_recv <= u"; v1.1:392 "O(u) is the ZL mid M_ZL(u)"; E33:F31 "as of the wall minute"; R-S3-E17 first clause. This is the protocol's literal text: the state is good, two-sided, bid < ask.
- R2, A's: O at the mapped mark. No line supports it. R-S3-E17 forbids it in general terms ("never a copied halt-time state"), though the ruling's title names C.3, C.4 and F10.7 only.
- R3: O undefined at a closed wall minute, by extending R-S5-A4 (readings:309-315: "a closed-time update is a skipped-time state, and FD3a keeps such states out"). That ruling says "these values", C.3, C.4, F10.7; it does not name O. Both sides would depart. FixCoderA-4's "computes nothing from closed time" makes it the more conservative.

The more conservative reading under rule 8 is R3; the literal protocol line is R1, and the protocol binds first. The lead rules between R1 and R3. R3 changes 30 cells on each side at i=211: the 25, plus L1_3 on [removed] (both -5), plus C_11 and C_12 on [removed] and [removed].

## 4. Hand values

Script `FD2Trace_scratch/s4_hand.py`: raw records through `data36.load_zl` and `load_bars_raw` (guard36 on every read), no feature code from either side. Own axis, as-of states, rule B, statistics. Sigma and the L1.3 coefficients are taken from `_day` for L1_3, L2_1, L2_4, L2_7 (0 of 4,896 keys differ); they were not recomputed. All cells: s4_hand.tsv.

| cause | date, row | column | reading | hand | A | B |
|---|---|---|---|---|---|---|
| [rows removed] |

K1 (a) equals B on all 8 dates. R1 equals B and R2 equals A on every K2 and K3 cell computed. Control: at i=210 (12:05:00) hand, A and B agree (L1_1 on all 3 dates).
C_11 under (a) is judged from the fit being non-null plus L1_1-L1_3, L1_5-L1_8 being equal on both sides at i=0; those were not all hand-computed.

## 5. Blast radius (file:line, no patch)

| cause, reading | code it needs | cells changed | outside the 8 dates |
|---|---|---|---|
| K1 (a): fix A | `feat36.py:1420` with `:1293-1297`, `:1281`: the lagged term tests continuity at the row's p | 13 in A | 0: `a < n_prev` needs an FD2 axis (8 feature dates), and i=0 is the only row (s5_out.txt) |
| K1 (b): fix B | `featB36.py:242-245`: a test that D's bars were usable at t - 5; B has no such test today (`:192` is by date) | 13 in B | 0 |
| K3: fix A | `feat36.py:1475-1479` (pass i to `_f09c`, `_f09p`) and `:1337`, using pass-1's wall fields `zs_wbok`, `zm_wbok` at i | 2,550 in A | 0: closed decision minutes exist only on these 3 of 796 dates |
| K2 R1: fix A | same place, `zl_wraw2`, `zl_wok` at i, on closed rows only (`wall_is_open`, `:1380`) | 25 in A | 0 |
| K2 R3: fix both | A: same place. B: `featB36.py:196`, AND `raw["m_open"]` into `o_ok_t` (as `:165` does for C.3, C.4) | 30 in each | 0 at row level; section 7 if the principle is carried to sigma and the fit |

Notes:

- The A fixes are in pass 2; the wall fields already exist in `_p1`. Any code change alters the tree's code hash, so a rebuild and a rerun of the comparison are the lead's call.
- Tests touching these paths: `tests/test_feat36.py:114` (axis mapping, stays), `:572-589` (`seg_cont` itself is false at previous-date marks; K1 (a) changes the caller, not `seg_cont`), `tests/test_feat36_rs3.py:243` (C.3, C.4, F10.7 only), `implB/tests/test_featB36_lateopen.py:55` (L1_1 valid at 08:35). None pins F09 at a closed minute or L1_4 at 08:35 on an FD2 axis, so neither behaviour is tested on either side. This comes from grep and line ranges, not from running the tests.

## 6. Flags on the 164 rows (A's label tree 04a866e75225; columns i, entry_ok, row_ok only)

Rows of the 164 present per label (a label's rows stop at 277 - h; s5_flags.tsv):

| date | F15 | F30 | F60 | T15 | T30 |
|---|---|---|---|---|---|
| 2021-07-06 | 1 | 1 | 1 | 1 | 1 |
| 2021-11-26 | 53 | 38 | 8 | 53 | 38 |
| 2022-07-05 | 1 | 1 | 1 | 1 | 1 |
| 2022-11-25 | 53 | 38 | 8 | 53 | 38 |
| 2023-07-05 | 1 | 1 | 1 | 1 | 1 |
| 2023-11-24 | 53 | 38 | 8 | 53 | 38 |
| 2023-12-26 | 1 | 1 | 1 | 1 | 1 |
| 2024-01-02 | 1 | 1 | 1 | 1 | 1 |

row_ok true: 0 on every date and label. entry_ok true: 0 on every date and label. Also 0 over all rows of each of the 8 dates, in all 5 labels.

Reason: P1.4 (ii), v1.1:181-183 "[quote removed: 16 words]". Paths checked:

- training rows `search36.py:375-376`, inner block `:515`; the logit scaler is fitted on those training rows (`:501-502`, `Xtr`);
- reported items `:734`; entries `:636`.
- Later dates do not read these rows: pass 2 reads `_p1` (A) or `dayraw` (B); neither builder reads a feature parquet.

So the 2,588 cells change no search row, no trade and no reference. What they touch is the A-vs-B agreement and the stored trees.

## 7. Side consequence for the lead (not a cause of any cell)

The closed-time state of K2 also sits in quantities both sides compute the same way, so no comparison can show it. Reading R3 raises the question; R1 leaves them as they are. No ruling found (grep of the readings for sigma with closed, halt, early or wall returns nothing).

- E33:F31 said these minutes "leave sigma and Dbar" because the post-halt state was invalid on ZM's book. On ZL that premise fails (FixCoderA-4, FeatureCoder_readings.md:326-330).
- sigma_ZL: on each of the 4 early-close dates, 68 wall minutes 12:06-13:13 have valid mids (the single closed-time state), so 278 intervals enter the pool, not 210. One carries the jump (7, +12, +39, -1.5 ticks); 67 are zero changes.
- It enters 78 dates' sigma_ZL (18, 20, 20, 20). Recomputed without those intervals, sigma_ZL rises by 0.14% to 0.62% (ratio 1.0014-1.0062; my baseline recompute equals `_day` exactly; s6_out.txt).
- Consumers of sigma_ZL: C.6 on all rows, L2.7-L2.9, and the TB barrier (`lab36.py:547-552`).
- L1.3 fit: the 12:06 sample of an early-close date enters the 10-date fit of the next dates in its segment: 38 dates (10, 9, 10, 9). Coefficients without it were not recomputed.

## 8. Not settled, and limits

- K1 (a) against (b), and K2 R1 against R3: the lead rules. Each is computed above.
- Whether R3, if chosen, carries to sigma_ZL and the L1.3 fit: no text says; not ruled here.
- By hand: 8 K1 L1_4 cells and K2/K3 on L1_1, L1_3, L1_4, L1_5, L1_7, L2_1, L2_4, L2_7. L1_2, L1_6, L1_8, L2_8, L2_9 at i=211 were not hand-computed; they are the same O(t) substitution.
- The 164 rows' flags were read from A's label tree only, as the brief says.
- Test claims come from grep and line ranges; no test was run. F10's non-difference rests on the 0-cell comparison and code reading, not on a hand value.
- Brief line 14's "no F09 column" is read as in section 2.
- `data.holdout status`: unlocks_logged 0.

Scratch files, all under `work/FD2Trace_scratch/`:

- s1_diff.py, s1_diff.tsv, s1_summary.json, s1_out.txt: the 2,588 cells.
- s2_sessions.py: irregular sessions.
- s3_trace.py, s3_trace.txt: first differing quantities.
- s4_hand.py, s4_hand.tsv, s4_out.txt: hand values and raw facts.
- s5_classify.py, s5_cells_by_cause.tsv, s5_flags.tsv, s5_out.txt: classification, reach, flags.
- s6_shared.py, s6_out.txt: section 7.
- s7_extra.py: R3 counts, l13 nulls, L2_4.

No readings file was written: this task makes no implementation choice.
