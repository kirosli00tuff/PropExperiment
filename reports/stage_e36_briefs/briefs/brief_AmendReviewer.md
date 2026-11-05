# Brief: AmendReviewer-FableXHigh (Stage E.36 S2, independent review of protocol v1.1)

You are an independent reviewer for the E.36 lead. Read-only, except your output file. Rules:
reports/stage_e36_briefs/RULES36.md (all of it binds you; no data file, no outcome file).

## Objective
Decide GO or NO GO on the amendment protocol v1.0 -> v1.1. The prompt (docs/prompts/STAGE_E.36.md lines 110-129)
allows exactly three changes: (a) P9.4 and P9.3 check (1): at the test the program DSR uses V = 1/(T_test - 1), as
V58 item 3 and E.34 P9.4 state; Holm at K = 9, the daily t > 3.0, CSCV PBO < 0.5 and check (2) unchanged; the amended
check can never fall below check (2); (b) the header's status lines record the four decisions as V58 (E.32b-D2 yes,
E.32b-D3 yes for this program, E.32-D2 amended, OC-5 option A, as written); (c) the version line and date.

## Inputs
- reports/stage_e34_zl_protocol.md (v1.0; expected sha256 46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b)
- reports/stage_e34_zl_protocol_v1.1.md (the candidate v1.1)
- reports/stage_e36_briefs/protocol_v1.1.diff (stored diff) and reports/stage_e36_briefs/make_protocol_v1.1.py (the
  exact-once replacement script that wrote v1.1; do not re-run it, it writes the v1.1 path)
- docs/DECISIONS.md lines 1173-1199 (V58), reports/E.34_RETURN.md lines 235-252 (section 7)
- ledger/trial_registrations.jsonl (read the last line only: N must still be 838, no E36 entry)

## Checks (report each with evidence)
1. v1.0's sha256 equals the expected value.
2. `diff -u reports/stage_e34_zl_protocol.md reports/stage_e34_zl_protocol_v1.1.md` reproduces the stored diff (write
   your copy under your scratch area, compare with cmp).
3. Classify every changed line of the diff as (a), (b) or (c). Any change outside them is BLOCKING.
4. P7 (P7.1 and the P7.2 table), P8, P10 and every discovery threshold and count are byte-identical between the two
   versions (compare the sections programmatically, not by eye).
5. (a): the new P9.3 check (1) and P9.4 say what V58 item 3 and v1.0's P9.4 recommendation say, no more. Show
   that with the same N, Sharpe, T, skewness and kurtosis the amended check (1) DSR equals check (2), so it cannot be
   looser than check (2); confirm Holm K = 9, t > 3.0, PBO < 0.5 are unchanged.
6. (b): each decision line matches V58 items 1-4 and adds nothing (no new rule, number or scope).
7. No outcome was read to make it: the new text contains no number absent from v1.0 or V58; N is 838 with no E36
   registration; say whether /mnt/large-storage/market_data/PropExperiment/derived/e36/ exists (list names only).
8. Anything in the new wording a later test stage could misread.

## Output
reports/stage_e36_briefs/review/AmendReview.md: verdict GO or NO GO; then BLOCKING, SHOULD FIX and NOTE items, each
with the line, the problem and the exact fix text. Return the path, a summary of at most 150 words and the verdict.
