# LabelCoder readings (Stage E.36 B1, Coder-A labels; RULES36 rule 8, INTERFACE36 section 0)

Worker: LabelCoder-OpusMax (re-spawned 2026-10-29 19:01 PDT after the first worker of this role was stopped by a usage
limit at 17:26:41 PDT). First written 2026-10-29 19:14 PDT (America/Vancouver, from `date`). The file lists every reading the
label code embodies (`# READING ...` marks and comments in reports/stage_e36_briefs/work/pipeline/lab36.py and
build_labels36.py, code sha12 04a866e75225), the inherited E.33 readings it applies or does not apply, and data notes.
Each new entry gives the protocol line, the readings considered, the choice, why it is the conservative one, and the
data it touches (counts only, RULES36 rule 4). The lead decides each before the freeze.

Binding order: protocol v1.1 (reports/stage_e34_zl_protocol_v1.1.md, sha256 4c37e4b7...; every "as E.32" rule read in
reports/stage_e32_discovery_protocol.md after the P0.4 substitutions), then RULES36, then INTERFACE36. Inherited
readings: reports/stage_e33_protocol_readings.md (sha256 da58c77f...), cited in code as `READING E33:<id>`.

Data cited below: the FH15/FH30/FH60 run on the 20 B3 dates (log reports/stage_e36_briefs/work/LabelCoder/run_b3_fh.log,
run file DERIVED/labels/04a866e75225/_runs/run_20261029T172618_327183.json) and a book-state count on the same dates
(script written 19:13 PDT and run at once; counts only): 23 bad updates and 979 two-sided crossed or locked updates in D's replay windows, 0 of
either and 0 one-sided updates with ts_recv in [08:35:00, 13:13:02] CT.

## A. New readings

### LabelCoder-1: P1.2 drops come before batching
- Text (P1.2): "Record drops (L.d), applied on load, before any feature or label"; 0.3: "[quote removed: 41 words]".
- Readings: (a) form batches from the records kept after the three P1.2 drop rules, so a dropped F_LAST record's batch
  merges into the next one and a dropped record's flags never shape an update; (b) form batches from all raw records
  and apply the drops to updates afterwards.
- Choice: (a). Code: build_labels36.build_date (data36.load_zl kept records) -> lab36.replay_mbp1; count report
  build_labels36.drop_report (dropped front records that carried F_LAST or F_MAYBE_BAD_BOOK, in total and in 08:30-13:20
  CT), saved in every _excl json.
- Why conservative: literal ("before any feature or label"); a dropped record (snapshot, bad ts_recv, bad ts_event)
  never times or prices an update; the features read the same kept records.
- Data: 20 front records dropped on the 20 dates (rule 1, F_SNAPSHOT and F_BAD_TS_RECV, one a date), all with F_LAST,
  none with F_MAYBE_BAD_BOOK, none in 08:30-13:20 CT; so no label or fill on these dates depends on the choice.

### LabelCoder-2: which mids mid_move uses (reported-only column)
- Text (protocol 0.3): "[quote removed: 37 words]" INTERFACE36 3.2:
  "[quote removed: 35 words]"
- Readings: (a) the protocol's M_ZL: the as-of update, good or bad; NaN when that update is bad, one-sided, crossed or
  locked; (b) INTERFACE36's wording: the mid of the last good update at or before the instant (bad updates skipped).
- Choice: (a). Code: lab36.mid_move.
- Why conservative: the protocol governs over INTERFACE36 (RULES36 binding order); (a) never reports a mid the protocol
  calls undefined. The column is reported only (P6.2) and never enters P8. Difference reported to the lead.
- Data: (a) and (b) differ only where the as-of update at t + L or t + L + h is bad: 0 bad updates in 08:35-13:13:02
  on the 20 dates, so no minute differs there. If Coder-B reads (b), a B3 mid_move comparison can differ only at such
  minutes.

### LabelCoder-3: when a side exists (E33:F04 as adopted for MBP-1)
- Text (0.3): "defined only when both sides exist".
- Readings: a side exists iff (a) its price is neither UNDEF_PRICE (2^63 - 1) nor INT64_MIN; (b) as (a) and its
  displayed size is > 0.
- Choice: (a), E.33's adopted F04 (FA-4 = B-MBP-BAD: "[quote removed: 20 words]"). Code: lab36.px_defined; size-0 updates are counted in book_stats.
- Why conservative: one rule for features and labels (feat33._px_defined); MBP-1 marks an empty side by UNDEF_PRICE.
- Data: 0 updates with size 0 at a defined price on the 20 dates (updates_size0_at_defined_bid/ask).

