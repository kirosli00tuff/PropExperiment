# Brief: LabelCoder2-OpusMax (Stage E.36 B2, Coder-B: independent labels)

You are a worker (Opus 5.5, max) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. Extreme care: a label that peeks past its span or a wrong fill makes every number
worthless.

## Objective
From the protocol text alone, implement P3 of protocol v1.1 as an independent second implementation in a vectorised
style (searchsorted as-of lookups over the update arrays; first-passage times by array scans), different from
Coder-A's event loop: the ZL book from MBP-1, executable prices, FH15/FH30/FH60 and TB15/TB30 labels, the outcome
fields, the exclusions and the weights, written in the INTERFACE36 3.2 schema under DERIVED/implB/labels/. You never
see Coder-A's code; the two are compared on 20 dates.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you, including the lineage rule: from E.36's
  pipeline/ import ONLY guard36.py and data36's raw loaders load_zl_raw, load_bars_raw, zl_definitions; implement the
  P1.2 drops yourself; never open any other E.36 pipeline/ file nor E.33's lab33.py, build_labels33.py, feat33.py,
  build_features33.py, cal33.py)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3, 0.4, 0.5, P1.2-P1.4, P3 (all), P4.1 LT2, LT4, LT13
- E.32 protocol reports/stage_e32_discovery_protocol.md: 0.3 (lines 46-81) and P3 (lines 254-366)
- E.33 readings reports/stage_e33_protocol_readings.md lines 1-213 (INTERFACE36 section 0)
- E.33's implementation B as a skeleton you may read and adapt (your lineage): reports/stage_e33_briefs/work/implB/
  labB.py, labB_book.py, labB_cal.py, build_labB.py; E.31's library (measure31) for fronts and calendar reasons
- reports/stage_e34_zl_methods.md lines 30-77 (errata)

## Deliverables (REPO/reports/stage_e36_briefs/work/implB/)
1. Your label builder (resumable per (label, date), nice 10, at most 2 processes), your own calendar pieces (fronts,
   exclusions, release windows, the as-of limit lookup of P3.6 rule 5 from zl_definitions), your own drops. sigma_ZL(D)
   comes from implementation B's feature _day json (FeatureCoder2 writes it; until then a fixture).
2. implB/tests/: hand-built books with hand-computed labels (FH, TB, fallbacks, entry not made, limit and last-touch
   marks, bad batches, locked books), every P3.6 rule, the weights, LT2, LT4.
3. Run on the 20 B3 dates (reports/stage_e36_briefs/b3_dates.json), all five labels. Counts only (rows, row_ok,
   entry_ok, exclusions by rule, flags by bit); never a label value, share, net or mean. Timing to
   reports/stage_e36_briefs/work/timing_labB.md.

## Boundaries
No features, models or proofs. data36 is being written now (poll reports/stage_e36_briefs/work/DataCoder36_progress.md).
RULES36 binds.

## Return
Paths, a summary of at most 200 words, what is unfinished, and reports/stage_e36_briefs/work/LabelCoder2_readings.md.
