# SynthTestCoder (Stage E.36 B4, P4.2 record-level synthetic streams) readings

Worker: SynthTestCoder-OpusXHigh. Every item below is my own choice in test code (tests_b4/synth_*36.py,
oracle_*36.py, run_synth_*36.py, test_synth36_*.py, test_lt5_canary36.py). None changes a builder. The A/B
disagreements I found are the feature coders' readings, not mine; they are listed in work/B4_synth.md section 4
for the lead to rule on.

SynthTestCoder-1 (injection point). Brief: "[quote removed: 24 words]". Readings: (a)
replace only the three shared raw loaders data36.load_zl_raw, load_bars_raw and zl_definitions; (b) also replace
data36._bar_month. Chosen: (b). cal36.tick("ZL"), which build_labels36.day_inputs calls, counts off-tick bar
prices through data36._bar_month (cal36.py:494-507). That function reads the real bar months directly, and under
(a) the synthetic run would read real market data. data36._zl_definitions_cached is also pointed at the synthetic
definitions, as a defensive measure. The lru caches of cal36 and labB36_cal are cleared after patching. Why
conservative: no real market data enters the synthetic run. The builders' metadata stays real: Z3 symbology
headers, the grains calendar and the pinned release files. Code: synth_source36.patch.

SynthTestCoder-2 (dates). The 30 targets (2023-02-10..2023-03-24) and 22 history dates (2023-01-10..2023-02-09)
are real consecutive grains trade dates with their real ZL.v.0 fronts (652024, then 548775 from the 2023-02-16
roll). Both builders therefore run their own calendars, exclusions (2023-02-16 roll, 2023-02-17 after-roll),
releases (2023-02-15, 03-08, 03-15) and DST handling (2023-03-13) unchanged. This is E.33's run_synth_features
practice. test_synth36_streams checks both calendars against the hard-coded lists.

SynthTestCoder-3 (dates outside the generated set). Both builders build their segment and bar-id tables over all
816 dates. In run 1, outside the 52 generated dates load_bars_raw returned empty arrays. B (FeatureCoder2-6)
starts a new segment at every date with no ZS or ZM bars and A does not, so segment numbers differed on 30/30
dates. That was an artefact of the source; real data has bars on every date (data facts 4). Chosen: one stub bar
per root at 08:30 CT on each non-generated date, carrying the synthetic id schedule (ZL: D's real front). After the
change segments agree on 30/30 and no feature changed. Code: SynthLoaders.stub_bar.

SynthTestCoder-4 (TB sigma before the feature builders were final). Both label builders got sigma_ZL = 5.5 ticks
(close to protocol 0.5's 5.52) by each one's own path. A got it through build_labels36.build_date's task "sigma";
B got it through build_labB36's "fixture:<json>" sigma spec. The feature run then rebuilt T15 and T30 with each
implementation's own sigma from its own _day json, using the same two paths.

SynthTestCoder-5 (label hand values). oracle_labels36 is written from P3.2-P3.7 and E.32 P3.2-P3.4. It applies the
inherited readings E33:R-B3-D2 (entry needs a defined M_ZL(t)), L03 (row rule 5 literal: missing side or bad mark;
crossed or locked allowed), L04, L05 (planned exit bounds the entry fallback: FH t + h, TB t + L + h), L07 (marked
exit at 13:20:00), L08, L09, L10 and R-L10 (TB row rules over [t, t + 2L + h]), and L20 (release edges closed).
Scope: rows whose whole span lies inside a planted window. Not computed: w. TB side outcomes are skipped where an
entry fallback fired.

SynthTestCoder-6 (F10 hand normalisation). A and B differ in the trailing references Obar_k, sbar_15 and rbar_15
by reading (B4_synth.md 4.1 and 4.3). The F10 plant check therefore compares the hand window statistic with
feature x each builder's own reference, and reports both reference sets. lam60 is checked against each builder's
own |median|; the medians agree within G7. Readings considered: (a) one hand reference under one reading, which
would put the A/B reading dispute into the plant check; (b) each builder's own reference. Chosen: (b). It keeps the
plant check about the window mechanics; the references are compared in 4.1.

SynthTestCoder-7 (F09 hand values). S(u) and M(u) are the closes of the bar stamped u - 1 min. sigma_ZS and
sigma_ZM count an interval only when both end marks have such a bar of one id. The L1.3 samples need O defined
and both fresh bars, and exclude release marks [R - 2, R + 30] (closed). A segment is keyed by (ZL front, ZS ids,
ZM ids), and a two-id date is its own segment. On the plant windows and their history dates (no missing
day-session ZS or ZM bar, no two-id day session) the other "usable bar" readings give the same values. The result:
hand sigma and L1.3 equal both builders on all 3 plant dates.

SynthTestCoder-8 (LT5). "the label shifted by one step" = one grid minute back, LEAK(t) = y(t - 1 min). This is
E.33's T-LT5, inherited under R-0. The canary replaces F10_1 in pytest tmp folders only.

SynthTestCoder-9 (generator semantics; no protocol value depends on them). MBP-1 records are generated as
per-order events (A/C/M at the touch or deeper; deeper records leave the top unchanged). Each batch has one
ts_recv and one ts_event, except the planted rule-2 record. Snapshot-flagged records are A records carrying
F_SNAPSHOT | F_BAD_TS_RECV, one per date (data facts: 848 of each flag, identical counts). The post-fill size
reduction is placed on the T record in 35% of trades, on a later C or M record of the batch in 57%, and in a later
batch in 8%. 13.7% of T records carry side N. ZL bars are built from the kept front T records by ts_recv minute.