### LabelCoder-4: records after the last F_LAST record at the cut-off
- Text (0.3): "A book update is the state after a record carrying F_LAST".
- Readings: records after the last F_LAST record before the replay end (13:20:00 CT - 1 ns, E33:L16) (a) make no
  update; (b) make an update at the last record.
- Choice: (a), counted (trailing_records_without_f_last). Code: lab36.replay_mbp1.
- Why conservative: no F_LAST, no book update (literal); an unfinished batch's update would be timed at its F_LAST
  record, at or after 13:20:00, where no label, fill or fallback looks (P3.2 fallbacks need updates before 13:20:00).
- Data: 4 such records on the 20 dates; no effect.

### LabelCoder-5: not used (the first worker skipped this number; no reading carries it).

### LabelCoder-6: source of sigma_ZL(D) for TB (as E33:L22, A side)
- Text (P3.4): "b(t) = 1.0 x sigma_ZL(D) x sqrt(h)"; INTERFACE36 3.1: "The label builder and the selection read
  sigma_zl from here" (DERIVED/features/<code_sha12>/_day/<D>.json).
- Readings: (a) read sigma_zl from Coder-A's feature _day json; (b) compute sigma in the label builder.
- Choice: (a). Code: build_labels36.sigma_from_features, --features-sha; the manifest and every TB DONE marker record
  the source, and a resumed run with a different source stops. A null sigma on a non-excluded date stops the TB build
  (E33:R-B3-D5). Tests take sigma from a fixture (tests/test_build_labels36.py).
- Why conservative: one sigma for labels, features and P8's G5 terciles; no second implementation inside pipeline A.
- Data: TB on the 20 dates waits for FeatureCoder's _day files (see the return).

### LabelCoder-7: a TB trade whose entry used the P3.2 fallback
- Text (P3.2): "For a TB trade, m0 of P3.4 is M_ZM as of the entry fill update"; P3.4: "[quote removed: 35 words]".
- Readings: after an entry fallback filled at update e (ts_recv > t + L): (a) m0 = M_ZL at e, barrier candidates are the
  updates after e with ts_recv <= t + L + h, vertical t + L + h; (b) the vertical moves to e's time + h.
- Choice: (a), as E.33's frozen lab33.simulate_side (line 560). Code: lab36.simulate_side, first_barrier(hist, ent.k,
  t + L + h, b).
- Why conservative: P3.4 states the vertical in t; the hold never runs past the label's own vertical (the same bound as
  the entry window, E33:L05). Every update between t + L and e lacks the needed side or is bad, so its mid is undefined
  and P3.4 ignores it anyway: starting the candidates at e drops nothing the text admits.
- Data: no entry fallback fired on the 20 dates for FH (TB pending).

## B. Inherited E.33 readings applied (cited in code as READING E33:<id>; P0.4 substitutions: ZM -> ZL, f 0.880)
- R-B3-D2: entry_ok needs M_ZL(t) defined (both sides, bid_1 < ask_1, update not bad) on every date
  (lab36.entry_rule_fails; a crossed or locked book at t fails r5_book_at_t). INTERFACE36 3.2 words entry_ok as "the ZL
  book at t has both sides and is not bad"; the ruling adds bid_1 < ask_1 (INTERFACE36 section 0 applies it; P3.7's
  valid M_ZL(t) gives the same row set either way). Data: book_crossed_or_locked_at_t = 0 on all 20 dates.
- R-B3-D5: an undefined or non-positive sigma_ZL(D) on a non-excluded date stops the TB build
  (lab36.barrier_half_width).
- R-L10: every P3.6 row rule of a TB row checks [t, t + 2L + h] (lab36.tb_row_end, tb_row_rule_fail, label_row,
  span_violations); entry rules stay on [t, t + L + h].
- L03 (LOCKED-LITERAL): rule 5's row part removes a span with a book update, ts_recv in the closed [t, span end], that
  lacks a side or is bad; a two-sided good crossed or locked update in the span does not remove it; the state as of t is
  covered by M_ZL(t) (BookHistory.any_not_both_ok). Every update is visited, also several at one ts_recv. A crossed book
  that makes both FH nets positive trips P3.3's assertion and stops the build (lab36.label_row).
- L04 (TB-M0): M_ZL(t + L) undefined -> no TB row (tb_m0, or r5_locked_span when an invalid update is in the span); the
  entry minute stays and the simulation marks the TB entry not made (flag 32) where the fill update has no mid.
