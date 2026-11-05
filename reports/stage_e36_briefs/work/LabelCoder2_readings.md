# LabelCoder2 readings (Stage E.36 B2, Coder-B labels, implementation B)

Written 2026-10-29 by the continuation worker (LabelCoder2-OpusMax, re-spawned after the first
worker was stopped at 17:26:41 PDT by a usage limit). It lists every reading embodied in the
code, the first worker's and mine. Code: reports/stage_e36_briefs/work/implB/labB36.py,
labB36_book.py, labB36_cal.py, lt2_labB36.py, build_labB36.py (label code_sha12 2f79e9945403).

Format (RULES36 rule 8): the protocol line, the readings considered, the choice, and why it is
the conservative one. Code marks: `# READING LabelCoder2-<n>` for new readings and
`# READING E33:<id>` for E.33 rulings inherited under INTERFACE36 section 0. The lead decides
each new reading before the freeze. "20 dates" means the 20 B3 dates of b3_dates.json; the
effects quoted are counts only (RULES36 rule 4).

## New readings (for the lead)

### LabelCoder2-1. mid_move: which mid "as of" an instant (INTERFACE36 3.2 against protocol 0.3)
- Text. INTERFACE36 3.2: "[quote removed: 37 words]" Protocol v1.1 0.3: "[quote removed: 37 words]"
- Readings. (a) M_ZL of 0.3: the state as of the instant is the last update, good or bad; the mid
  is NaN when that update is bad, one-sided or crossed/locked. (b) INTERFACE36's wording: the mid
  of the last good (not bad) update at or before the instant, skipping bad updates.
- Choice: (a), in labB36.mid_move. The protocol governs INTERFACE36 (RULES36 binding order; the
  difference is reported here). Also: filled on every grid minute of every date, P1.4-excluded
  dates included (E33:L19 (b), the lead's E.33 ruling).
- Why conservative: no mid is carried across a bad update; the column is reported only (P6.2)
  and never used by P8.
- Effect on the 20 dates: none. mid_move is defined on every grid minute (F15 5,260 of 5,260;
  F30 4,960; F60 4,360) and the 2,358,181 day-session updates hold 0 bad, 0 one-sided and 0
  crossed or locked states, so (a) and (b) give the same column. Coder-A's choice may differ
  on other dates; a B3 mismatch in mid_move alone would point here.

### LabelCoder2-2. P1.2 drops are applied before event batches are formed
- Text. P1.2: "Record drops (L.d), applied on load, before any feature or label". 0.3: "[quote removed: 41 words]"
- Readings. (a) Batches are formed on the kept stream: a dropped record exists for no book
  purpose (its F_LAST does not close a batch, its F_MAYBE_BAD_BOOK marks nothing). (b) Batches
  are formed on the raw stream: a dropped F_LAST record still closes its batch, and a dropped
  record's bad flag still marks its batch's update.
- Choice: (a) (labB36_book.drop_records then book_updates; counted: dropped records carrying
  F_LAST and carrying F_MAYBE_BAD_BOOK).
- Why: P1.2 removes the records before any label, so a book built from them would read a
  dropped record. (b) would be the stricter reading only for a dropped record that carries
  F_MAYBE_BAD_BOOK; the counts show when that happens.
- Effect on the 20 dates: none. Each date drops exactly one record (20 in all, rule 1 only:
  flags 168 = F_LAST + F_SNAPSHOT + F_BAD_TS_RECV, action A, ts_recv 00:00:00 UTC at the start
  of the overnight session), none carries F_MAYBE_BAD_BOOK, and the record before it carries
  F_LAST, so it forms a batch of its own and (a) and (b) give identical batches.

### LabelCoder2-3. A stop condition stops that (label, date), and the run reports it
- Text. E33:R-B3-D5 (sigma undefined on a kept date) "stops the label build"; P3.3 "the run
  stage asserts that both are never positive"; P3.4 "For b(t) > 0 one update cannot reach both
  barriers; E.33 asserts it".
- Readings. (a) The whole multi-date run aborts at the first stop. (b) The stopped date gets no
  table for that label (no parquet, no _excl done marker), the builder records the date and the
  error, finishes the other dates, and exits with status 1.
- Choice: (b) (build_labB36.main).
- Why: under both readings no table exists for the stopped (label, date) and nothing downstream
  can read a partial one (the _excl done marker is written after the parquet); (b) keeps the
  other dates' finished tables and makes the failure visible in the exit code and the manifest.
  No value changes.
- Effect on the 20 dates: no stop (F15, F30, F60 built; T15, T30 dry run).

### LabelCoder2-4. The source of sigma_ZL(D) for the TB barrier
- Text. P3.4: "b(t) = 1.0 x sigma_ZL(D) x sqrt(h)"; INTERFACE36 3.1: "The label builder and the
  selection read sigma_zl from here" (the feature _day json); the B2 brief: "sigma_ZL(D) comes
  from implementation B's feature _day json (FeatureCoder2 writes it; until then a fixture)".
- Readings. (a) Read sigma_zl from implementation B's feature _day json
  (DERIVED/implB/features/<sha12>/_day/<D>.json). (b) Compute sigma in the label code (E.33's B
  did, E33:L22). (c) Read pipeline A's _day json (forbidden by the lineage rule).
- Choice: (a). With `--sigma features:<sha12>` the folder is named; with `--sigma auto` the one
  implB feature folder that holds D's json is used and the build refuses when several do (it
  never picks the newest). A date without a sigma json gets no TB table ("pending sigma"); it is
  never built from a substitute value. The TB _excl json records sigma_zl, the json path and its
  sha256; a later change of either rebuilds that TB table. A fixture is accepted only through
  `--sigma fixture:<json>` (tests and dry runs).
