# PipelineReview (Stage E.36 B7, first bullet)

Reviewer: PipelineReviewer-FableXHigh, fresh context, lead session 9 restart (2026-11-04). Briefs:
reports/stage_e36_briefs/briefs/brief_PipelineReviewer.md and brief_PipelineReviewer_s9_restart.md (the restart note
wins). Object: pipeline A (work/pipeline/, feat36 b6c0249d60c7, labels 04a866e75225), implementation B (work/implB/,
d9190daf0083), and the evidence of B1-B6. Standard: protocol v1.1 (0.2-0.5, P1-P8, P10 read in full), the E.32 text it
inherits (0.3, P3.2-P3.8, P4 G5-G7, C, P4.1-P4.2, P5, P6, P8 read in full), E.33's lead readings lines 1-213,
prompt Part B (lines 140-230), INTERFACE36, RULES36. No code edited; no label statistic computed; no tree built; no
compare_b3.py run; at most 2 processes.

## Verdict: GO, conditional

GO for the freeze, subject to (1) LT1 (200 draws, both implementations), LT7, LT8 and LT11 passing on the final shas
in the re-check round; (2) R-S8-4's full-tree A-vs-B comparison returning 0 differences on every column and _day key;
(3) the two SHOULD FIX items below being closed (both are rulings or records, not code changes). No BLOCKING item.

Counts: BLOCKING 0, SHOULD FIX 2, NOTE 7.

How far the code was read. The review was budget-limited: I read the binding texts in full and the code by targeted
line ranges and greps (the constants, formulas, drop rules, guard windows, references, clipping, selection keys, the
one `# E36 CHANGE`), not every function of feat36 (1,485 lines), lab36 (949), synth36, cost36 or implB. The verdict
therefore rests on the evidence chain, which I checked for internal consistency and for whether each test could fail
on wrong code: B3 r3 (A vs the independent B: 0 disagreements on 20 dates, 24,800 label rows x 20 columns and 5,260
feature rows x 43 columns), B4 synthetic streams r4 (0 cells in 43 columns; F10 attribution 0 in all five), LT12
(63/63 hand values, 3 adapters), LT2 r2 (0 violations, both books and both calendars cross-checked), LT4 (34 passed on
hand tapes through both label codes), B5 with the independent recomputation (ProofVerify agrees at 1e-9), B6 (fee
traced to the Topstep page and E.28's record), 162 unit tests I ran (test_guard36, test_data36, test_feat36_rs3,
test_cal36: all passed, 16 s), and the static firewall scans below.

## Findings

### SHOULD FIX

SF1. A full 796-date label store exists before the freeze and C1. Restart note: "Labels D/labels/04a866e75225/ (796
dates x 5)"; STATE line 158 "All five labels now exist for A (labels/04a866e75225)". INTERFACE36 3.2: "[quote removed: 29 words]"; E.33 R-L12 (inherited under R-0): "[quote removed: 20 words]". No protocol line is broken (P1.2 and
RULES36 rule 4 forbid statistics and fits, not label values on disk), and the lead attests no statistic was read, so
this is not BLOCKING. Failure scenario: a label statistic becomes readable by any later worker before the registration,
and the freeze cannot show it was not. Fix: a lead ruling in the readings file that names why the full store was built
(LT1/LT2/LT7 inputs), attests that no statistic, class share or fit touched it (RULES36 rule 4), and states that at C1
the store is rebuilt or re-hashed under the frozen label sha (if the frozen sha equals 04a866e75225, a hash check of
the tree against its manifest suffices). Reference: STATE 158, INTERFACE36 3.2 lines 89-91, E.33 readings 197-203.

SF2. The readings file is still DRAFT and carries two INTERFACE36 errata (R-S3-E32, R-S3-E33) and "(further coder
readings to be filled)" at line 388. Protocol 0.2: the readings file is "[quote removed: 16 words]". Fix before the freeze: remove the placeholder, add the SF1
ruling and the LT1/LT7/LT8/LT11 results summary (or their file pointers), mark FINAL, hash. Not BLOCKING because the
brief says the file "stays a DRAFT until the freeze".

### NOTE

N1. Firewall scans (focus 7), all clean: `import databento` appears in pipeline/ and implB/ only inside comments,
docstrings and guard36's blocker table (guard36.py:642); `databento_dbn` is imported by data36, guard36, synth_streams36
and test_data36 only. No outcome-file name (stats31, E.33c_RETURN, P8_select33, D_stats, search_real.log, gate0B_ZL,
per_root/ZL, stage_e33c/e33b work) is referenced in code except test_guard36.py:117, which asserts refusal of
"stats31.json". The only derived/e33 reference outside split/ZL is guard36.py:632, a dry-check probe that must be
refused. B imports from pipeline/ only guard36 (calB36.py:261, build_featB36.py:43), as INTERFACE36 1 allows; A imports
nothing from implB. guard36 pins CUTOFF_NS 2024-03-01T00:00Z (line 139) and SEAL_END_NS 2020-11-30T22:00Z (141) and
refuses the 2017-05-01..2020-11-30 trade-date class (docstring 11-14; tests passed).