- L05 (ENTRY-WINDOW): an entry fallback update must come strictly before t + h (FH) or t + L + h (TB).
- L06 (ENTRY-FLAGS): bits 1 and 2 mark every invocation of the fallback rule (1|16, 2|4, 2|8, 32, 1|32).
- L07 (EXIT-MARK-TIME): a marked exit is timed 13:20:00 CT; a fallback exit fill must come strictly before 13:20:00.
- L08 (FILL-TIME): fill time u + L without a fallback, the fallback update's ts_recv otherwise.
- L09 (TB-TIE): the first barrier-hitting update in record order wins, also at one ts_recv.
- L10 (TB-EXACT): (S - S0) >= 2b with S = bid_1 + ask_1 integer ticks, in float64.
- L13 (BOOK-UPDATE): every F_LAST record of any action makes an update; every update is kept in record order (the ZL
  protocol 0.3 states the same in full).
- L15 (W-SUM): u_i = math.fsum(1/c_m) / n over the intervals met by more than one second; only row_ok rows of the same
  label and date enter c_m.
- L16 (REPLAY-END): the label replay keeps records with ts_recv <= 13:20:00 CT - 1 ns (build_labels36.build_date).
- L17 (GRID-R1R2): rules 1-2 are evaluated and counted; they cannot fire on G_h(D).
- L18 (LIMIT-ORDER): DayInputs stops on HL <= LL or on UNDEF_PRICE / 0 limits passed instead of None.
- L19 (MIDMOVE-EXCL): mid_move is filled on every grid minute whenever the book is replayed, excluded dates included.
- L20 (LB-6): release windows [R - 2 min, R + 30 min] and spans are closed at both ends.
- L23: limit proximity in exact integers: 100 (bid + ask) tick >= 198 HL - 2 LL, or <= 202 LL + 2 HL.
- F04 (FA-4): an MBP-1 update is bad iff a record of its batch carries F_MAYBE_BAD_BOOK; the mark is per update (also
  LabelCoder-3).

## C. Inherited E.33 readings not applied (INTERFACE36 section 0 (a) the ZL text states the rule in full, (b) absent)
- R-B3-D1 (an R record carrying F_MAYBE_BAD_BOOK keeps the book bad until the next R): (a) the ZL protocol 0.3 states
  "The mark belongs to that update only ... MBP-1 carries no clear-and-rebuild semantics", so the mark is per update.
- R-B3-D3 (F_TOB / F_MBP on MBO records mark the book bad) and L12: (b) MBO only; 0.3 makes an update bad iff a record of
  its batch carries F_MAYBE_BAD_BOOK and names no other flag. Count check (19:15 PDT): 0 of the 256,766 kept ZL records
  of 2023-06-07 carry F_TOB or F_MBP, so the reading changes nothing there.
- R-B3-D4 (records before the first R) and L14 (MBO book driver): (b); every F_LAST record makes an update (0.3).
- L01 (superseded by R-L10), L02 (superseded by R-B3-D2), L11 (= R-B3-D5), L21 (a data note; see D1), L22 (Coder-B's
  sigma; the A side is LabelCoder-6).

## D. Data notes (no reading; counts and book states only)
- D1 (as E33:L21, limit fields from the as-of definition): on 2022-10-21 every grid minute fails r5_limit (263 F15, 248
  F30, 218 F60 minutes). The ZL front ZLZ2's last definition with ts_recv <= 08:30 CT on D is stamped 19:00 CT on D-1,
  and the book mid lies above that record's high limit at every grid minute of D, so M_ZL(t) >= HL - 0.02c throughout.
  Rule 5 is applied as written (E.33's identical finding: user decision V52.2, "price-limit rule 5 is kept for
  discovery as written"). Smaller r5_limit removals on the 20 dates (F15 minutes): 2022-01-28 98, 2022-03-25 14,
  2021-08-04 6; F15 total 381 of 5,260 grid minutes, F30 355 of 4,960, F60 325 of 4,360.
- D2 (FH run, 20 dates): rows == entry_ok minutes on every date (no row-only removal); no fallback, mark or not-made
  flag on either side; r3_release removes 192 / 252 / 372 minutes (F15 / F30 / F60; 4 release dates x 48 / 63 / 93).
- D3: every bad update (23) and every crossed or locked update (979) on the 20 dates lies outside [08:35:00, 13:13:02]
  CT, so the rule 5 row part, the fallbacks and LabelCoder-2 change nothing on these dates.

## E. Notes without a value effect
- N1 exclusion counts (_excl json): rows_removed_by_rule counts each rule where it can be evaluated;
  rows_removed_first_rule attributes each removed minute to its first failing rule in the order r4, r1, r2, r3,
  r5_book_at_t, r5_limit, p37_mid_t, tb_m0, r5_locked_span. Counts only.
- N2 public functions StatsCostCoder and the search use (unchanged since 04a866e75225): BookHistory, replay_mbp1,
  DayInputs, entry_fill, exit_fill, first_barrier, simulate_side, label_row, compute_label, uniqueness_weights,
  mid_move, entry_fill_from_records (LT7 hook).
