# FeatureCoder (E.36 B1, Coder-A features): protocol readings

Code: reports/stage_e36_briefs/work/pipeline/feat36.py, build_features36.py (marks `# READING <id>`).
Protocol: reports/stage_e34_zl_protocol_v1.1.md ("P"); inherited text: reports/stage_e32_discovery_protocol.md
("E.32") after P0.4. Inherited E.33 readings are cited `E33:<id>` (INTERFACE36 0). Each entry: the protocol
line, the readings considered, the choice, why it is the conservative one. FeatureCoder-1, 2, 4, 5, 6 and 7 were
first written into the code by the predecessor worker (stopped 17:26:41 PDT); this worker checked each against
the protocol, kept 2, 4, 5 and 7 and revised 1 and 6 (marked "revised"). The lead decides each before the freeze.

## New readings

FeatureCoder-1 (revised). Leader prices and staleness under rule B, at every sample point.
- Text: P0.3 "[quote removed: 56 words]" P4 G3 "[quote removed: 19 words]"
- Readings: (a) a sample point t - k takes the last usable bar at t - k whatever its age; (b) a sample point is
  defined only where the root is not stale there (E33:FA-5: every sample point defined). Clock of "t - 2 min": (i) the
  open-time axis (two marks back; predecessor's code); (ii) the wall clock.
- Choice: (b) with (ii): S(q), M(q) at axis mark q = the close of the latest bar stamped <= q - 1 min, defined iff that
  bar is stamped q - 1 min or q - 2 min on the wall clock and is the minute's only bar (two bars of two ids in one
  minute give no price: a front change, G2). The L1.3 samples use the same rule at the wall minutes (stamped u - 1, or
  u - 2 min when that bar is missing). sigma_ZS and sigma_ZM use only the bar stamped u - 1 min (P0.3: "an interval
  with a missing bar is skipped, not filled").
- Why conservative: no price older than the staleness bound enters at any sample point (no carry-forward). "t - 2 min"
  is clock arithmetic, not a window sample point, so (ii) is also the literal reading; (i) and (ii) differ only at a
  session's first open mark (08:31, and D's 08:31 after the previous date's 13:20 on an FD2 axis), where (ii) does
  not accept the 07:44 bar (47 wall minutes old) and needs the opening bar stamped 08:30. Test:
  test_staleness_on_the_wall_clock_at_the_first_open_mark.

FeatureCoder-2. One-sided or bad pairs in OFI (F10.1-F10.3) and CR5 (F10.9). [Confirmed by the lead: R-B3-F3.]
- Text: F10.1-F10.3 "a pair with a one-sided or bad state contributes 0 and is counted"; F10.9 "[quote removed: 16 words]"
- Readings: (a) the term is 0, the window stays valid, and such pairs are counted for a report (E.33 FD3b reading (b));
  (b) the term is not computable: it is counted, and any window holding one is invalid (G3: 0, family flag 0; ruling
  R-B3-FD3b chose this for E.32's text).
- Choice: (b). The protocol row is M1 section 7 verbatim, and M1 section 2.3 (a) (reports/stage_e34_zl_methods.md
  lines 229-231) states its intent: "[quote removed: 25 words]"; feat33 598-599 count the term as not computable and
  invalidate the window. MathReview (reports/stage_e34_briefs/review/MathReview.md line 55) applies "the OFI FD3 b rule"
  to CR5. Extension: the pair (state before batch b, b's first record) when the state before b is a bad update is a
  pair with a bad state (P0.3: "the book is undefined from a bad update to the next good one").
- Why conservative: no imputed term; G3 lists "empty book side" among the non-computable cases.

FeatureCoder-3. L1.4, L1.6, L1.8 from the clipped L1.1 (a departure from an inherited reading, not a new choice).
- Text: P4 G4 "L1.4, L1.6 and L1.8 are computed from the clipped L1.1 and then clipped."
- E33:FA-3 built composites from unclipped quantities. The ZL text states the rule in full, so it governs (INTERFACE36
  0 (a)): L1.4 = clip(clip(zC30(t)) - clip(zC30(t - 5 min))); L1.6 = clip(zC30) x (1 - |oL30|); L1.8 = clip(zC30) x
  vrelL15. Test: test_l1_1_l1_2_l1_4_l1_6_l1_7_l1_8_by_hand (zC30 = 8 gives L1.4 = 4, not 5).

FeatureCoder-4. F10.7's book states. [(i) confirmed: R-B3-F1. (iv) OVERRULED: R-B3-F2, see the end of this entry.]
- Text: F10.7 "[quote removed: 28 words]"; "a change from an undefined bid_1 counts as an increase".
- Readings and choices: (i) every book update (F_LAST) is a state, several may share a ts_recv (literal "book states
  with ts_recv in"; E33:R-L11's as-of reading concerned F4.6, absent here); (ii) the set holds the states from the last
  change of bid_1 on, never a state at the old price that shares the change's ts_recv; (iii) a bad update has both sides
  undefined (size 0); an undefined side has size 0 inside the minimum; (iv) at the start of each open interval each side
  resets to a virtual undefined state at the interval's start, so no state from skipped time enters (the FD3a principle);
  (v) QI1s at an instant is invalid unless M_ZL is defined there (E33:FA-9, the mirror of F3.7). F10.8 uses the same
  values at its 300 marks.
- Why conservative: (ii) a size at another price is not depth at the touch; (iv) and (v) never use a state from skipped
  time or an undefined book (more invalid values). Test: test_f10_7_rise_then_fall_second_lt12,
  test_side_qi_units_change_from_undefined_and_size_minimum, test_f10_8_qibar5_and_the_150_valid_marks_rule.
- OVERRULED (iv), lead ruling R-B3-F2 (reports/stage_e36_protocol_readings.md, 20:12 PDT): no virtual state at the open;
  QI1s is invalid (G3) wherever its computation would need a book state from before the open of t's open interval (the
  state as of t_c, or the state that decides whether the most recent change of bid_1 / ask_1 in (t - 1 s, t] was an
  increase / decrease); chosen reading FeatureCoder2-8. Implemented (`# READING R-B3-F2`, feat36.SideQI): QI1s at t is
  invalid when the state as of t - 1 s is not an open-time state of t's interval (no open-time update with ts_recv <=
  t - 1 s): the one-second range never starts from a pre-open state; otherwise every state used is an open-time state.
  F10.8 skips such marks (in the B3 data the 08:30:01 mark of minute i = 0). A first, narrower implementation (a value
  whenever the last change inside the first second is decided by two open-time states) changed no cell on the B3 dates,
  against the ruling's stated effect (19 F10_8 cells, A equal to B at every mark); it was replaced the same evening
  (code 8aaeea2e9be7, superseded). Tests: test_side_qi_units_open_rule_change_from_undefined_and_size_minimum,
  test_qi_at_the_open_needs_no_pre_open_state_r_b3_f2.

FeatureCoder-5. F10.9 pairs that bridge a skipped interval or two instrument ids.
- Text: F10.9 "every consecutive pair of front records from the state before b to b's F_LAST record".
- Choice: a pair whose earlier record lies in closed time, in another open interval or on another instrument id has no
  term (P0.3 skip rule, ruling R-B3-FD3a by analogy); the window stays valid. Why: no skipped-time book change enters
  a window; nothing is imputed.

FeatureCoder-6 (revised). F10.10 sweep tests. [Confirmed by the lead: R-B3-F4.]
- Text: F10.10 "[quote removed: 26 words]".
- Choices: (i) a set is tested at each batch end that holds one of its T records and counted at most once per side
  (E33:FA-10); (ii) a set whose pre-record lies in closed time, another open interval or another id is not tested and
  its windows stay valid (FD3a analogue: the opening uncross is not compared with the pre-open book); (iii) a bad state
  before the set or at the batch end makes the test not computable; (iv) revised: a side whose pre-trade touch is
  undefined (one-sided state) is not computable. Not computable = counted (sw_bad) and every SW15 window holding it
  invalid.
- Readings considered for (iv): (a) literal: an empty ask at the batch end is a buy sweep even when it was already
  empty (predecessor's code); (b) not computable. Choice (b): G3 "empty book side"; under (a) every sell-aggressor set
  during a one-sided (limit-locked) book would count as a buy sweep.

FeatureCoder-7. F10.11 refills.
- Text: F10.11 "[quote removed: 36 words]".
- Choices: the emptied level p is the swept side's pre-trade touch; the A record follows the sweep's batch end in
  stream order, on the same id and open interval, with ts_recv <= batch end + 100 ms; "makes p the touch again" = its
  own state shows p at the touch and the previous record's state does not; an A record matching several windows counts
  once; a window is not closed by a refill; a refill counts at its batch end (G1), and one in a bad batch is counted as
  not computable. Why: literal; causal.

FeatureCoder-8. RF15 validity.
- Text: F10.11 (as above); G3.
- Choice: an RF15 window is invalid if it holds a non-computable refill or a non-computable sweep test (sw_bad). Why
  conservative: a sweep that could not be tested may have opened a refill window, so the refill count is unknown.

FeatureCoder-9. L1.3 fit with sd_e = 0.
- Text: L1.3 "zRL = e_L(t)/sd_e"; G3 "zero denominator".
- Choice: sd_e exactly 0 makes the fit invalid (l13 null): zRL is not computable and gR_k follows FeatureCoder-10.
  E33:FA-19 (B side) did the same. No tolerance is added.

FeatureCoder-10. gR_k "invalid when L1.3 is invalid".
- Readings: (a) invalid when L1.3's fit for D is invalid; (b) invalid whenever the L1.3 value at t is invalid.
- Choice: (b), the literal one (L1.3 is a feature valued at t). It differs from (a) only when O, S or M at t is
  undefined (gR_k is then invalid under (a) too) or sd_e = 0 (null fit under FeatureCoder-9): no practical effect.

FeatureCoder-11. L1.7 vrelL15.
- Text: G2 lists "L1.1-L1.6, L1.8, L2.1-L2.9" as levels or differences on the current fronts; G3 "[quote removed: 19 words]".
- Choice: no segment or id rule for L1.7 (E33:B-F15; bars of any id count, a missing bar adds 0); invalid when ZS or ZM
  is stale at t (L1.7 uses their volumes) or the denominator is 0. ZL bar staleness is not a rule.

FeatureCoder-12. Instant states at a closed decision minute.
- Choice: C.3, C.4 and F10.7 at t are read at t's axis mark, so after an early halt they take the halt mark's state
  (feat33 read C.3/C.4 at the mapped mark). Only rows of excluded early-close dates after the halt are affected.

FeatureCoder-13. Trailing references.
- Text: P0.3 / E.32 0.3 "[quote removed: 18 words]".
- Choices: a date's statistic at a reference minute is NaN (not pooled; E33:FA-16) when its window is not computable:
  OFI windows with a non-computable term, sweep windows with sw_bad, refill windows with rf_bad or sw_bad, any F10
  window spanning two ZL ids, lam60 under FA-13. Reference minutes after an early halt take the window at the halt
  mark (feat33.day_series with ruling FD1), so a halt-window statistic repeats on such a history date. Why: no
  undefined value carries scale information; the second point is E.33's agreed practice (B3 0 cells) and is flagged
  for the lead because it weights one window on 9 history dates.

FeatureCoder-14. lam60 intervals.
- Choice: an interval enters if it holds a T record of D's front (E33:FA-12) and both end mids are defined (E33:FA-13)
  and belong to one ZL id (G2); the junction interval (mark 07:45, mark 08:31] uses the mid as of 07:45:00
  (E33:FA-1) and the trades of (08:30, 08:31], as E.33's F3.12 did. A 60-minute window spanning two ZL ids is invalid.

FeatureCoder-15. F10 windows and ZL ids.
- Text: G2 "An F10 window spanning two ZL instrument ids is invalid (M1 section 7)".
- Choice: every F10 window (F10.1-F10.6, F10.8-F10.12) is invalid if a record of a new ZL id arrives inside it (the
  first open-time record whose id differs from the previous open-time record's). F10.7 is an instant (its state set
  resets at every open interval). By P1.2 rule 3 all of D's records carry D's front, so this binds only on an FD2 axis
  whose previous date had another front.

FeatureCoder-16. The crush from bars, exactly.
- Choice (E33:FA-29 adapted): C2 = 2e9 x C = 11 (bid_1 + ask_1) + 4.4 M - 2 S in 1e-9 units, an integer because ZM
  closes are multiples of 1e8 (checked; a violation stops the run); zC statistics centre the window by an exact integer
  before the float mean and population SD; L1.5's oL30 is a ratio of exact integers.

FeatureCoder-17. F09 sample points on D's fronts. [OVERRULED: R-B3-F5 as CORRECTED 20:34, see the end of this entry.]
- Text: G2 "[quote removed: 36 words]".
- Choice: O at a mark must be the book of D's ZL front; S and M must carry D's single ZS / ZM bar id (a date whose bars
  carry 0 or 2+ ids makes every F09 level or difference invalid); marks of the previous trade date on an FD2 axis count
  only when that date is in D's segment; L1.3 samples need D's ids; sigma intervals whose two ends carry two ids are
  skipped. Why: never mixes contracts inside a window.
- (Superseded by the correction below.) OVERRULED, lead ruling R-B3-F5 (20:13 PDT): F09 on a date whose ZS or ZM bars carry two ids is invalid (P4 G2: "[quote removed: 24 words]"),
  never computed from the remaining samples. Implemented (`# READING R-B3-F5`): the date-level rule above is kept (every
  F09 level or difference using a two-id root is invalid at every minute of D, windows before and after the switch
  alike); the L1.3 fit no longer drops a fit date's samples of another id: any defined book or bar of another id on a
  fit date, or D's bars carrying 0 or 2+ ids, makes the fit invalid. L1.7 keeps FeatureCoder-11 (no id rule). sigma_ZS
  and sigma_ZM keep skipping an interval whose two bars carry two ids (scale references chain across rolls, G2). No
  real-data value changes (no such date). Tests: test_two_id_leader_date_voids_every_f09_level_or_difference_r_b3_f5,
  test_l13_fit_with_a_sample_of_another_id_is_invalid_r_b3_f5.
- Note for the lead (not decided here): work/B4_synth.md 4.5 describes the two codes the other way round from the
  ruling's summary. Coder-A already voided every F09 level or difference on the two-id date; Coder-B validates a sample
  that carries the same bar id as the bar at t, so B's windows after the switch are valid. A date-level rule makes a
  feature at t before a later switch invalid because of a bar after t (FeatureCoder2-28's look-ahead point; A's LT1
  path refuses such a cutoff rather than compute it). If the window-level rule is intended, A's change is: a sample
  qualifies when it carries the same bar id as the bar at t, and D's two-id status no longer voids the whole date.
- R-B3-F5 CORRECTED (lead 20:34 PDT): G2 per window (FeatureCoder2-20): at t, a window or fit sample set that holds bars
  of more than one id of a root the feature uses makes that feature invalid; a window wholly on one id is computed;
  validity at t never depends on a bar after t. Implemented (`# READING R-B3-F5`, code 5be8b08cb94a):
  (1) the whole-date void is gone; no feature reads D's whole-day bar ids or D's segment (DayInfo.zs_ids, zm_ids and
  seg are report fields only);
  (2) per window (_DayCalc.win_ok): the sample points are defined (FA-5) and, for each leader root used, the bars from
  the first to the last bar the window uses carry one id (feat36.id_runs: a cumulative count of id changes over the
  root's live minute slots, causal);
  (3) G2's segment clause point in time (feat36.seg_cont): a window reaching the previous trade date's session (FD2
  axis) needs D to continue that date's segment as known at t: same ZL front, that date's ZS, ZM and ZL bars on one
  id each, and D's own bars usable at t carrying those ids (FeatureCoder-19);
  (4) L1.3 (and through FeatureCoder-10 gR_k): the fit is taken on the 10 dates before D in the previous trade date's
  segment (D's segment as known before its open); it applies at t only while seg_cont holds at t; a fit sample that
  carries another id than the previous date's makes the fit invalid (G2's fit-sample clause; every sample lies before
  D); the _day field l13 is null unless the fit applies at 08:35;
  (5) build_cutoff (LT1) no longer stops on D's whole-day bar ids, since no feature reads them.
  On single-id dates (all real dates) (3) and (4) agree with cal36's date-level segments once D has traded each root,
  so no real-data value changes. Tests: test_two_id_date_switch_after_t_leaves_t_valid_and_lt1_equal_r_b3_f5 (a),
  test_two_id_date_crossing_window_invalid_window_after_switch_computed_r_b3_f5 (b, c),
  test_segment_continuity_needs_evidence_of_each_root_on_d, test_l13_fit_with_a_sample_of_another_id_is_invalid_r_b3_f5,
  test_f09_window_crossing_a_segment_or_a_leader_id_change_is_invalid.

FeatureCoder-18. Builder details (no value depends on them).
- code_sha12 over feat36.py + build_features36.py (E33:FA-28); data36, cal36, guard36 and the protocol listed with
  sha256 in manifest.json. D's actual session from data.group_session.session_intervals with cal36's grains calendar,
  the previous trade date's day session first when D has no overnight session (E33:FA-30, as build_features33). LT1
  (--cutoff-ns): a cutoff before 08:30:00 CT on D is refused (E33:FA-26). (Until 20:34 the truncated bars also had to
  carry cal36.bar_ids' whole-day ids; removed with R-B3-F5 corrected, as no feature reads them.)
- Rows: i = 0..262 (G_15) on every OOF date, excluded dates included (INTERFACE36 3.1); t_ns = the wall minute
  08:35 + i on D; values of invalid features 0 (G3); flags C.11-C.13 set before clipping; G4 clipping last.

FeatureCoder-19 (new with R-B3-F5 corrected). Evidence for segment continuity at t.
- Text: P4 G2 "[quote removed: 16 words]"; the
  correction: "validity at t never depends on a bar after t".
- Readings: at t, a root that has not traded yet on D (no bar of D's usable at t) (a) leaves its id open, so D is
  taken to continue the previous date's segment; (b) gives no evidence, so continuity is not confirmed (windows
  reaching the previous date's session, and L1.3, are invalid until each of ZS, ZM and ZL has a bar of D's).
- Choice: (b). Why conservative: both read no bar after t; (b) never computes across a boundary it cannot rule out.
  No effect on real data: every regular date has overnight bars of all three roots before 08:35, and no B3 target is
  an FD2 date. Test: test_segment_continuity_needs_evidence_of_each_root_on_d.

## Inherited E.33 readings applied (INTERFACE36 0)

FA-1 (junction instant 07:45:00; marks ..., 07:44, 07:45, 08:31, ...), FA-2 (the overnight starts 19:00 on the
calendar day before D), FA-4 (an update is bad iff a record of its batch carries F_MAYBE_BAD_BOOK; P0.3 states it too),
FA-5 (every sample point defined, no shortened window), FA-9 (QI invalid when the mid is undefined; FeatureCoder-4 (v)),
FA-10 (sweep sets; FeatureCoder-6), FA-12 and FA-13 (lam60), FA-15 (sigma: null unless all 20 dates exist; sigma <= 0
invalidates C.6 and every division by it), FA-16 (references over defined marks), FA-17 (L1.3: dates among the 10
before D, in D's segment, contributing a sample; at least 3), FA-18 (release marks R - 2 <= u <= R + 30 min, closed),
FA-19 (rank < 3 invalid), FA-22 (contracts traded: T records of sides A, B, N; F records are not trades), FA-24 (C.3,
C.4 need a defined mid at t), FA-26 (LT1 cutoff), FA-28 (code sha files), FA-29 (exact crush; FeatureCoder-16), FA-30
with rulings R-B3-FD1/FD2 (actual session; closed t maps to the last open mark; no-overnight dates start with the
previous date's day session), FA-31 (instant states as of the wall minute: sigma_ZL's mids, L1.3's samples; windows
on the mapped mark), FA-32 (C.1 and C.9 on the wall index i), B-WIN-1 (only open-time records enter a window),
R-B3-FD3a (no OFI term for the first update of an open interval; the ZL text states it), R-B3-FD3b (FeatureCoder-2),
R-B3-FD3c (crossed or locked two-sided states use the literal e_n; the ZL text states it).

Not applied: FA-3 (FeatureCoder-3); R-B3-D1 and N10 (an MBP-1 bad mark is per update by P0.3's own text, which
governs); FD4-FD7, FA-7, FA-8, FA-11, FA-14, FA-20, FA-21, FA-23, FA-25 and R-L11 (MBO order ids, F3.4, F3.8, F4, F1.7
or the E.32 F3.9/F3.11 text: items absent here or replaced by the ZL F10.9/F10.11 text, INTERFACE36 0 (b)).

## Data notes from the 20-date run (counts only; work/probe_features.md)

On the 319 pass-1 dates of the B3 run (the 20 B3 dates and their look-backs): 0 bad book updates in open time, 0
non-computable OFI pairs, 0 non-computable CR5 pairs or batches, 0 non-computable sweep tests or refills, 0 ZL id
changes inside a window. So FeatureCoder-2, 6 (iv), 8 and 15 changed no value on these dates. FeatureCoder-1's
revision changed no value either (run 1 before it, run 2 after it: identical invalid counts and sigma values).
51 trade sets spanned two batches (FeatureCoder-6 (i)). l13 was null on [removed] (fewer than 3 dates of D's
segment among the 10 before it), which voids L1.3 and L2.7-L2.9 on its 263 rows (FeatureCoder-10 has no extra effect).

## R-S3 fixes (FixCoderA, lead session 4, 2026-11-04 03:12-03:40 MST)

Rulings applied to pipeline A (reports/stage_e36_protocol_readings.md, "Ruling-sheet rulings"): R-S3-E11, R-S3-E16,
R-S3-E17, R-S3-E88. Code: feat36.py changed, build_features36.py unchanged; code_sha12 5be8b08cb94a -> 7017fed5ef61
(an intermediate d84569e4603f differs only by the report-only stat sets_multi_straddle_mark; superseded, left in
place). Base backup: work/FixCoderA_scratch/feat36_5be8b08cb94a.py. Every change is marked `# READING R-S3-Exx`.
- R-S3-E11 (overrules FeatureCoder-6 (i)): `set_test_points` gives each trade set (the T records of one maximal run of
  records sharing a ts_event, E33:FA-10) one test point, the first F_LAST record at or after its last T; `_eval_set`
  tests only there, counts at that record's ts_recv and opens the refill window there; earlier batch ends of the set
  test nothing. FeatureCoder-6 (ii)-(iv) and R-B3-F4 are kept at the test point.
- R-S3-E88 (extends FeatureCoder-7): a not-computable set test opens a 100 ms span (`ncwin`); `_refill_check`
  classifies every A record on side A or B that lies in a computable sweep's window at its price and side, or in a
  not-computable set's span; at its batch end it is not computable when its batch or its predecessor state is bad
  (i), or when its states are good, it makes p the touch again and no computable sweep matches (ii); a refill when
  its states are good, it makes p the touch again and a sweep matches. The predecessor state is bad when the record
  before it ends a bad batch (a predecessor inside its own batch shares that batch's mark).
- R-S3-E16 (overrules FeatureCoder-11's "bars of any id count"): L1.7 is invalid when, in its slots t-15..t-1, the
  bars of ZL, ZS or ZM carry two ids (or one slot holds bars of two ids); no segment rule.
- R-S3-E17 (overrules FeatureCoder-12): C.3, C.4 and F10.7 are read as of the wall minute: at an open wall minute
  (= its axis mark, the same state) as before; at a closed wall minute invalid (FixCoderA-4).
Tests: tests/test_feat36_rs3.py, 10 hand-built tests (E11: 4, of which one unit test of set_test_points and one of
the report-only stat; E88: 3; E16: 1; E17: 2). One assertion of test_feat36.py
(test_two_id_date_crossing_window_invalid_window_after_switch_computed_r_b3_f5) encoded FeatureCoder-11 (L1.7 equal
across a ZS id switch at 11:10) and now asserts R-S3-E16. `uv run pytest -q -p no:cacheprovider
tests/test_feat36.py tests/test_feat36_rs3.py`: 51 passed. On the 5be8b08cb94a backup (work/FixCoderA_scratch/
run_old.py) all 10 new tests fail: 8 on a value or count assertion, the set_test_points unit test and the late-stat
test on names that did not exist.
Real data (counts only): the 20 B3 dates rebuilt on 7017fed5ef61 differ from 5be8b08cb94a in 0 cells of 46 columns
x 5,260 rows; _day sigma_zl/zs/zm, fronts, segment, l13 and refs equal on 20 of 20. Over the 319 pass-1 dates the
stream totals are identical (buy/sell sweeps 1,564,997/1,560,948, refill windows 3,125,945, refills 802,805, sw_bad
and rf_bad 0, 51 sets of two batches on 39 dates). DC3 re-run (dc3.py d63c0e8d4fc6ee9f unchanged, output redirected
by work/FixCoderA_scratch/run_dc3_r2.py): work/DataCounts/dc3_counts_r2.json is byte-identical to dc3_counts.json
(sha256 c253bb0c9eaa9753), 0 bucket differences.

FixCoderA-1. A bad batch end of a set before its test point (R-S3-E11 with R-B3-F4).
- Text: R-B3-F4 "[quote removed: 17 words]"; R-S3-E11 "[quote removed: 17 words]".
- Readings: (a) only the pre-record state and the test point are read, so an earlier bad batch end of the set leaves
  the test computable; (b) a bad batch anywhere in the set makes the test not computable.
- Choice: (b) (`_Set.any_bad`). Why conservative: the set's trades ran while the book was marked bad, and the code
  before R-S3-E11 also stopped at that batch end (FeatureCoder-6 (iii)). No real case (0 bad updates in open time on
  the 319 dates). Test: none separate (the not-computable path is test_refill_after_a_not_computable_set...).

FixCoderA-2. "A not-computable set" in R-S3-E88.
- Text: R-S3-E88 "[quote removed: 20 words]".
- Readings: (a) any set whose test was not computable on either side (a bad state, or an undefined pre-touch on one
  side), for refill tests of either side at any price; (b) only a set not computable on the refill's side.
- Choice: (a): the ruling names a price and a side for the computable sweep only; (a) invalidates a superset of (b).
  Same span rule as FeatureCoder-7's window: after the set's test point in stream order, same open interval and id,
  ts_recv <= test point + 100 ms. A set not evaluated because its pre-record lies in another interval or id is not a
  not-computable set (R-S3-E89). No real case (nc_set_windows 0 on the 319 dates).

FixCoderA-3. R-S3-E11's count time and P4 G1 (for the lead to rule).
- Text: R-S3-E11 "[quote removed: 31 words]"; P4 G1 "[quote removed: 33 words]".
- Finding: the test point is defined by the whole stream. At its ts_recv the stream does not yet show whether a later
  batch adds a T of the same ts_event; that is known only at the first record of another ts_event (the closing
  record). For a set of several batches with a minute mark t between a batch end e of the set and the set's next T,
  a stream truncated at t tests the set at e (counted at t) and the full stream does not: the value at t depends on a
  record after t, which LT1's truncation would show. Worked case: test_two_batch_set_counted_at_the_final_batch_end...
  (batch 1 ends 09:00:59.951, the next T at 09:01:00.040; SW15 at 09:01 is 0.0 in the full stream and 0.25 in the
  stream truncated at 09:01).
- Readings: (a) as ruled (implemented, so that A and B apply one rule); (b) count when the completion is known, at
  max(ts_recv of the test point, ts_recv of the closing record), strictly causal; (c) the pre-R-S3-E11 code (a test at
  each batch end, counted once per side), causal but overruled.
- Counts on the 319 pass-1 dates (stats in each _p1/<D>.DONE): sets_multi_straddle_mark = 0 (no set of several batches
  has a minute mark between its batch ends, so (a) has no G1 case there); sets_known_late = 5,312,377 of 5,971,792
  tested sets have a closing record with a later ts_recv than the test point, and sets_known_late_mark = 9,216 of them
  have a minute mark in [test point, closing record): the sets whose counts would move to a later minute under (b).
- Not changed: the ruling states the count time; the lead decides between (a) and (b) (or another causal form).

FixCoderA-4. R-S3-E17 at a closed wall minute whose as-of state is a two-sided good book.
- Text: R-S3-E17 "[quote removed: 26 words]"; P0.3 "'As of u' is the last good-or-bad book update with ts_recv <=
  u"; E33r:673-674 (ZM): "after the 12:05 halt every wall-minute state to 13:13 is not a valid book".
- Data (book states only, work/FixCoderA_scratch/probe_e17_closed.json): the dates with closed decision minutes in
  08:35..12:57 are the 4 early-close dates 2020-12-24, 2021-11-26, 2022-11-25, 2023-11-24 (excluded under P1.4 (ii)),
  52 minutes each (12:06..12:57). At all 208 the ZL state as of the wall minute has a defined M_ZL, and in all 208 it
  is a closed-time update after the halt, not the halt-time state. E.33's premise (no valid book after the halt)
  does not hold for the ZL MBP-1 feed.
- Readings: (a) C.3/C.4 from the as-of state when M_ZL is defined there (values at the 208 minutes); F10.7 would
  then need closed-time states, which FeatureCoder-4 / R-B3-F2 keep out; (b) every closed wall minute invalid, a
  closed-time state not being a valid book for features (the principle of R-B3-F2: FD3a keeps skipped-time states out).
- Choice: (b) (`wall_is_open`). Why conservative: it computes nothing from closed time. Effect: C.3, C.4 and F10.7
  invalid on 208 rows of the 4 excluded dates (no search row, no trailing reference); under (a) C.3 and C.4 would
  be valid there. The lead rules; B may differ on these rows.

## R-S5 fixes (FixCoderA2) (lead session 5, 2026-11-04 08:33-08:55 MST, paused; finished in lead session 7, 14:04-14:16 MST)

Rulings applied to pipeline A (reports/stage_e36_protocol_readings.md, "Fix-round rulings"): R-S5-A3, R-S5-A1,
R-S5-B2; R-S5-B1, -A2, -A4 checked; session 7: R-S7-2 applied, R-S7-1, -3, -4 cited below. Code: feat36.py changed,
build_features36.py unchanged; code_sha12 7017fed5ef61 -> b82b3cae3383 (session 5; its partial tree, 251 of 319 pass-1
dates, stays superseded) -> b6c0249d60c7 (session 7, final). Backups: work/FixCoderA2_scratch/feat36_7017fed5ef61.py
(and the two test files), feat36_b82b3cae3383.py, test_feat36_rs5_b82b3cae3383.py.
- R-S5-A3 (corrects R-S3-E11's count time; the single test at the test point is kept): `_eval_set` computes the
  set's completion index comp = max(test point, closing record) (`set_test_points`' close index: the first record
  after the last T of another ts_event); the sweep results and not-computable flags enter the counters at comp
  (`_count`, deferred in `pend` to that record, applied before the instants at its ts_recv are read) when the
  closing record lies in the test point's open interval; else (v) nothing of the set is counted (`sets_unclosed`).
  Refill tests (refills and not-computable ones) are counted at max(own batch end, comp of every set whose test
  point lies in the 100 ms before the A record in stream order; `tp_recent`, `_rf_dep`); windows and spans are such
  sets. The trailing references use the same counters. Reports only: sets_known_late(_mark) now count the counted
  sets whose count time lies after the test point (a mark between); rf_count_late(_mark), rf_unclosed.
- R-S5-A1: FixCoderA-1's any_bad covered only batches holding a T of the set; a batch of the set's ts_event run
  without a T of it (between two of its T) is now included (`_batch_end`, cur_set). No real case expected (0 bad
  open-time updates on the 319 dates, FixCoderA).
- R-S5-B2: SideQI keeps a per-state "M_ZL defined" flag; QI1s is invalid unless it holds at the instant and at every
  state in a minimum actually taken (`set_ok`); stats qi_b2_invalid, qi_b2_wide_extra.
- R-S5-B1: A already did (a): the deque restarts at the change's own state; at the tie the change is not in
  (u - 1 s, u] and old-price states sharing its ts_recv are out. Unchanged; a test confirms it (passes on both codes).
- R-S5-A2, R-S5-A4: confirmed in code (ncwin span on either side and any price; `wall_is_open` in _context, _f10).
- R-S7-2 (overrules FixCoderA2-2 (a)): `# READING R-S7-2` in SideQI.value: a side that is 0 by the change rule is still
  checked over its set, from the change's own state through the state as of u; the state before the change stays out.
  `set_ok_wide` is replaced by `min_ok` (the overruled reading, reports only).
Tests: tests/test_feat36_rs5.py, 14 hand-built + 1 property test on 2 seeds = 16; with test_feat36.py and
test_feat36_rs3.py 67 pass on b6c0249d60c7. RED first, on b82b3cae3383: 4 of the 16 fail, the ruling's discriminating
case on QI1s = -1 and its ask mirror on +1, the replaced SideQI unit test, and the denominator-0 stat case; the same-side
valid case, the state-before-the-change case and R-S7-4 pass there (the rule they guard did not change). On 7017fed5ef61
(work/FixCoderA2_scratch/run_old_any.py) 14 of the 16 fail; the R-S5-B1 and R-S7-4 tests pass. Updated old tests (they
encoded superseded rules): test_feat36.py test_f10_8 (B2) and
test_f10_10_f10_11 (a closing record added); test_feat36_rs3.py E88 (ii) test (a closing record added, original
discrimination kept) and the late-mark test (asserts the A3 count time); test_feat36_rs5.py's SideQI unit test (R-S7-2).

B3 build (20 dates, b6c0249d60c7, 14:08:54-14:12:43 MST, 2 processes at nice 10 (the builder's cap MAX_PROCS), lowest
available memory 5099 MB; pass 1 319 dates 221 s, pass 2 20 dates 7 s). Tree:
derived/e36/features/b6c0249d60c7/. Against 7017fed5ef61 (work/FixCoderA2_scratch/compare_7017_vs_b6c0.json, locations
inside): 5260 rows, 5207 changed cells, all in F10_10; every other column equal, F10_7, F10_8 and F10_11 included.
_day sigma_zl, sigma_zs, sigma_zm, fronts, segment and l13 equal on all 20 dates; refs differ on all 20, in the key
sbar15 only. Source (work/FixCoderA2_scratch/diag_7017_vs_b6c0.json): only the counters swb and sws move. On 195 of the
5260 rows the 15-minute sweep counts themselves differ; the other changed cells come from sbar15 alone.
Stream stats (reports only), 319 dates / the 20 B3 dates:
- sets 5997285 / 377487; sets moved to a later mark (sets_known_late_mark) 9167 / 576.
- sets with no closing record (sets_unclosed, R-S5-A3 (v)) 49 on 47 dates / 2 (2022-01-28, 2023-09-01). Whole-sample
  sweeps fall by 12 (buy 7, sell 5); refills 802805 on both codes.
- rf_unclosed 0 / 0 (R-S7-1 has no real case on A); rf_count_late 1 / 0; rf_count_late_mark 0 / 0.
- sw_bad, rf_bad, rf_nc_set, nc_set_windows 0 / 0.
- qi_b2_invalid 0 / 0; qi_b2_wide_extra 0 / 0 (R-S7-2 newly invalidates no instant).
DC3 r3 (dc3.py d63c0e8d4fc6ee9f unchanged, DataCounts/dc3_counts_r3.json): byte-identical to r2 (sha256
c253bb0c9eaa9753), 0 changed bucket cells. Coarser than the tree comparison: on those 5 dates the counters differ at some
marks, but none is a day-session bucket edge, and the whole-day totals are equal.

FixCoderA2-1 (for the lead). A refill test that depends on a set with no closing record inside its open interval.
- Text: R-S5-A3 (iii) "counted at max(ts_recv of its own batch end, c_S of every set ...)"; (v) "[quote removed: 19 words]".
- Readings: (a) the test is not counted either (its count time never comes inside the interval), and the set still
  makes its test and opens its refill windows and span (R-S3-E11's test unchanged), only counts withheld; (b) count
  it at its own batch end (reads a set that may still grow: not causal); (c) count it as not computable.
- Choice: (a). Why conservative: nothing is counted before every record it depends on has arrived, as (v) treats the
  set itself. It can arise only when the A record shares the set's ts_event. Count: rf_unclosed 0 on the 319 dates.
  RULED R-S7-1: (a) accepted. No code change.
FixCoderA2-2 (for the lead). R-S5-B2 when a side's value is 0 by the change rule.
- Text: R-S5-B2 "at every state that enters either minimum"; F10.7 "[quote removed: 18 words]".
- Readings: (a) no minimum is taken on that side, so none of its states enters one; (b) the states since that change
  must also have M_ZL defined.
- Choice: (a), the ruling's words. (b) is counted (qi_b2_wide_extra).
- RULED R-S7-2: OVERRULED, (b) with the state before the change kept out. Code changed (b6c0249d60c7). Count:
  qi_b2_wide_extra 0 on the 20 B3 dates and on the 319 dates.
FixCoderA2-3 (note). R-S5-A2's sentence "every refill test in that span ... is not computable" vs R-S3-E88 (ii) "no
computable sweep at p matches": A keeps R-S3-E88 (ii) (FixCoderA-2 (a) as accepted). No real case (nc_set_windows 0 on
the 319 dates, FixCoderA; 0 again on b6c0249d60c7). RULED R-S7-3: accepted. No code change.
R-S7-4 (checked, A agrees, no code change). `wall_is_open` is true at 12:05:00 and false at 12:06:00 on all 4 early-close
dates (2020-12-24, 2021-11-26, 2022-11-25, 2023-11-24, each excluded as cme_holiday_or_early_close); closed decision
minutes 12:06-12:57, 52 per date, 208 in total, on the program calendar's 816 trade dates
(work/FixCoderA2_scratch/check_r_s7_4.py, no market data). Hand-built test on a 12:05 close in tests/test_feat36_rs5.py.
FixCoderA2-4 (for the lead; report-only, changes no feature value). What qi_b2_wide_extra counts.
- Text: restart note "a report-only count of the instants this ruling newly invalidates".
- Readings: (a) every instant the overruled reading passed; (b) those whose denominator is not 0, since a 0/0 instant was
  already invalid before the ruling.
- Choice: (b), the note's "newly". qi_b2_invalid counts every instant R-S5-B2 and R-S7-2 invalidate, 0/0 included. Both
  counts are 0 on real data, so the choice changes no reported number.

## R-S9 fix (FixCoderA3) (lead session 10, 2026-11-04, written 2026-11-04 18:27 MST)

Rulings applied to pipeline A (reports/stage_e36_protocol_readings.md lines 425-427): R-S9-5, R-S9-6, R-S9-7. R-S9-8 and
R-S9-9 pinned, no code. Code: feat36.py only; code_sha12 b6c0249d60c7 -> bf1ff5ecb006 (a rebuild is the lead's call). Tests:
tests/test_feat36_rs9.py, 15 cases. Edits, each marked in the code:
- `_outputs` (feat36.py:824-827): `zl_wok` is `o_ok[wall_at]` AND `inst_iv[wall_at] >= 0`, so a closed wall minute has no valid
  mid for any consumer (R-S9-7).
- `F09_USES_O`, `stale_at_closed_wall`, `_closed_wall_f09` (:1392-1424), called in `features_day` (:1521) before the flags.
  Open rows return at once. Closed rows: L1.1-L1.6, L1.8, L2.7-L2.9 invalid (R-S9-6); L2.1-L2.3 invalid if ZS is stale at t,
  L2.4-L2.6 if ZM is, L1.7 if either is (R-S9-5). Windows and closes stay on the mapped mark (R-S9-9).
- Comments only at `sigma_zl` and `l13_fit`; their code reads the masked `zl_wok` unchanged.

FixCoderA3-1 (for the lead; no value changes on real data). What counts as fresh at a closed wall minute.
- Text: v1.1:94 "[quote removed: 20 words]"; R-S3-E02 "the open-time
  axis maps windows, not stamps"; R-S5-A4 "a closed-time update is a skipped-time state".
- Readings: (a) pass-1's `zs_wbok`, `zm_wbok` at i (FD2Trace section 5), which a bar stamped in closed time makes true, with
  S(t) then either the mapped mark's older close (the defect R-S9-5 removes) or that closed-time bar's close (a skipped-time
  state); (b) only a bar on the axis counts: the root is fresh only at t = mark p + 1 min with a bar in slot p.
- Choice: (b). It computes nothing from a closed-time bar, so it is the conservative side under rule 8.
- Real data: (a) and (b) agree, because no bar is stamped at or after 12:05 on the half days (FD2Trace section 3, K3). On a
  synthetic date with bars after the halt A would be invalid from 12:07 where a wall-clock reading is not. B was not read.

FixCoderA3-2 (for the lead; no value changes on real data). The mask sits in pass 1, not in each consumer.
- Text: R-S9-7 "a closed wall minute has no valid mid"; CodeRead_Feat SF1 fix (a).
- Readings: (a) mask `zl_wok` in `_outputs`; (b) a new `wall_open` key tested in `sigma_zl` and `l13_fit`.
- Choice: (a): no consumer can miss it, no new key, hand histories in the existing tests stay valid. Consequence: `l13_fit`'s
  id test (:1155) no longer sees a closed minute's ZL id, which is right, since no fit sample sits there.

FixCoderA3-3 (for the lead; no value changes on real data). `l13_fit`'s bar id tests (:1156-1157) still read closed minutes.
- Text: R-B3-F5 "a fit sample that carries another id"; R-S9-7 "Bars are not touched".
- Readings: (a) leave them; (b) mask them too, which needs an open-time key on pass-1 tables or hand histories.
- Choice: (a): fit invalid rather than fitted is the conservative side, and at 12:06 `wb` holds the 12:04 bar, the same one the
  open 12:05 sample holds, so the test cannot fire on a closed minute alone unless a closed-time bar of another id exists.

R-S9-7 (iii): consumers of a wall-minute book state in A.
| file:line | uses | closed minutes |
|---|---|---|
| feat36.py:1095-1096 sigma_zl | zl_wraw2, zl_wok, zl_wiid | out, through zl_wok |
| feat36.py:1155 l13_fit id test | zl_wok, zl_wiid | out, through zl_wok |
| feat36.py:1161, 1168 l13_fit samples | zl_wok, zl_wraw2 | out, through zl_wok |
These three are the only readers of the wall fields (grep of work/pipeline/*.py). No Dbar-type reference exists in A: grep for
dbar and depth statistics finds none in feat36, lab36, cost36, build_*.
Instant reads at a decision row (mapped mark, not the wall fields):
| feat36.py zc, l13, ol30, gap (O at p) | zl_raw2, zl_ok | invalid at closed rows, `_closed_wall_f09` |
| feat36.py:1437-1439 C.3, C.4; :1493 F10.7 | zl_spread, zl_touch, qi | invalid at closed rows, wall_is_open (R-S5-A4) |
Windows (R-S9-9, out of scope, listed for the check it asks for): day_series ref_aofi*, ref_sw15, ref_arf15, ref_lam, ref_v15;
F10.8's second marks. I found no closed-time update inside them: the counters take open-time records only and marks are states
as of the mark; the R-S9-9 pin puts a closed-time trade in and the windows do not move.
Downstream of sigma only, reading no book state for it: build_features36.py:211 (_day json), lab36.py:552 (barrier),
search36.py:317, select36.py:428.
Label side, not edited (brief): per-row as-of reads lab36.py:453, :644, :782, :893 do not run or do not count on excluded dates
(lab36.py:449, :782; the early-close dates are excluded, P1.4 (ii)); lab36.py:724-725 mid_move is filled on excluded dates but is
reported only, at trade rows. cost36.py:215, :228, :435 read fills per trade at an instant given by the caller; cost36 has no
excluded-date test of its own and I did not trace its callers' dates. None of these pools a state into a reference.

Step 4: sigma_ZS, sigma_ZM. No closed minute enters either pool on the real early-close dates; no code change.
- `sigma_bar` (feat36.py:1113) reads only the strict `ws*` fields (bar stamped w - 1 min). The w - 2 min fallback feeds `wb*`, which
  only L1.3 reads, and its closed sample has now left through zl_wok.
- Hand axis, close 12:05, bars on the axis only (both roots): 68 closed wall minutes, ws true at 0, wb true at 1 (12:06); 210
  sigma intervals, 0 with a closed end, so (12:05, 12:06] already leaves.
- Real data, from files already on disk, not recomputed: no bar at or after 12:05 on the 3 half days (FD2Trace K3); wb true at one
  closed minute on each of the 4 dates (CodeRead_Feat lines 42-43), which implies ws true at none.
- The code has no open-time test here: on the same hand axis with bars stamped 12:05..13:12, ws is true at 68 of 68 and the pool
  takes 278 intervals, 68 with a closed end. That path is empty on these dates. For the lead to rule; not changed.
