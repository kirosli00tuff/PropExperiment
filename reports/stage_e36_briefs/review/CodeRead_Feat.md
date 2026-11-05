# CodeRead_Feat (Stage E.36 B7, second pass; CodeRead-FableXHigh, fresh context, 2026-11-04 15:17-15:40 MST)

Brief: reports/stage_e36_briefs/briefs/brief_CodeRead.md. Modules: work/pipeline/feat36.py (1,485 lines, sha256
f29af27c0551...) and work/pipeline/build_features36.py (371 lines, 4c4df2776529...); code_sha12 of the pair =
b6c0249d60c7, equal to the production feature tree DERIVED/features/b6c0249d60c7 (816 _p1, 816 _day, 796 parquet).
Every function of both files was read line by line (coverage table at the end). Standard: protocol v1.1 0.3-0.5,
P1.2-P1.4, P4 (355-446) read in full; E.32 0.3 (46-81) and P4 G5-G7, C (383-411); the lead rulings the code cites
(readings file 126-175, 190-230, 254-330, 361-383, 411-421); E.33 appendix F30/F31 (649-674), cited by R-B3-FD1/FD2;
ruling sheet E18 (340-345); INTERFACE36. First pass (PipelineReview.md 11-30, 170-188) not repeated. Not read: implB/,
FD2Trace_report.md (a grep for "FD1" surfaced its name and five lines; I did not open it, to keep this read
independent of the sibling trace). Rules kept: no code edited, no tree built, compare_b3.py not run, at most 2
processes at nice 10, no label value or statistic; on real data one count-only script
(review/code_read_scratch/Feat/closed_minute_counts.py, output .out) on the production _p1 tables of the four
early-close dates. Tests run: tests/test_feat36.py, test_feat36_rs3.py, test_feat36_rs5.py: 67 passed, 12 s.

## Verdicts

- feat36.py: GO for the freeze, conditional on the lead deciding SF1 (a ruling or a code change; either closes it).
- build_features36.py: GO.

Counts: BLOCKING 0, SHOULD FIX 1, NOTE 8.

## Findings

### SHOULD FIX

