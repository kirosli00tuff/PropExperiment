# PipelineRecheck (Stage E.36 B7 re-check; PipelineRecheck-FableXHigh, fresh context)

Lead session 11, 2026-11-05. Times from `date` with TZ=America/Vancouver, which this machine prints as MST (the readings
file prints the same). Started 01:03:53, report written from 01:17:50. Brief: briefs/brief_PipelineRecheck.md. Scratch:
review/recheck_scratch/Pipeline/ (flags_recount.py and .out, pytest_A_rs9.log, pytest_B_s9.log). I wrote none of the
code and had not reviewed it before. No edit under work/pipeline/, work/implB/ or the readings; no build; compare_b3.py
not run; LT8 recompute r5a and LT1 r5a were running throughout and were not touched. `free -m` available 6.3-10.7 GB;
every run at nice 10, one process at a time.

## Verdict: GO, conditional

Conditions, in the brief's own terms:
1. The long leak tests LT1, LT7 and LT8 (running now) meet the targets in work/B4_leakage.md; the lead reads them.
2. The four SHOULD FIX items below are closed before the readings file is hashed. Every one is a record item (a
   ruling line or a wording); none needs a code change or a rebuild.
3. The MathRecheck result on R-S11-6's 21 crossed updates is ruled at the B7 close, as R-S11-6 already says (SF3).

Counts: BLOCKING 0, SHOULD FIX 4, NOTE 14.

Why GO: every R-S9 and R-S11 ruling in the brief's list is the reading the binding order supports (findings N1-N8);
both implementations carry each one and nothing else moved (B3_agreement "Run r5": cells outside the ruled list 0 on
both sides; r5 synthetic reproduces r4 exactly); the production trees show the R-S9-7 mask on disk (my own count,
N3); the FD2 finding re-derives from the flag columns on both label trees (N9); the two new test files pass and pin
hand values written independently of the code (N12); and "0 cells" in r5full, r5 and r5labfull means what the lead will
say, within the coverage limits stated in N13.

## SHOULD FIX

SF1. N-C1's confirmation sentence is about code that does not exist. Readings line 433: "[quote removed: 21 words]" What is on disk: cost36.py
has no production caller anywhere under work/ (grep of every .py for `import cost36` / `from cost36`: only
pipeline/tests/test_cost36.py:29); search36.py, run_search36.py and select36.py import no cost module and contain no
latency, 0.300 or P6.4 reference (grep); the only `0.3` hits are protocol section 0.3 citations (search36.py:33, 393;
select36.py:9). The P6.4 variants run "after the test list is hashed" (protocol v1.1:487; prompt D2 lines 246-248, E1
271), i.e. in Part E, after the freeze whose last sentence is "From here the pipeline does not change". So the runner
is future code. Fix: reword line 433 as a condition the Part E runner must meet (it takes each trade's exit decision
tau from the frozen label rows, E33:K07, and never calls a barrier search or an m0 rule through cost36; cost36's
`limit_px` orientation, CodeRead_Lab N-C2, is asserted by that runner), and say under which rule that runner is
written (a logged amendment to the frozen pipeline, or a script hashed with the finalists file). Lead's decision.