N2. Declared choices checked against the text and found equal: lab36 FEE_TICKS 0.880 (line 49), KAPPA 1.0 (50),
L_NS 1 s (47), the P3.3 formulas with the both-positive assertion raising LabelError (654-657; a silent path would
have been a bug), TB sqrt(h) (552); data36 drop rules 1-3 with per-rule counts (12-14, 233-239); feat36 FIT_MIN_DATES 3
(61), lstsq centred fit with rank check (1137, 1170), trailing references requiring a complete 20-date history and
returning None otherwise (1077-1124: an incomplete history gives an invalid feature, not a value from fewer dates);
select36 SET_INDEX C1 P2 B3 L4 (58), terciles 265/530 (121), DSR with V = 1/(t - 1) (163), rho 0.70 and Tier sizes
(54), ranking key with round(sharpe, 4) then fewer trades then LOGIT then set then horizon then grid (229-231),
N_EXPECTED 1038 with the b_test pin asserted at 6 decimals (44-45, 89-90). The one `# E36 CHANGE` in the rebuilt
engine is select36.py:374, the BH q = 0.10 FDR report, which v1.1 P6 declares as a report, never a gate: correct.

N3. R-S8-1 (the ruling the restart note asks me to judge). I agree with the lead. F10.7's own parenthetical ("a change
from an undefined bid_1 counts as an increase") and 0.3's "the book is undefined from a bad update to the next good
one" together decide the case mechanically: the first good state after a bad update is a change from undefined on
both sides, so both sides are 0 and the mark is invalid unless a later change intervenes, and then the value is taken
only over states after that change. No value reads the bad update's contents. B's bad term was stricter, but RULES36
rule 8 applies to a detail the text leaves open, and here the text closes it; the ruling can turn a value invalid only
where the formula itself does. Discriminating cases exist only on the synthetic stream (B's full build: ofi_pairs_zero
0 of 143,214,739 pairs), so no real cell differs. FixCoderB3's cell-by-cell verification on the rebuilt tree (B4 r4: 0
cells) closes it.

N4. The six rulings not exercised by the synthetic stream (R-S3-E02, E11, E16, E17, E88, R-S7-1). None needs a planted
stream case before the freeze: E02 and E16 have hand unit tests on both sides (A: tests/test_feat36.py:227, 530,
tests/test_feat36_rs3.py:210-222 with the ZS id switch after t; B: implB/tests/test_rulings_s3.py:31, 51 and
test_featB36_features.py:192); E11 was superseded by R-S5-A3, which moved 9,216 real sets and is covered by B3 r3 and
by LT1 (pending); E17 affects only P1.4 (ii) excluded dates (no row, no reference); E88 and R-S7-1 have 0 real cases on
319 dates in both implementations and hand tests in test_feat36_rs3.py (E88). If the lead wants belt and braces, the
cheapest addition is one E02 case in synth_streams36 (a 3-minute ZM bar gap at a sample point of an L2 window).