- Why conservative: no TB table from an unverified or ambiguous sigma, and every table names
  its sigma source.

### LabelCoder2-5. The ZL tick is read from the definitions, with the USD check
- Text. 0.3: "[quote removed: 18 words]". INTERFACE36 2:
  "read ticks from cal36.tick / the definitions, never hard-code a different value".
- Readings. (a) measure31.read_definitions (it decodes DBN through the `databento` package,
  which guard36 blocks; RULES36 rule 3). (b) data36.zl_definitions(), the allowed raw loader.
- Choice: (b) (labB36_cal.zl_tick): every ZL outright definition (instrument_class F,
  raw_symbol ZL...) must carry min_price_increment 10,000,000 (1e-9 units = 0.01 cents/lb) and
  tick x unit_of_measure_qty must be USD 6.00 in USD or in cents (E.31's USD-or-cents fix);
  anything else stops the build. Prices are divided by that tick after asserting each touch
  price is a multiple of it.
- Why conservative: a disagreement stops rather than silently using another tick.

### LabelCoder2-6. Weights: a TB span that ends more than one second past a minute mark
- Text. P3.7 (E.32 lines 348-352): "[quote removed: 44 words]".
- Readings. (a) Literal: count every 1-minute interval the realised span meets by more than
  one second. An FH span [t, t + h + 1 s] meets interval h by exactly 1 s, so h intervals; a TB
  span [t, tau + L] with tau at the vertical barrier is [t, t + h + 2 s] and meets interval h by
  2 s, so h + 1 intervals (likewise any barrier exit whose tau + L lies more than 1 s past a
  minute mark). (b) Give every TB row at most h intervals, as FH.
- Choice: (a) (labB36.n_intervals: ceil(((end - t) - 1 s) / 60 s) on t's minute grid).
- Why: the literal rule; (b) has no text. Weights only; no label or row changes. Coder-A may
  count otherwise: a B3 mismatch confined to `w` on TB tables would point here.

## E.33 rulings applied (INTERFACE36 section 0; cited in code as E33:<id>)

| ID | Rule as applied in implementation B | Where |
|---|---|---|
| R-L10 (L01) | TB row rules on [t, t + 2L + h]; entry rules on [t, t + L + h] | labB36.possible_end, rule_masks |
| R-B3-D2 (L02) | entry needs M_ZL(t) defined; the limit band is tested where it is | rule_masks (mid_t, r5_limit) |
| L03 (LB-17) | rule 5 row part literal: updates with ts_recv in the closed [t, possible end] lacking a side or bad; a crossed or locked two-sided, not-bad update removes nothing | rule_masks (r5_row) |
| L04 (LB-7) | no TB row without m0 = M_ZL(t + L); the entry minute stays, flag 32 | rule_masks (label_undef), simulate_side |
| L05 (LB-4) | planned exit of an entry fallback: FH t + h, TB t + L + h, strictly before | simulate_side |
| L06 (LB-10) | flag bits on invocation: 1|16, 2|4, 2|8, 32, 1|32 | simulate_side |
| L07 (LB-11) | a marked exit is timed 13:20:00 CT; a fallback exit fill strictly before 13:20:00 | simulate_side |
| L08 (LB-5) | normal fill timed u + L; a fallback fill at its update's ts_recv | simulate_side |
| L09 (LB-9) | opposite barriers at one ts_recv: the first in record order; counted | first_passage |
| L10 | barrier test exact on bid + ask integers: (S_u - S_0) >= 2b | first_passage |
| R-B3-D5 (L11) | sigma_ZL undefined on a kept date stops the TB build (E.33's B differed; B now follows the ruling) | label_table, simulate_side |
| L13 (LB-1) | every F_LAST record is an update; several per ts_recv kept in record order; as of u is the last | labB36_book.book_updates, labB36.asof |
| L15 (LB-18) | weights: fsum of 1/c_m over the row's intervals / n; overlap strictly > 1 s; only row_ok rows enter c_m | uniqueness |
| L16 | replay records with ts_recv < 13:20:00 CT (load cutoff 13:20:00 - 1 ns) | build_labB36 REPLAY_STOP |
| L17 | rules 1-2 implemented and counted; never fire on the grid | rule_masks |
| L18 | a malformed limit pair (HL <= LL) or a limit off the tick grid stops | labB36_cal.limits |
| L19 (b) | mid_move on every grid minute of every date | mid_move (see LabelCoder2-1) |
| L20 (LB-6) | release window closed at both ends | release_hit |
| L21 | rule 5 literal on the definitions' (weekly) limit fields | labB36_cal.limits |
| L23 (LB-19) | limit band exact in integers: 50 (bid + ask) >= 99 HL - LL or <= 101 LL + HL | near_limit |
| F04 | MBP-1 update bad iff a record of its batch has F_MAYBE_BAD_BOOK (0.3 states this in full); a side is missing iff its price is UNDEF_PRICE or INT64_MIN; size 0 counts as present | labB36_book |
| D13 (LB-14) | every measure31.roll_reasons reason excludes, plus measure31.calendar_reason | labB36_cal.exclusions |

Not applied, with the reason (INTERFACE36 section 0 (a) and (b)): R-B3-D1 and R-B3-N10 (an R
record carrying F_MAYBE_BAD_BOOK keeps the book bad until the next R) are superseded by 0.3,
which states the per-update mark in full; R-B3-D3 / L12 (F_TOB or F_MBP on MBO records mark the
book bad) concern the MBO book, absent here, so the MBP-1 book is marked bad only by
F_MAYBE_BAD_BOOK; R-B3-D4 (records before the first R) concerns MBO warm-up; every MBP-1 F_LAST
record carries the whole top of book.

## Data notes (not readings; counts only, 20 dates)
- No B3 date is excluded by P1.4; every date has limit prices (no rule 5 skip case).
- Rule 5 limit proximity (E33:L21's literal rule) removes 381 of 5,260 F15 minutes: 2022-10-21
  all 263, 2022-01-28 98, 2022-03-25 14, 2021-08-04 6 (F30 355, F60 325). Rule 3 removes 192
  F15 minutes (4 release dates x 48).
- No book-at-t, mid-at-t, rule 5 row-part or TB-anchor removal, no simulation flag, and no
  same-ts_recv opposite barrier touch on any of the five labels (T15 and T30 from the dry run).

## Notes (not readings)
- Dry code-path run of T15 and T30 on the 20 real books, 19:20 PDT: sigma_ZL(D) fixed at 5.52
  ticks for every date (protocol 0.5's standard number; its only use was to exercise the TB code
  on real books before FeatureCoder2's sigma exists). No table, _excl or _info file was written;
  only counts were kept (LabelCoder2_logs/tb_dry_summary.json). The real TB tables wait for
  FeatureCoder2's _day json.
- labB36.check_invariants now also stops if a kept row needed a fallback or was not entered
  (true by construction of rule 5's row part and P3.7; a guard, no value changes).
