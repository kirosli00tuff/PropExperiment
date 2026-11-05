# Brief: FeatureCoder2-OpusMax (Stage E.36 B2, Coder-B: independent features)

You are a worker (Opus 5.5, max) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. Extreme care with the mathematics: a leak or a silent error makes every later number
worthless.

## Objective
From the protocol text alone, implement the same 43 P4 features (C 14, F09c 8, F09p 9, F10 12) as an independent
second implementation, in a vectorised style (numpy over each date's record arrays: searchsorted as-of lookups,
cumulative sums over windows), different from Coder-A's event loop. You never see Coder-A's code. The two are compared
on 20 dates within G7's tolerance (1e-9 relative, 1e-12 absolute near 0); every disagreement is traced to a cause.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you, including the lineage rule: from E.36's
  pipeline/ you may import ONLY guard36.py and data36's raw loaders load_zl_raw, load_bars_raw, zl_definitions; never
  open any other E.36 pipeline/ file nor E.33's feat33.py, build_features33.py, lab33.py, build_labels33.py, cal33.py)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3, 0.4, P1.2 (the three drop rules: implement them yourself
  on load_zl_raw's output), P1.3, P1.4 (exclusions, rolls), P1.5 rules 4-7 and 9, P2, P3.6 rule 3, P4 (all), P4.1
  LT1, LT8, LT11, LT12
- E.32 protocol reports/stage_e32_discovery_protocol.md: 0.3 (lines 46-81), P3.6 rule 3 (in 309-345), P4 lines 369-450
- E.33 readings reports/stage_e33_protocol_readings.md lines 1-213 (INTERFACE36 section 0)
- E.33's implementation B as a skeleton you may read and adapt (your lineage): reports/stage_e33_briefs/work/implB/
  (featB.py, dayB.py, replayB.py, calB.py, build_featB.py) and E.31's library (measure31.instrument_on, roll_reasons,
  calendar_reason; the E.31 release calendar files named in E.32 P3.6 rule 3)
- reports/stage_e34_data_facts.md sections 2-5; reports/stage_e34_zl_methods.md lines 30-77 (errata)

## Deliverables (REPO/reports/stage_e36_briefs/work/implB/)
1. Your own calendar pieces (fronts via measure31.instrument_on on the Z3 symbology, bar ids, P1.4 exclusions,
   segments per P4 G2, release windows per P3.6 rule 3, the as-of definition lookups for C.7), your own P1.2 drops,
   and the 43 features plus sigma_ZL, sigma_ZS, sigma_ZM and the L1.3 fit, written to DERIVED/implB/features/
   <code_sha12>/ in the INTERFACE36 3.1 schema (with _day/<date>.json), by a resumable per-date builder (nice 10, at
   most 2 processes, --dates, --cutoff-ns).
2. implB/tests/: hand-built cases for every feature (answers computed by hand in the test), G1-G4, rule B, and the
   LT12 cases (rise-then-fall second for F10.7; both placements of a post-fill size reduction for F10.9).
3. Run on the 20 B3 dates (reports/stage_e36_briefs/b3_dates.json) with their look-back dates; report counts only.
   Write timing to reports/stage_e36_briefs/work/timing_featB.md.

## Boundaries
No labels, returns or models. data36 is being written now by DataCoder36: poll reports/stage_e36_briefs/work/
DataCoder36_progress.md for the raw-loader status; until it lands, test on hand-built arrays. RULES36 binds.

## Return
Paths, a summary of at most 200 words, what is unfinished, and reports/stage_e36_briefs/work/FeatureCoder2_readings.md
(each reading with the protocol line, the readings considered, the choice, and why it is the conservative one).