N5. B5: the verdict follows from the report. Null: 0 of 20 seeds with Tier A non-empty and 0 failed fits (FAIL needs
2 or more); planted: 20 of 20 seeds with an S_pool F15 configuration in Tier A (PASS needs 14). ProofVerify recomputed
every gate input, DSR, se and the ranking at 1e-9 and b_test unrounded at N 1038. The three open items of STATE
540-541: (a) predictions -> trades and the oracle not re-run: the oracle is a calibration anchor, not a criterion
(E.33 ProofReview N3), so the verdict does not depend on it; report it. (b) the null SD 0.0408 against 0.0354 (1.15x
over the 360 non-constant series; the lead's "~1.4x" is the LGBM subset): P4.2 names it a reported figure; it says the
null daily Sharpes are over-dispersed against iid days, which is what a thresholded trading rule on autocorrelated
synthetic days produces, and it makes the null proof's 0 of 20 more, not less, informative. Report beside P10.5's
null band. (c) T30 never passes G3 in planted seeds: the plant was sized at F15 and "the same plant serves TB30"
(E.32 P4.2); the pass rule needs F15 or T30, so the proof passes, but the proofs carry no power evidence for the TB
labels. Report it as a limitation of the declared scale, not a defect.

N6. R-S1-2 (fetching the Databento ohlcv schema page with curl, no key). The prompt forbids "any Databento call of any
kind"; the lead read the parenthesis as API and data actions. I accept the reading as E.34's precedent, but the return
must disclose the GET with its UTC time and sha256 (R-S1-2 already records them). The page's statement that bars are
aggregated by ts_recv (R-S1-3) strengthens rule B's no-look-ahead argument and changes no rule: agree.

N7. Silent-failure review (focus 4), what I checked: drop_records counts each rule and the total (data36 12-14);
pooled_ref and the sigma functions return None on an incomplete history (feat36 1077-1124), and G3 turns None into
0 with the family flag 0, which LT11's flag-0 shares will report per family; lab36 raises on the P3.3 assertion and on
an undefined sigma (E33:R-B3-D5, line 548); select36 raises on a b_test mismatch. What I did not verify line by line:
the per-record exception paths inside feat36's F10.9-F10.11 batch code and lab36's fallback walker. B3 r3's 0 cells
against an independent implementation on 20 dates and the B4 streams (planted bad books, one-sided states, fallbacks,
excluded dates: R-B3-T3) are the evidence for those paths; the pending full-tree comparison extends it to 816 dates.

## Readings and rulings (focus 6; each with my view)

Lead readings. R-0 inherit E.33 lines 1-213 after 0.4: agree (INTERFACE36 0 states the two exceptions). R-S1-1 block
`import databento` at import time: agree, stricter than the prompt. R-S1-2/-3: see N6. R-S2-1: agree. R-B3-1 (20
distinct dates, replace=False): agree, corrects E.33's with-replacement draw. R-B4-1 and R-B3-T1 (draw order fixed and
written before any run): agree. R-P1-1 (3-date split-store check): agree with P1.1. R-FW-1/-2: agree; R-FW-1's
disclosure of the lead's E.33c sections 3.1-3.3 and 4-5 read belongs in the registration's X-section disclosure
(P1.5 rule 10). R-B5-1 (thresholds at N 1038) and R-B5-2 (one F10 plant by position, record-level plants in B4):
agree, P0.4's own words. R-S3-E44/E44a (automatic watchdog; measured build enters the measured side only): agree, the
conservative side.

DataCoder36-1..13: agree; -4 (segment breaks on a ZL bar-id change) is stricter and has no effect (54 segments).

