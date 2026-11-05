# DataCoder36 readings (RULES36 rule 8; INTERFACE36 section 0)

Worker: DataCoder36-OpusXHigh. Last updated 2026-10-29 17:23 PDT (America/Vancouver, from `date`). Each entry gives the
protocol line, the readings considered, the choice, why it is the conservative one, and the data it touches. The lead
decides each before the freeze. Inherited E.33 readings are cited in code as `READING E33:<id>`. Applied unchanged:
DG-1, DG-2, DG-3 (strict allowlist, changed per P1.2), DG-4, DG-5, DATA-1, DATA-3, DATA-6, CAL-1, CAL-2, CAL-3, CAL-4,
CAL-5, CAL-6, CAL-7, CAL-8, G6-1 (as one of three columns, see DataCoder36-6).

## DataCoder36-1: bar files for a window part in an unlisted month
- Text (P1.1): "Bars: the ohlcv-1m files ... from range=2020-12-01_2021-01-01 to range=2024-02-01_2024-03-01";
  INTERFACE36 2: "bars of D = bars whose ts_event (bar start) lies in that window" ([D-1 16:00 CT, D 16:00 CT)).
- Readings: (a) also read the previous month's file when D's window starts before the 1st (UTC); (b) read only listed
  files and skip a window part in an unlisted month.
- Choice: both files when both are listed (e.g. 2021-03-01 reads 2021-02 and 2021-03); a window part in an unlisted
  month is skipped. This happens only for 2020-12-01 (window from 2020-11-30T22:00Z; the 2020-11 file is a sealed
  original and refused). Code: data36.load_bars_raw.
- Why conservative: never opens a refused file. Data: the CBOT grain market is closed 16:00-19:00 CT, so no bar
  stamped 2020-11-30T22:00Z..2020-12-01T00:00Z exists; 2020-12-01 is a burn-in date.

## DataCoder36-2: which Z4 records are "the ZL_FUT records"
- Text (P1.1): "ZL definitions: the ZL_FUT records of definition/Z4_ZM_FUT-ZS_FUT-ZL_FUT/"; RULES36 rule 2.
- Readings: (a) asset == "ZL" (outrights F and spreads S); (b) outrights only (instrument_class F); (c) raw_symbol
  prefix "ZL".
- Choice: (a). Code: data36.build_zl_definitions (ZL_ASSET).
- Why conservative: it is the set the parent symbol ZL.FUT names; every consumer reads only the ZL front's own
  (outright) records (limits, C.7 expiry) or the outrights (tick via measure31.definition_rows), so the spreads change
  no value. Data: asset and raw_symbol prefix agree on every record of all 39 files (0 disagreements); 641,345 ZL
  records, 24,538 outright records of 52 outright ids. ZM and ZS records are decoded in passing (they share the files)
  and discarded; only their asset field is compared.

## DataCoder36-3: ZS and ZM ticks
- Text (P0.3): "[quote removed: 25 words]" INTERFACE36 2: "read ticks from
  cal36.tick / the definitions, never hard-code a different value".
- Readings: (a) ZS and ZM ticks from their definition records (not allowed: only ZL_FUT records are on the allowlist,
  and E.33's definition cache lies under derived/e33, refused); (b) P0.3's stated values, checked against the bars.
- Choice: (b): tick("ZS") = 250,000,000 (0.25 c/bu, ZS quoted in cents), tick("ZM") = 100,000,000 (0.10 USD/short
  ton); tick("ZL") = 10,000,000 from the ZL outrights via measure31.checked_tick (USD 6.00 check). tick() raises unless
  every open, high, low and close of the root's 39 bar files is a multiple of its tick.
- Why conservative: no forbidden record is read and a wrong unit would fail the bar check. Data: 0 off-tick prices for
  ZL (733,593 bars), ZS (786,583) and ZM (679,988), x 4 prices each.

## DataCoder36-4: segments (P4 G2) and the ZL bars
- Text (P4 G2): "[quote removed: 51 words]".
- Readings: (a) key = (ZL front, ZS bar ids, ZM bar ids); (b) add the ZL bar ids to the key and to the two-id rule (L1.7
  uses ZL bar volumes); for a two-id date: (i) break at D only, (ii) break at D and at D+1 (D its own segment).
- Choice: (b) with (ii): a new segment starts at D when (ZL front, ZS ids, ZM ids, ZL ids) differs from the previous
  trade date's, or when any root's bars carry two ids on D. Code: cal36._segments.
- Why conservative: more boundaries, never fewer. Data: no root's bars carry two ids on any of the 816 dates; the ZL bar
  ids equal the ZL front on all 816 dates; 54 segments under (a) and (b) alike. ZS bar-id changes 19, ZM 23, ZL 25.

## DataCoder36-5: the bounds of drop rule 2
- Text (P1.2): "(2) records with ts_event before 2020-11-30T22:00:00Z or with ts_recv - ts_event above 86,400 s".
- Readings: strict or inclusive at 2020-11-30T22:00:00Z and at 86,400 s; treatment of an undefined ts_event.
- Choice: drop iff ts_event < 2020-11-30T22:00:00Z or ts_recv - ts_event > 86,400,000,000,000 ns (the words "before"
  and "above"). ts_event is int64 in E.33's split, so an undefined uint64 ts_event (2^64 - 1) reads as -1 and is
  dropped by rule 2. Code: data36.drop_masks; synthetic edges in tests/test_data36.py.
- Why conservative: follows the words; the undefined case is dropped. Data: see LT9_drops.md (DF34 found 0 undefined
  ts_event).

## DataCoder36-6: record sets of the G6 clock report
- Text (P4 G6): "[quote removed: 17 words]".
- Readings: all records; without F_SNAPSHOT / F_BAD_TS_RECV (E33:G6-1); the records kept after the P1.2 drops.
- Choice: all three columns (median, p1, p99, counts above 1 s and below 0), kept first. Report only; changes no rule.

## DataCoder36-7: data/sealed/ whole
- Text (P1.2): "It keeps every guard33 refusal: data/sealed/ and the sealed originals"; guard33 refused
  data/sealed/SOY_test_v1 only.
- Choice: refuse every path under data/sealed/ (both spellings). Why conservative: a superset of guard33's refusal.

## DataCoder36-8: the discovery manifest copies
- Text (brief 1): refuse "Z1 (ZM MBO) and Z2 (ZS MBP-1) files"; guard33 read all four identical manifest.json copies.
- Choice: everything under the Z1 and Z2 folders is refused, their manifest copies included; guard36 reads the
  manifest from the Z3 and Z4 copies (both sha256-checked against 09396842...). The manifest's Z1/Z2 entries are
  metadata; E.36 uses only its Z3/Z4 entries, and the dry check's Z2 probe takes a Z2 path from that metadata (no Z2 file
  is opened). Why conservative: no Z1/Z2 path is allowed.