SF2. Two synthetic-only A-vs-B divergences are known and not ruled. (a) sigma_ZS and sigma_ZM with a bar stamped in
closed time: R-S9-7's last sentence asked the fixers to report "for the lead to rule". They did: B drops every bar
stamped in closed time (barsB36.py:40-41; test_rulings_s9.py::test_n15_pin_no_closed_minute_enters_the_sigma_zs_or_zm_pool),
while A's `sigma_bar` (feat36.py:1113-1118) reads the strict `*_wsok` fields with no open-time test, and FixCoderA3
step 4 (FeatureCoder_readings.md:485-486) states that on a hand axis with bars stamped 12:05..13:12 A pools 278
intervals, 68 with a closed end: "For the lead to rule; not changed." No R-S11 line rules it. Real data: none (my count
on A's production _p1 for the 4 early-close dates: zs_wsok and zm_wsok true at 0 of 68 closed marks; B3Full: sigma_zs,
sigma_zm unchanged on 0 dates), so no rebuild. (b) MathReview N6: on an FD2 date A always prepends the previous trade
date's records (build_features36.py:171), B only when both dates share the ZL front (dayB36.py:117-130); no FD2 date
has such a roll (r5full 0 cells decides the realised data). Fix: one ruling line each, so the freeze names the case
the two codes disagree on and which side the protocol takes (for (a), B's: a bar stamped in closed time is not "a bar
usable under rule B" at any open mark, the reading FixCoderA3-1 (b) already applies to staleness).

SF3. N-L1 is now more than a note, and "Other NOTEs: no change" (line 433) no longer describes it. The line's own check
("updates_crossed_or_locked_good summed over the 796 _excl files is 0") was found wrong for that field (R-S11-4: it
counts the loaded stream, 39,885) and was replaced by B's session count, which is not 0: R-S11-6 reports 21 crossed
good updates on 6 dates, says "N-L1's 'should not occur' fails on these dates", and defers the size to MathRecheck
("The result is ruled at the B7 close"). Until that ruling is on disk the item is open. Not BLOCKING: E33:L03 (the
literal text, inherited under R-0) keeps the row, both codes agree on every label cell of the 796 dates (r5labfull),
and what is pending is a count of rows whose price lookup lands on a crossed state. Fix: the ruling MathRecheck's list
leads to, written before the hash, and line 433 amended to point at R-S11-4/-6 instead of "no change".

SF4. Housekeeping before the hash (PipelineReview SF2, still open by design; MathReview N7). The readings file is
DRAFT (line 3) and line 388 still reads "(further coder readings to be filled)". Two numbers to correct while at it:
R-S9-9's "on up to 80 OOF dates" is an upper bound; the reference history is the same 20-date window as sigma's, so
the copies reach exactly the 78 OOF sigma dates (18 + 20 + 20 + 20; 2020-12-24's window holds two burn-in dates;
B3_agreement "R-S9-7: sigma_zl on 78 dates"). R-S9-7's effect sentence names C.6, L2.7-L2.9 and the TB barrier; two
more consumers move through the same _day value and should be named: the L1.3 fit (ii) (l13 changed on 38 dates, 37
with a feature row) and P8 G5's volatility terciles (search36.py:813 `vol_terciles` from `tables.sigma_zl`, loaded at
317/341-345; select36.py:428). Then FINAL, hash.

## NOTE: the rulings (focus 1 and 2)