SF1. sigma_ZL pools closed-time states on early-close dates (feat36.py:1080-1094 `sigma_zl`, fed by
`_ZLStream._snap` 792-796, which records the as-of book at every wall minute whatever its open interval; the same
states reach `l13_fit` 1150-1164 through `zl_wok`).
Protocol: v1.1:95-99 sigma_X(D) "as E.32 0.3"; E.32:60-62 "[quote removed: 20 words]"; R-S5-A4 (readings 309-315): "[quote removed: 28 words]"; E33:F31 (E.33 readings 668-674): sigma's mids are instant states as of the wall minute, and
those minutes "leave sigma" only because "[quote removed: 19 words]" in E.33's ZM MBO data.
What the code does: `_snap` writes `o_ok[q] = cur_ok` at the 279 wall instants with no open-time test; `sigma_zl`
uses `zl_wok[1:] & zl_wok[:-1] & same iid` and so takes every interval whose two end states are two-sided good
books, open or closed. On ZL MBP-1 the book is NOT cleared at the 12:05 halt. Counts (production _p1, script above):
on each of 2020-12-24, 2021-11-26, 2022-11-25, 2023-11-24 (the four early-halt dates of cal36's calendar): 68
closed wall minutes (12:06-13:13), 68 of 68 with `zl_wok` True, 68 sigma intervals ending at a closed minute, 67 of
them zero changes and 1 (12:05, 12:06] whose 12:06 mid is as of records after the 12:05:00 halt instant (closed time
under R-S7-4). `zs_wbok`/`zm_wbok` are True at one closed minute (12:06, from the 12:04 bar via the w - 2 min
fallback), so one L1.3 fit sample per early-close date also sits in closed time (`l13_fit` 1155). 78 of the 796
OOF dates carry an early-close date in their 20-date history (script count).
Failure scenario: on those 78 dates sigma_ZL(D) is the population SD over ~5,560 changes of which 67 are forced
zeros and 1 is read from closed-time records: a downward bias of roughly 0.6% (sqrt(1 - 68/5560)), constant within
D. sigma_ZL enters C.6, the L2.7-L2.9 normaliser, and, through _day/<D>.json, the label builder's TB barrier (P3.4,
INTERFACE36 3.1) and P8 G5's terciles. No look-ahead (the states lie on prior dates) and the size is small, hence
not BLOCKING; but it contradicts the principle the lead wrote in R-S5-A4, it is invisible to every A-vs-B
comparison (FullCompare r3: every shared _day key equal, so implementation B pools the same states), and it is the
one place where E33:F31's data premise fails on this instrument.
Fix (lead's choice): (a) code: in `sigma_zl` (and the `ok` mask of `l13_fit`) require the wall minute to lie in an
open interval of its date, e.g. store a `wall_open` boolean in `_outputs` from `inst_iv[wall_at] >= 0` and AND it
into `zl_wok` before pooling (the same mask could serve `_wall_bars`'s wb fallback); then rebuild _day for the 816
dates and re-hash; both implementations change together; or (b) a ruling in the readings file that sigma_ZL reads
the as-of wall state at closed minutes (the literal E.32:60-62 "as of u"), correcting E33:F31's premise, with the
counts above recorded and the effect on the TB barrier named. Test that would fail on the wrong code: none.
`test_sigma_zl_pools_valid_changes_over_20_dates_by_hand` (test_feat36.py:263) builds its history with a hand `okm`
mask and no closed minute; `test_axis_early_close_maps_closed_minutes_to_the_halt` (:114) tests the axis only;
`test_instants_after_an_early_halt_are_invalid_r_s3_e17` (rs3:243) tests C.3/C.4/F10.7 only.

### NOTE

N1. Window references at closed wall minutes repeat the halt window (feat36.py:988 `day_series`, `ps =
map_pos[:N_REF]`; protocol E.32:66-67). Counts: 69 wall minutes map to the 12:05 mark on each early-close date; no
NaN in ref_aofi5/15/30, ref_sw15, ref_arf15, ref_lam at the 68 closed minutes; ref_v15 at every closed minute equals
its value at the halt minute. This is ruled: ruling sheet E18 (340-345, accepted under R-S3-AGREE: "[quote removed: 18 words]") and E33:F30/F31 ("windows on the mapped
axis"). Recorded here because the effect statements of R-S3-E17 (224-225) and R-S5-A4 (314-315), "no trailing
reference", read as if excluded dates contributed nothing; they contribute 68 copies of one window to Obar_k, sbar_15,
rbar_15, the lam60 median and Vbar (C.5, 52 grid minutes 12:06-12:57) of the following 20 dates. The readings file
should say so in one line next to E18 so a later reader does not take E17/A4's wording as the rule. No code change.

N2. OFI's first term inside a window uses a predecessor outside it (feat36.py:599-605, 928-931). Protocol v1.1:431
"sum over consecutive good two-sided ZL book updates in (t - k, t] of e_n": the term e_n of the first update inside
(t - k, t] is computed against update n-1 at or before t - k. The code's cumulative counter attributes e_n to update
n's ts_recv, so the pair straddling the window's left edge counts; the other reading (both updates inside) drops
one term per window. The code's reading is standard OFI, E.33's (B-WIN-1/FA-1, inherited under R-0) and shared by
both implementations, so no comparison tests it. Test pinning the edge: none (`test_ofi_terms_...` :193 has every
predecessor inside its window). Record as a reading if not already (I found no entry naming the left edge).

N3. L1.4's lagged term on an FD2 axis (feat36.py:1420 `d.zc(p - 5, 30)` with 1281 `a < n_prev and not
seg_cont[b]`). At i = 0..4 on the 8 single-interval dates (2021-07-06, 2021-11-26, 2022-07-05, 2022-11-25,
2023-07-05, 2023-11-24, 2023-12-26, 2024-01-02) the lagged window ends at a previous-date mark where `seg_cont` is
False by construction (1069-1072), so L1.4 is invalid there while L1.1 at t can be valid. Protocol L1.4 "zC30(t) -
zC30(t - 5 min)" (v1.1:406) leaves open whether zC30(t - 5) is the value as known at t - 5 (code) or as known at t.
The code takes the stricter side (R-B3-F5's "validity at t never depends on a bar after t" is satisfied either way).
At most 5 rows x 8 dates. If the lead's intended reading is "as known at t", the fix is `win_ok` taking the row's
mark for the segment test. Test: `test_segment_continuity_needs_evidence_of_each_root_on_d` (:572) covers
`seg_cont`; none covers the lagged term at i < 5.

N4. A bridging set's test point still enters `tp_recent` (feat36.py:708-717: the append at 711 precedes the
`sets_bridge` return at 715-717). A later refill test within 100 ms takes that set's `comp` as a dependency
(`_rf_dep` 572-581); when `comp` is None (the set is the stream's last ts_event run) the refill test is dropped as
`rf_unclosed`. Reachable only at the end of a date's stream (closed time), so no window holds it; the stat counts
it. Consistent with R-S5-A3 (iii) "or whose test point lies within the 100 ms before it". No change needed; noted
because the docstring at 565-571 does not say bridging sets are included.

N5. F10.9's T_b(p) and D_b(p) at an interval boundary (feat36.py:446-447, 507-511). `_cr_pair` is called only for
pairs inside one open interval and one id, but `_trade` adds every T record of the batch to `tbb`/`tba` whether or
not it lies in open time. A batch whose records straddle 07:45:00.000 or an open instant has its pre-boundary
decreases dropped and its pre-boundary fills kept, so max(0, D - T) is smaller. A batch is one exchange event
(microseconds); no real case is plausible, and the error is toward 0. Record only.

N6. Empty or short streams are accepted silently by feat36 (feat36.py:423-428, 431: with 0 records every instant is
snapped at the initial state, `records` = 0, no error). The builder's DONE info carries `records_zl` and the drop
counts (build_features36.py:186-192), which is where a 0 must be caught. A date with no ZL records would yield a
_day with sigma null and a parquet of all-invalid rows without any raise. Suggest the lead's LT11/flag-0 report
include `records_zl == 0` as a hard check; no code change required for the freeze.

N7. Dead or unreachable branches, all harmless: `idchg` (feat36.py:435-437, 943, 968) can never fire inside a date
because data36.load_zl's drop rule 3 leaves one instrument_id per date, so "an F10 window spanning two ZL ids" is
guarded only across the FD2 concatenation (where it can fire and is correct); `_snap`'s `k < 0` (799) is unreachable
for second marks (every sec lies in an interval); `_batch_end`'s `if not o: continue` (635) is unreachable because a
candidate needs a window of its own interval (549, 554). `win` (928-931) would wrap on a negative index; the guard is
`build_axis` 160-161 (at least 120 marks before 08:35) and `lam60_at` 965, not `win` itself.

N8. Checked and found equal to the text (beyond the first pass's list): `ofi_e` 187-199 is v1.1:431 literally;
`SideQI` 203-283 implements F10.7 with undefined = -inf/+inf so a change from undefined is an increase (bid) or a
decrease (ask) (v1.1:433), the tie at exactly u - 1 s (R-S5-B1, R-S9-1), the zero-side state check (R-S7-2) and
R-B3-F2's pre-open rule; `set_test_points` 312-337 and `_eval_set` 678-759 implement R-S3-E11 and R-S5-A3 (i)-(v)
as written at readings 280-301; `_refill_check`/`_batch_end` 530-563, 634-658 implement R-S3-E88 (i)-(ii) as at
254-260; `_cr_close` 664-676 discards a bad batch's dictionaries and counts once, `_cr_pair` 466-493 is v1.1:435's
two decrease cases with T_b keyed by side A/N (bid) and B/N (ask); `bar_tables` 851-890 places the bar stamped m at
the mark m + 1 min, so the 15-bar window at 08:35 is exactly the bars 07:35-07:44 and 08:30-08:34 (v1.1:393-397);
`sigma_bar` uses the strict w - 1 bar (skipped, not filled, v1.1:98); `l13_fit` excludes [R - 2, R + 30] closed at
both ends, fits the centred lstsq with an intercept, a from the means, sd_e = sqrt(SSR/n)/0.01, rank < 3 and sd_e = 0
invalid, 3-date minimum, 10 dates of the previous date's segment; `_DayCalc.c2` is the exact integer 2e9 x (11 O +
2.2 M - S) with the ZM multiple-of-5 check raising; `zc` uses k samples j = 1..k plus C(t), population SD; `ol30`,
`lead_ret`, `gap`, `vrel` match v1.1:407-417 in units and signs; G4's CLIPPED tuple equals v1.1:372-374 exactly and
L1.4/L1.6/L1.8 use the clipped L1.1; `_context` C.1-C.10, C.15 and the family flags match v1.1:383-389; the pending
count mechanism (`_count` 761-767, `run` 454-456) applies counts before the snapshots at the count record's ts_recv;
`r_inst` (375) takes every record with ts_recv <= the instant before the snapshot (ties included); `build_cutoff`'s
LT1 path is consistent with `set_test_points`: a run cut by the cutoff has no closing record and is never counted.
build_features36: `pass1` concatenates the previous date's records and bars on an FD2 axis (171-179), so windows
reaching into that session are populated (the concern I formed while reading `build_axis` alone was unfounded);
`pass2` writes t_ns as the wall decision time and keeps rows t_ns <= cutoff under LT1; manifest and sha logic as
INTERFACE36 3.1; nice 10 and at most 2 processes.

## Edge cases, by function (brief item 3)

- Short session / early close: axis maps closed minutes to the halt mark (R-B3-FD1); C.3, C.4, F10.7 invalid
  there (R-S3-E17/R-S5-A4, `wall_is_open`); F10.8 and every windowed feature take the halt-mark value (rows exist on
  excluded dates only); references: N1; sigma: SF1.
- Scheduled late open / no overnight session (8 dates): FD2 axis with the previous date's day session and records
  (build_features36 137-151, 171-179); F09 windows into it need `seg_cont` (N3); F10 windows run across; the
  previous date's overnight records fall in closed time (iv -1) and are not counted.
- First dates of the store: `history` None-pads; `_complete` False makes sigma, Obar, sbar, rbar, lam median, Vbar
  and L1.3 None (invalid features, flags 0); `prev_zl_front` None makes `seg_cont` all False and `l13_fit` None.
- Lookbacks across dates or segments: none inside a stream except FD2; segment and id rules via `id_runs`,
  `seg_cont`, `bars_one_id`, `win_ok`; sigma and references chain by pooling per-date changes (no change spans dates).
- Empty batches: a batch of one F_LAST record is a book update with no pairs; an empty stream: N6.
- Ties: equal ts_recv records are all applied before a snapshot; F10.7 keeps every tied state (R-B3-F1, R-S9-1).
- NaN or zero denominators: `_div`, `qi_value`, `zc` (sd 0), `ol30` (den 0), `lam_slope` (no regressor variation),
  `_pos` (sigma <= 0), `sd_e` 0, Obar/sbar/rbar/|median| 0: all invalid, never 0-valued-valid.
- A side going empty: one-sided states make OFI pairs bad, CR pairs counted, QI sides 0 with `set_ok` False, a
  sweep when the end state is empty, a not-computable sweep test when the pre-touch is undefined (R-B3-F4).
- Contract roll: within a date impossible after drop rule 3 (N7); across dates by the segment and id rules.

## Coverage table (every function; R = read line by line)

feat36.py: wall_ns R; Axis.iv_of R; regular_intervals R; build_axis R; axis R; _check_order R; _px_defined R;
ofi_e R; SideQI.__init__ R; SideQI.reset R; SideQI.update R; SideQI.value R; qi_value R; _Set.__init__ R;
set_test_points R; _ZLStream.__init__ R; _ZLStream.run R; _ZLStream._cr_pair R; _ZLStream._trade R;
_ZLStream._refill_check R; _ZLStream._rf_dep R; _ZLStream._batch_end R; _ZLStream._cr_close R;
_ZLStream._eval_set R; _ZLStream._count R; _ZLStream._mark_between R; _ZLStream._late_stat R;
_ZLStream._qi_reset R; _ZLStream._snap R; _ZLStream._outputs R; stream_zl R; bar_tables R; _wall_bars R; win R;
zl_mid_ticks R; _window_ok R; lam_slope R; lam60_at R; day_series R; stream_day R; DayInfo (dataclass) R; id_runs R;
seg_cont R; _complete R; sigma_zl R; sigma_bar R; pooled_ref R; l13_fit R; Refs (dataclass) R; build_refs R;
_Row.__init__ R; _Row.set R; _div R; _clip R; _pos R; _DayCalc.__init__ R; _DayCalc.win_ok R; _DayCalc.zc R;
_DayCalc.l13 R; _DayCalc.ol30 R; _DayCalc.vrel R; _DayCalc.bars_one_id R; _DayCalc.lead_ret R; _DayCalc.gap R;
_DayCalc.w R; _DayCalc.wok R; wall_is_open R; _context R; _f09c R; _f09p R; _f10 R; features_day R. (72 of 72.)

build_features36.py: file_sha R; code_sha12 R; out_dir R; _atomic_text R; write_manifest R; b3_dates R;
parse_dates R; history R; day_info R; day_axis R; p1_path R; _stats_json R; pass1 R; load_p1 R; day_json R; pass2 R;
_write_parquet R; set_nice R; _run_pool R; needed_pass1 R; build R; build_cutoff R; main R. (23 of 23.)

Not read: nothing in the two modules. Outside scope and not opened: data36, cal36, guard36 (callers only through
their documented API), implB/, FD2Trace_report.md.

## Scratch

review/code_read_scratch/Feat/closed_minute_counts.py and .out (counts only; run 15:29 MST, nice 10, one process).