B3 rulings. R-B3-F1 (every F_LAST update is a state in F10.7's minimum): agree; a minimum over more states is the
tighter bound M1 2.3 (b) intends, and E33:R-L11 ruled an inherited rule, not the adapted F10.7. R-B3-F2 (invalid where
the state as of t_c is pre-open): agree, the text defines no substitute state. R-B3-F3 and R-S3-E03 (a one-sided or
bad pair makes the OFI/CR5 window invalid): agree as the conservative reading; the literal words of v1.1:431/435
("contributes 0 and is counted") do read like E.33's rejected (b), and the readings file says so with the source
(E.34 methods 229-231, feat33 598-599) that fixes the meaning. The test stage must carry R-S3-E03 forward. R-B3-F4:
agree (same principle). R-B3-F5 as corrected 20:34 (G2 per window, never a whole-date void): agree; the whole-date
void would let a bar after t decide a value at t, a latent look-ahead. R-B3-T2 (LT8 deletes bars inside the builder's
process, hiding them from cal36's whole-store tables too): agree, stricter than the text. R-B3-T3: agree; see N4.

Ruling-sheet rulings. R-S3-E02 (wall-clock staleness at every sample point): agree, the stamp is wall-clock
arithmetic and the wall clock is the stricter side across the pause. R-S3-E04: agree, v1.1:372-373 states it. R-S3-E06
and R-S5-B1 (the state set starts at the change's own state; tie at exactly t - 1 s): agree; a size at the old price
is not depth at bid_1(t). R-S3-E08, R-S5-B2, R-S7-2 (QI1s invalid unless M_ZL is defined at the instant and at every
state of either side's set, a side that is 0 by the change rule still checked): agree; each step takes the stricter
side and can only turn values invalid; R-S7-2 resolved a real A/B difference the right way (B's). R-S3-E11 and its
correction R-S5-A3: agree with R-S5-A3 and with the lead's own LEAD ERROR note; (b) counts a set only when every
record it reads has arrived and never revises a count, which is exactly G1 and LT1's requirement; the 9,216 moved sets
with unchanged daily totals is the expected footprint. R-S3-E16, -E17, R-S5-A4, R-S7-4: agree (E17/A4 reach excluded
dates only; the 12:05:00 instant open gives 52 closed minutes, consistent with the 208 count). R-S3-E26, -E30
(E.33 D1/N10, D3, D4 not applied: 0.3 states the per-update mark in full; D3/D4 are MBO): agree. R-S3-E32/-E33
(mid_move and entry_ok on 0.3's M_ZL): agree; the INTERFACE36 errata belong in SF2. R-S3-E45 (sigma_zl finite and
positive on all 796 OOF dates checked before the freeze): agree; the lead must record the check's result. R-S3-E51/52:
agree (ProofReview). R-S3-E87, -E88, R-S5-A1, R-S5-A2, R-S7-1, R-S7-3: agree; each takes the not-computable side and
has 0 real cases in both implementations; R-S7-3's LEAD ERROR note is correct and the coders kept the right rule.
R-S3-E89: agree (FD3a (d)). R-S3-FC19: agree, stricter, no real effect. R-S5-W (watchdog W1-W8, W3 with the two-way
dead-span report): agree. R-S5-F (B3 inputs hashed as "input"; the spend ledger as "state" with its count and sha
recorded): agree, and the end guardrail must show the ledger unchanged. R-S7-5: agree, report-only. R-S8-1: N3.
R-S8-2 (oracle recount under R-S5-A3, stale TAG moved): agree, "a check that fails for a known reason stops being a
check" is the right principle. R-S8-3 (LT12 promoted to discriminate R-S3-E06; hand values before any run): agree.
R-S8-4 (full-tree comparison): agree, and it is a condition of this GO. R-S9-1 (both tied updates at t - 1 s in the
minimum when no change occurred): agree, the smaller minimum, and LT12 now rejects B's AsOfStates.of path. R-S9-2:
agree. R-S3-AGREE block (E01..E89 as proposed, StatsCostCoder-1..4 with the USD 5.28 fee kept and E.28's $3.70 flag
reported): agree; B6's chain (Topstep page sha 5642ef8e..., A2_firm_topstep.json 70d5b528..., 5.28/6.00 = 0.88) is
complete.

Disagreements fixed on the right side (focus 3): every B3 disagreement in r2 (F10_8 89 cells) was traced to a reading
(F1, F2, E06), ruled, and the fix applied to the implementation that held the rejected reading, in each case the less
strict one; r3 shows 0 disagreements. I found no ruling where the lead chose the less strict side without the text
closing the detail (R-S8-1 is the one such case, and the text closes it: N3).

## Checked and found correct

- Firewall and scope: N1; guard36's dry-check list includes a ZL ohlcv name in 2020-11 and derived/e33/search (lines
  632-642); 162 unit tests passed in my run, including test_guard36's refusal classes and LT10's no-previous-date case
  (cal36 previous_trade_dates from the 816 list only).
- Leakage (focus 2): rule B is implemented as the latest bar stamped <= t - 1 min with the stale rule at t - 2 min
  (INTERFACE36 2; LT8 timing runs reach every bar read, A and B); ts_event is read only by the drop rules, the
  F10.10/F10.11 set key and the count reports (data36 docstring; LT4's 34 hand-tape tests on both label codes); the
  trailing references, Vbar, sigma and the L1.3 fit use a complete 20- or 10-date prior history fixed before D opens
  (feat36 1077-1207); R-S5-A3 removed the one look-ahead the review found in the readings (sets counted before their
  closing record); the B2 lineage separation holds in the import graph.
- Agreement (focus 3): B3 r3 0 disagreements on the final shas; label trees' sigma triples bit-equal to the final
  feature trees' on 60/60 cells; B4 r4 0 cells; LT12 63/63.
- Tests that would fail on wrong code (focus 5): LT5's canary (test_lt5_canary36) catches a planted leak; LT7's
  synthetic test catches a flipped decision, a wrong entry_ok, a wrong entry_ns and a look-ahead fill; LT1/LT8 driver
  tests use a stand-in builder; the B4 streams plant the paths B3's real dates lack (R-B3-T3). Untested paths: N7.
- B5 design and verdict: N5. B6: fee chain complete; 41 cost tests reported passing (not re-run by me).
- Readings coverage: every coder reading on the sheet has a ruling; the file's only gaps are SF2's.

## Conditions restated

GO becomes unconditional when the re-check round shows: LT1 200/200 within G7 on both implementations under
prior=recompute (E33:R-L9), LT7 0 mismatches on the seed-1 fold models, LT8 run 1 equal and run 2 differing only in
bar features with the 796-date count report written, LT11 0 violations on the full store with the per-family flag-0
shares, the R-S8-4 full-tree comparison at 0 differences, and SF1-SF2 closed in the FINAL readings file.