N1. R-S9-5 (staleness at wall t). Supported: v1.1:94 ("stamped earlier than t - 2 min is stale at t"), G3 v1.1:370-371,
R-S3-E02 ("with the wall clock ... the open-time axis maps windows, not stamps"). Conservative: it only invalidates.
A fixed: feat36.py:1397-1402 `stale_at_closed_wall` (fresh only at t = mark p + 1 min with a bar in slot p),
1415-1424 applied per root (L2.1-L2.3 for ZS, L2.4-L2.6 for ZM, L1.7 for either), before the family flags (1521). B
unchanged (barsB36 `at_wall`, stale when stamped before t - 2 min; FixCoderB4: "R-S9-5 ... change nothing in B").
FixCoderA3-1 (b) "only a bar on the axis counts" agrees with B, whose barsB36.py:40-41 drops closed-time bars, so the
two codes do not diverge here even on synthetic bars (A's test_a_closed_time_bar_does_not_make_a_root_fresh pins it).
Moved: A 2,550 cells at i = 212-262 of the 3 half days, every new value 0 (B3_agreement); B 0 cells there. Excluded
dates only.

N2. R-S9-6 (O(t) undefined at a closed wall minute). The literal lines are v1.1:85 ("as of u") and :392 ("O(u) is the
ZL mid"), which read alone give FD2Trace's R1 (B's old value). The lead reads them as defined for states the protocol
admits and applies R-S5-A4's principle ("a closed-time update is a skipped-time state, and FD3a keeps such states out").
That is a rule-8 choice on a point the text leaves open (FD2Trace section 3: "The lead rules between R1 and R3"), and
R3 is the one that computes nothing from a closed-time state. I accept it. Both codes: A feat36.py:1392-1393
`F09_USES_O` (the 10 columns: L1.1-L1.6, L1.8, L2.7-L2.9) and 1413-1414; B dayB36.py:223-226 (`ok &= m_open` in
`_instant`, FixCoderB4-1 (a): one mask, four readers inherit). Moved: 30 cells each at i = 211 (the 25 of K2 plus L1_3
on 2021-11-26 and the flags), both now 0 (B3_agreement). L1.7 and L2.1-L2.6 stay at i = 211 on both (they use S, M or
volumes, not O; R-S11-3), excluded dates only.

N3. R-S9-7 (the closed-time state leaves sigma_ZL and the L1.3 fit). Supported once R-S9-6 holds: E.32:60-62 "with
valid mids at both ends" and E33:F31's purpose ("keeps sigma and Dbar free of 68 copies of a halt state"; its data
premise failed on ZL, CodeRead_Feat SF1). Conservative in rule 8's sense: states leave a pool, nothing is imputed.
Reach, checked by my own grep rather than the fixers' lists:
- A readers of the wall-minute fields (`zl_wraw2`, `zl_wok`, `zl_wiid`, `wall_ns`) in every production module:
  feat36.py:1095 (sigma_zl), 1155 and 1161-1168 (l13_fit: id test and samples), 1389 and 1402 (wall_is_open and the
  staleness test, which read `wall_ns` as a clock), build_features36.py:239 (`t_ns` of the row, a clock). The mask is
  built once at 827 (`o_ok[wa] & inst_iv[wa] >= 0`), so the three readers cannot drift apart (FixCoderA3-2 (a)).
- B readers of `m_mid2`/`m_ok`/`m_spread`/`m_depth`: dayB36.py:226-233 (the fields and C.3/C.4 inputs),
  featB36.py:57 (sigma_zl), 110-114 (fit_l13), 164-167 (family_c, also masked by m_open from R-S5-A4), 195-196
  (_f09_inputs: o_ok_t, c_ok_t). Nothing else reads them. The lattice samples (`_lattice`, `axis.wall`) yield open
  instants or an interval end only (FixCoderB4 table; CodeRead_Rest B1 "need no change").
- Readers of sigma_ZL downstream of the _day json: build_features36.py:211 (writes it), lab36.py:547-552/601/774 (the
  TB barrier), build_labels36.py:114-129 and build_labB36.py:137-211 (sigma source into the labels and _excl),
  search36.py:317, 341-345 (loaded per OOF date), 813 (G5 terciles), select36.py:428-430 (terciles). All downstream
  of the rebuilt _day; both label trees were rebuilt against their own feature tree's _day (B3_agreement 484, 576).
- No Dbar-type reference exists in either tree (grep for dbar/depth statistics: none; FixCoderA3, FixCoderB4 agree).
- Label-side per-row as-of reads (lab36.py:453, 644, 782, 893; labB36.py:231-444) at a closed minute happen only on
  the 3 OOF half days, all P1.4 (ii) excluded; cost36 has no caller (SF1).
On disk (my count, counts only): A's production _p1 for 2020-12-24, 2021-11-26, 2022-11-25, 2023-11-24: 68 closed wall
marks, zl_wok true at 0 of them, 211 true in all (08:35..12:05), 210 sigma intervals, 0 fit-ok samples at closed marks,
zs_wsok/zm_wsok at closed marks 0; two regular controls (2021-11-16, 2023-06-21): 0 closed, 279, 278. B's production
dayraw/a7a3cff0a685 for the same 4 dates: m_ok at marks 211..278 = 0, m_ok total 211, 210 intervals, m_open at 211..278
= 0; control 2021-11-16: 68, 279, 278, 68. The numbers in the ruling check: 12:06-13:13 is 68 marks; 08:35..12:05 is
210 intervals of 278; 78 dates = 18 + 20 + 20 + 20; +0.14% to +0.62% is B3Full's +0.143477% to +0.616257%, none
negative (fewer forced zeros raise the SD). The labels moved where 2 x barrier crosses an integer (T15 10 parquets,
T30 12; B3Full step 5). Two consumers missing from the effect sentence: SF4.

N4. R-S9-8 with R-S9-11 (c), and R-S11-2. R-S9-8 (b) is rule 8's reading (L1.4 is a difference of L1.1 values;
zC30(t - 5) is the value as known at t - 5; FC19 at that instant finds no bar on D usable). A had it (feat36.py:1281
`seg_cont[b]` at the lagged mark, 1420); B fixed: featB36.py:243-244 (`ok_b5 &= raw["lag5_fc19"]`), dayB36.py:46,
194, 265-283 (`_lag5_fc19`: for each root a bar stamped on D at or before u - 1 min, u the lagged instant; ZL's bar
must carry D's front, FixCoderB4-3). Moved: B 13 cells (L1_4 8, C_11 5) at i = 0 of the 8 FD2 dates, now 0; A 0 cells
there. R-S11-2 (a), the less strict side: I do not object. "Usable" is rule B's word (v1.1:91: "[quote removed: 19 words]"); "stale" is G3's word (v1.1:94, 370-371), and G3 names ZS
and ZM only; so (b) is not a second reading of FC19's text but a ZL staleness test no line has. The ZS and ZM samples
keep their staleness test at the sample (featB36.py:244 `_sample_ok(..., "osm")`). The choice is logged against rule
8's default, as rule 8 requires, and A's reading agrees with it (FD2Trace K1: A "needs a bar of D's at that mark");
r5full shows 0 cells on the 8 dates. Rows it could touch beyond i = 0..4 (i = 5..30 with no bar of a root on D by
then) do not occur (FD2Trace s5_out, FixCoderB4-4).

N5. R-S9-9 (windows at closed marks map to the halt; effect sentences corrected). The record supports it: ruling sheet
E18 (readings_ruling_sheet.md:339-345, "[quote removed: 18 words]", accepted under R-S3-AGREE), E33:F30 ("a closed t maps to the last open mark") and F31 ("only windows and
their sample points use the mapped mark"), E.32:66-67 ("over the minute marks 08:35-13:13 of the 20 trade dates").
The correction is right: R-S3-E17 (readings 224-225) and R-S5-A4 (314-315) said "no trailing reference", and both codes
pool the 68 copies (MathReview F1 verified sbar_15 exactly; A feat36.py:988 `day_series` with `ps = map_pos[:N_REF]`;
B featB36.py:80-96 `references`). Size: 339.546 / 337.554 = 1.00590, so 0.59% (MathReview's "0.7%" was the rounding
the ruling corrects); 68 / 5,580 = 1.22%; reach 78 OOF dates, not "up to 80" (SF4). Vbar's copies land on rows
i = 211..262 of those 78 dates, which are search rows (C.5); disclosed in the return is the right place. Both codes agree
(r5full) and both test files pin it (A test_window_references_at_a_closed_mark_equal_the_12_05_window_r_s9_9; B
test_e_pin_window_references_at_a_closed_mark_equal_the_1205_window, with the Obar_5 arithmetic including the 68
copies). Scoping R-S9-7 (iii)'s "Dbar-type" to book states is F31's own distinction.

N6. R-S9-3 (full label store before C1). Sound as far as the record goes, and it says so ("limited to the record").
P1.2 and RULES36 rule 4 forbid statistics and fits, not values on disk; INTERFACE36 3.2 and inherited E.33 R-L12 are
departed from, and the ruling names the departure. The C1 safeguard (re-hash against the manifest under the frozen sha,
rebuild otherwise) is the right one. Two things to add: R-S11-5 extended the same standing to B's 796-date tree
(2f79e9945403), and a second A tree with the same code sha but the older sigma source exists on disk
(D/labels_superseded_s9/04a866e75225; B3_agreement 576, "the only manifest key that differs is sigma_source"), so the
C1 hash check must include `sigma_source`, not the code sha alone.

N7. R-S9-10 (silent feed gap). Sound: SF-L1's fixes (1) and (2) are met by a counts-only scan (gaps.csv sha256 in the
ruling), the 15-minute trigger is not reached on any non-excluded date (max 207.248 s on 2023-06-21), no date has 0
updates (so N-L2's stop is not needed on the fixed 796 dates), and the label text stands (E.32:335: a record-free
stretch is not "marked bad"). Fix (3) was optional and is not taken. No code change is right.

N8. R-S9-11 (readings recorded). (a) OFI's left edge is E.33 FA-1/B-WIN-1 inherited under R-0 (E.33 readings 291-300,
688-697), not a rule-8 choice, and both codes share it (r5full); (b) the junction instant as the earlier interval's end
(E33:F01) with the measure-zero A/B difference decided by the realised data; (c) as N4; (d) R-B3-F2 as both codes read
it (MathReview N2: the conservative one); (e) fill times as instants u + L; (f) R-S8-1 confirmed by MathReview N3 and
PipelineReview N3. Nothing to object to.