## DataCoder36-9: pinning the bar reference list
- Text (P1.1): the first hashing of the 117 bar files "is the reference, and the list is part of the pipeline freeze".
- Choice: guard36 pins reports/stage_e36_briefs/bar_files_e36.sha256 by its sha256 (1f92c7af...) and refuses if it
  changes; it checks the list's shape (39 files per root, months 2020-12..2024-02 once each) and each bar file's sha256
  on its first check in a process. Why conservative: a changed list or file stops every read.

## DataCoder36-10: rule-B truncation for an arbitrary cutoff
- Text (0.3): "[quote removed: 21 words]"; INTERFACE36 2:
  "its latest bar stamped <= t - 1 min"; 3.1: bars "to those usable at cutoff_ns under rule B".
- Choice: load_bars_raw(root, D, cutoff_ns) keeps bars with ts_event <= cutoff_ns - 60 s (the bar's interval
  [m, m + 1 min) has ended by the cutoff), for any cutoff, minute-aligned or not.
- Why conservative: never keeps a bar whose interval reaches past the cutoff.

## DataCoder36-11: the ts_recv-order check "on 3 dates"
- Text (brief 2): "returns ts_recv order (count and report ts_recv decreases on 3 dates)".
- Choice: load_zl_raw counts decreases on every load (data36.ORDER_LOG, stable sort if any), and the LT9 pass reports
  the count over all 816 dates (a superset of 3). Data: LT9_drops.md, row ts_recv_decreases.

## DataCoder36-12: roll test for the first date (E33:CAL-3 applied to ZL)
- Text (P1.4): "[quote removed: 24 words]"; X rule 9 (no previous-date load for 2020-12-01).
- Choice: as E.33 CAL-3: for 2020-12-01 the previous grains trade date's (2020-11-30) ZL.v.0 mapping is read from the
  first Z3 file's symbology header (metadata of an allowed file; no record of 2020-11-30 is loaded, and
  previous_trade_dates("2020-12-01", n) stays empty). Data: the mapping gives 544759 on 2020-11-30 and on 2020-12-01, so
  no roll on 2020-12-01 (a burn-in date).

## DataCoder36-13: LT13's test-window calendar
- Text (brief 3): "[quote removed: 37 words]".
- Readings: (a) data.calendars.grains only (it covers 2019-05-01 onward, so 2017-05-22..2019-04-30 would be untested);
  (b) data.calendars.grains where it covers, and data.hist_calendar's grains calendar (data/calendars/hist2010/
  grains.json, a program calendar of P1.2) before 2019-05-01. "Ordinary" = a trade date with no holiday or early
  close and no (scheduled) late open (measure31.calendar_reason empty).
- Choice: (b); the two calendars agree on every day of their overlap (2019-05-01..2019-05-31: 0 differences in
  trade-date status or holiday presence). Tested: 807 ordinary dates in the discovery window (816 minus 4 holiday or
  early-close and 5 late-open dates) across 6 CST/CDT changes, and 870 in the test window across 7 changes; grid_ns
  reads no data and calls no guard function (the test replaces them with functions that fail).
- Why conservative: tests the whole test window instead of part of it, and from calendars only.
