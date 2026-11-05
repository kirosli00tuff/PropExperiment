# Brief: FeatureCoder-OpusMax (Stage E.36 B1, Coder-A: features)

You are a worker (Opus 5.5, max) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. The user asked for extreme care with the mathematics: a leak or a silent error makes
every later number worthless, and a false discovery would spend ZL's one sealed test window.

## Objective
Implement every P4 feature of protocol v1.1 exactly as written (C 14, F09c 8, F09p 9, F10 12 = 43), with P0.3's
notation and P4's general rules G1-G7, in an event-loop style (stream each date's records once in ts_recv order and
sample the state at the decision minutes), producing the INTERFACE36 3.1 tables and day statistics. You are Coder-A.
An independent Coder-B implements the same text separately (vectorised); the two are compared on 20 dates within
G7's tolerance. Write each definition so it can be audited line by line against the protocol, with the protocol ID in
a comment.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3 and 0.4 (all), P1.2 (drops), P1.3, P1.4, P1.5 rules 4-7
  and 9, P2 F09c/F09p/F10 (mechanism and the stated changes), P3.6 rule 3 (release-clear minutes for L1.3, C.8, C.9),
  P4 (all: G1-G7, C, the F09 inputs, F09c, F09p, F10 and the notes under it), P4.1 LT1, LT8, LT11, LT12
- E.32 protocol reports/stage_e32_discovery_protocol.md: 0.3 (lines 46-81: sigma_X(D), windows on the open-time axis,
  trailing 20-date references, the decision grid, statistics conventions), P4 general rules G1-G7 (lines 369-394),
  C (396-411), F1 (412-426), F2 (427-435), F3 (436-450): the text the ZL rules inherit
- E.33 readings reports/stage_e33_protocol_readings.md lines 1-213 (INTERFACE36 section 0; e.g. FA-1 open-time
  junction, FA-3 clip order, FA-4 bad book, FA-5 window sample points, FA-15 sigma, FA-16 trailing references, FA-17 to
  FA-19 the regression fit, FA-31 instant states; R-B3-* rulings on OFI terms, refills, removals)
- E.33's pipeline A as a skeleton you may read and adapt (never implB/): reports/stage_e33_briefs/work/pipeline/
  feat33.py (Axis, _asof, pass-1/pass-2, stream_mbp1 for ZL with FA-4) and build_features33.py
- reports/stage_e34_data_facts.md sections 2-5; reports/stage_e34_zl_methods.md lines 30-77 (errata) and M1 section
  2.3 (F10.7, F10.9 equations) by grep

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/)
1. feat36.py and build_features36.py: a resumable per-date builder (DONE marker per date, nice 10, --dates,
   --processes (default 2 while you code; the lead runs the full build), --cutoff-ns for LT1, output
   DERIVED/features/<code_sha12>/ with manifest.json listing each code file's sha256). Use data36 (load_zl,
   load_bars_raw, zl_definitions) and cal36 (DataCoder36 is writing them now: poll
   reports/stage_e36_briefs/work/DataCoder36_progress.md; until they land, test on hand-built arrays). _day/<date>.json
   for all 816 dates must carry sigma_zl, sigma_zs, sigma_zm, fronts, segment and l13 (INTERFACE36 3.1).
2. tests/test_feat36.py: for every one of the 43 features at least one hand-built case whose answer is computed by
   hand in the test (comment the arithmetic); G1 (a record or bar after t changes nothing), G2 (segments, front
   changes of any root used, roll chaining of scale references), G3 (invalid -> 0 and the family flag C.11-C.13, stale
   ZS or ZM roots), G4 (exactly the clipped and unclipped IDs of P4 G4), G6 (no feature uses ts_recv - ts_event), rule
   B (bar stamped t - 1 min usable, bar stamped t not), the open-time axis (07:45-08:30 pause and 13:20-19:00 close
   skipped), ts_recv ordering, book-update stepping (F_LAST batches of any action, F and R records in state
   differences but in no trade count), and LT12: synthetic MBP-1 streams with hand-computed F10.7 and F10.9, including
   the rise-then-fall second (bid_1 p -> p+1 -> p inside the last second, old orders resting at p: qb~ = the min over
   [t - 0.2 s, t], not 0) and both placements of a post-fill size reduction (on the T record; on a later C or M record
   of the same batch), which must give the same removal count.
3. Probe: time the builder on the median, p90 and maximum ZL record-count dates (derive them from per-date record
   counts, never from any outcome); write per-date seconds and peak RSS to reports/stage_e36_briefs/work/
   probe_features.md.
4. Run the builder on the 20 B3 dates (reports/stage_e36_briefs/b3_dates.json) with all the look-back dates they need.
   Report counts only (rows written, invalid values per feature, family-flag-0 rows); keep output short.

## Boundaries
No labels, returns, models or selection (other workers'). Never read implB/ (E.33's or E.36's). RULES36 binds.

## Return
Paths, a summary of at most 200 words (tests, probe seconds per date, the 20-date run, invalid-count highlights),
what is unfinished, and reports/stage_e36_briefs/work/FeatureCoder_readings.md (every protocol detail you had to read
one way: the protocol line, the readings considered, the choice, why it is the conservative one).