## NOTE: the FD2 finding, N-C1, the earlier reports, the tests, the agreement evidence

N9. Focus 3, recomputed. recheck_scratch/Pipeline/flags_recount.py rebuilds the 164 rows from the causes alone (i = 0
on the 8 FD2 dates; i = 211..262 on the 3 half days) and finds the set equal to s1_diff.tsv's 164 (date, i) pairs. It
then reads only `i`, `row_ok`, `entry_ok` from both label trees. Result (flags_recount.out): rows present per label
164 / 119 / 29 / 164 / 119 (F15, F30, F60, T15, T30; a label's rows stop at 277 - h); row_ok true 0 and entry_ok true 0
in every label on A (04a866e75225) and on B (2f79e9945403); and every row of the 8 dates, all 263 per date, is row_ok 0
and entry_ok 0 in all five labels on both trees. Reach from those rows: training rows are `row_ok` rows of the training
dates (search36.py:373-376; LGBM's inner blocks 515-516), the logit scaler is fitted on those rows (501), entries need
`entry_ok` (636), the reported-only items take `row_ok` rows (734); so no cell of the 164 rows enters a fit, a scaler, a
trade or a report. What does reach later dates from these dates is not a row but the pass-1 history: the closed-time
book states (now out of sigma and the fit, N3), the open-time states of the excluded dates (in sigma and the fit by
design, as history), and the window references at the 68 closed marks (R-S9-9's copies, N5).

N10. Focus 4, N-C1: see SF1. Within the frozen tree the property holds vacuously (no caller of cost36; no barrier logic
outside lab36.py 547-552, 601 and labB36); as a statement about the P6.4 runner it is a condition, not a confirmation.

N11. Focus 5, every BLOCKING and SHOULD FIX item of the five reports, with what closes it:
- PipelineReview SF1 -> R-S9-3 (closed, N6). SF2 -> open by design until the hash (SF4). N1-N7 are notes; none needs
  a change (N4's optional E02 plant not taken; fine).
- CodeRead_Feat SF1 -> R-S9-7; feat36.py:824-827, 1093-1096, 1160-1161; rebuilt bf1ff5ecb006 (closed, N3). N1 ->
  R-S9-9 (closed). N2 -> R-S9-11 (a). N3 -> R-S9-8 and R-S11-2. N6 -> the records_zl > 0 check (816 of 816, B3Full).
  N4, N5, N7, N8 notes, no change.
- CodeRead_Lab SF-L1 -> R-S9-10 (closed, N7). N-L1 -> R-S11-4, R-S11-6: OPEN pending MathRecheck (SF3). N-L2 -> R-S9-10
  ("no date has 0 updates"; the raise not added, acceptable on fixed data). N-C1 -> SF1. N-C2 -> a condition on the
  Part E runner (SF1). N-L3..N-L9, N-B1..N-B5, N-C3..N-C7: notes. N-L5 (`lt2_span_violations` literal) stays a reader
  note: compute_label raises whenever the count is non-zero.
- CodeRead_Rest B1 -> R-S9-6, R-S9-7; dayB36.py:223-226; rebuilt a7a3cff0a685; on disk by my count (closed, N3). S1 ->
  R-S9-9, no code change, disclosed (closed, N5). S2 -> R-S9-8 fix on disk, featB36.py:243-244 and dayB36.py:265-283,
  tests test_d_* (closed, N4). N8 (F10.8 at closed rows a copy of 12:05): excluded dates only; nothing to do. N14 (B
  re-sorts a ts_recv decrease and counts it): the counter `ts_recv_decreases_sorted` (labB36_book.py:86-89) is not
  persisted in B's _day counts or _excl (my scan of the 816 _day and 796 T15 _excl files finds no such key), so it is
  not verifiable from disk; labB36.py:98 raises on a non-monotone Updates.t and the labels agree on 796 dates, so no
  action. N15 -> confirmed by B's test and my count (SF2 is about A's side). N9, N13: notes.
- MathReview F1 -> R-S9-9 (closed). N1 -> R-S9-11 (b). N2 -> (d). N3 -> (f). N4 -> (e). N6 -> SF2 (b). N7 -> SF4.
"Other NOTEs: no change" against the notes themselves: N-L1 is more than a note now (SF3); N-C1 is a condition (SF1);
the rest are notes. One unruled reading in the fixers' lists: FixCoderB4-L2 (an open wall instant after 08:30 can read
a state formed in the pause when no record has arrived since the reopen; the same on both codes; the protocol's
literal "as of u"). It changes nothing between A and B and is not a rule-8 choice in the ruling's sense; one line
acknowledging it would close it.

N12. Focus 6, the tests. Run targeted at nice 10: pipeline/tests/test_feat36_rs9.py 15 passed in 1.50 s
(01:14:37-01:14:38); implB/tests/test_rulings_s9.py 14 passed in 1.33 s (01:14:43-01:14:45); logs in the scratch
folder. Hand values independent of the code: A's sigma cases pin the population SD from (n, s1, s2) sums written in the
docstrings (5,492 intervals, 32.5, 90.75, with the +3 of (12:04, 12:05] kept and (12:05, 12:06] gone whatever it
holds), the L1.3 case an exact linear relation (a = 1, b_S = 0.01, b_M = 0.02, sd_e = sqrt(552 x 4 / 763)), the L2
cases the bar pattern (k % 7, k % 11), C.5 and the references by count; B's cases use their own `_c`, `_z`, `_clip`
and arithmetic (the 2 x 2 balanced fit with b_S 0.06, b_M 0.055, sd_e 1 tick; sigma from 229 changes), on the real
calendar's 2021-11-26 early close, 2021-07-06 / 2021-07-02 FD2 pair and 2021-11-16 regular date. A's cases build their
axes with build_axis (a synthetic early-close and a synthetic FD2 axis), not through cal36's real-calendar path; that
path is covered by tests/test_feat36.py:114 and by the production compare. Not exercised by any test or compare: (i)
the TB barrier moving with sigma (only the A-vs-B label compare and B3Full's integer-crossing arithmetic); (ii) A's
`l13_fit` id tests at closed minutes (FixCoderA3-3 (a)); (iii) A's `sigma_bar` with a closed-time bar (SF2 (a)); (iv)
R-S11-2's (a)-vs-(b) difference (a ZL bar present but older than u - 2 min keeps L1.4 valid): no test on either side
pins it; (v) per-cell validity agreement between A and B (N13); (vi) the synthetic calendar of B4 holds no early-close
or FD2 date (B4_synth r5), so the plants never reach R-S9-5 to R-S9-9.

N13. Focus 7, what "0 cells" means. r5full: 796 OOF dates, rows joined 209,348 = 796 x 263 (every row on both sides),
46 columns = every column of both feature parquets (my schema read: identical column sets), the 43 features within G7
(1e-9 relative, 1e-12 absolute), date and t_ns exact, NaN cells 0 on both; _day: 816 common dates, 22 shared keys, 0
outside G7, refs.lam_med inexact within G7 on 519 dates, segment partition equal. r5: the 20 B3 dates, all five labels
(20 columns each = every column of both label parquets, identical sets; integers, booleans and y exact; the six float
columns within G7), features, _excl mapped fields, _day: 0 mismatches. r5labfull: all five labels on 796 dates, rows
joined 209,348 / 197,408 / 173,528 / 209,348 / 197,408 = 796 x (263 - h), 0 rows with a mismatch, 0 of 3,980 tables;
_excl count fields all agree, exclusion_reasons text differs on 25 pairs (both exclude; A lists 'after_roll_day' too).
So "0 cells" means: two independent implementations of the same readings give the same value for every feature and
label cell of every OOF row, within G7. Outside what compare_b3 compares: per-feature validity (invalid is stored as 0
and only the family flags are compared, so a valid 0 and an invalid 0 agree; FD2Trace found one such cell under the
old code, L2_4 on 2023-11-24 at i = 211); B-only _day keys (invalid_rows per column, counts, f10_counts, oof) and A's
n_history; the _excl sigma_zl and barrier fields (not in EXCL_MAP, compare_b3.py:91-110; the sigmas agree through
_day); the engine (search36, select36, run_search36 exist on A only; their checks are B5's proofs and ProofVerify,
not B); and the long leak tests, pending. Nothing that enters a search row is outside the compare except the engine
itself.

N14. Numbers in the brief re-derived: 164 = 3 x 53 + 5; 2,588 = 13 + 25 + 2,550 (FD2Trace); 5,580 = 20 x 279; 210 =
12:05 - 08:35 in minutes; 68 = marks 12:06..13:13; 78 = 18 + 20 + 20 + 20; 0.59% from 339.546 / 337.554.

## What I read, and what I did not

Read by section: the brief; RULES36; prompt lines 180-200, 244-250, 268-273; readings 182-272, 276-441 and the
header; protocol v1.1 lines 85-100, 177-190, 317-325, 356-376, 384-392, 405, 417-422, 487-495; E.32 60-63, 66-67,
285-297, 335-337; E.33 readings 60-83, 291-306, 649-700, 751-768; readings_ruling_sheet.md 336-348; DECISIONS V43, V50,
V51, V55, V56, V58 by grep for anything on sessions, sigma, windows or labels (none; they are scope decisions);
feat36.py 815-830, 1080-1130, 1150-1175, 1385-1430, 1470-1527 and every grep hit listed above; dayB36.py 40-50,
185-235, 260-290, 315-326; featB36.py 50-80, 105-120, 160-170, 190-200, 235-260, 275-285; barsB36 and labB36_book by
grep; search36.py 370-380, 498-518, 632-640, 730-738 and its sigma loads; select36.py by grep; cost36.py by grep;
compare_b3.py 91-110 and its column constants; both test files whole; FD2Trace_report.md whole; s5_flags.tsv whole;
FeatureCoder_readings.md 423-486; FeatureCoder2_readings.md 387-456; B3_agreement.md 484-619; B4_synth.md 466-494;
B4_leakage.md whole; r5full.md, r5.md, r5labfull.md headers, summary lines and the _day section head; PipelineReview
30-115; CodeRead_Feat 25-140; CodeRead_Lab 27-165; CodeRead_Rest 44-158; MathReview 170-238.
Not read: PipelineReview 116-194, the CodeRead coverage and edge-case tables, the LT scripts, lab36.py and labB36.py
beyond the grep'd lines, bookB36.py, B3_agreement before line 484, the readings files outside the R-S9 sections, the
r5 tables row by row, the E.32 and E.33 documents beyond the cited lines, INTERFACE36. I did not re-derive any feature
or label value (the brief's focus 3 flag counts only); I did not run compare_b3.py; I did not read any label value or
statistic. `data.holdout status` was not run (outside the brief; the lead runs it).

Written Thu Nov  5 01:20:20 MST 2026 (from `date`; the machine prints MST for TZ=America/Vancouver).
