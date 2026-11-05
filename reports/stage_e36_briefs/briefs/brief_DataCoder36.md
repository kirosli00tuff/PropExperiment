# Brief: DataCoder36-OpusXHigh (Stage E.36 B1 infrastructure: guard, loaders, calendar, data tests)

You are a worker (Opus 5.5, xhigh) for the E.36 lead. Do not spawn workers; do not ask questions: decide
conservatively, log it, continue. A leak or a silent data error makes every later number worthless.

## Read first (by section)
- reports/stage_e36_briefs/RULES36.md and INTERFACE36.md (all; they bind you)
- Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3 (clock, front, ticks, book, bars, rule B), P1 (all:
  P1.1 files, P1.2 allowlist, refusals and the three record-drop rules, P1.4 trade dates and exclusions, P1.5 the
  firewall rules 1-10), P3.6 rules 3 and 5, P4 G2 (segments), C.7, C.10, C.15, P4.1 LT6, LT9, LT10, LT11 (fronts),
  LT13 (clock)
- E.32 protocol reports/stage_e32_discovery_protocol.md 0.3 (lines 46-81) and P3.6 rule 3 (in lines 309-345): the
  release calendar (seven report types, the two E.31 calendar files with sha256 and parse rule, NOPA rule dates,
  asserted counts)
- reports/stage_e34_data_facts.md sections 1, 2, 4, 5, 7; reports/stage_e34_exposure.md section 6
- E.33's frozen code as your model: reports/stage_e33_briefs/work/pipeline/guard33.py, data33.py, cal33.py and their
  tests; reports/stage_e33_briefs/briefs/brief_DataCoder.md (deliverables); E.33 readings lines 1-213
  (reports/stage_e33_protocol_readings.md; INTERFACE36 section 0)
- reports/stage_e34_briefs/work/DataFacts-SonnetHigh/guard34.py (bar allowlist shape)

## Deliverables (REPO/reports/stage_e36_briefs/work/pipeline/, tests in pipeline/tests/)
1. guard36.py, a copy of guard33 with the allowlist changed (P1.2, firewall rule 1). Allows only: the 39 Z3 ZL MBP-1
   files and the 39 Z4 definition files of manifest 09396842... (P1.1); the 117 bar files of
   reports/stage_e36_briefs/bar_files_e36.sha256 (verify each file's sha256 against that list on first open in a
   process and refuse on mismatch); E.33's ZL split store derived/e33/split/ZL (that folder only, not derived/e33
   whole); the P3.6 release calendars (sha256-pinned, as guard33 pins them); the program calendars
   (data.calendars.grains, data.cme_calendar, data.hist_calendar); and DERIVED e36. It keeps every guard33 refusal
   (data/sealed/ and the sealed originals; ZL, ZS, ZM trade dates 2017-05-01..2020-11-30 and on or after 2024-03-01;
   record ts_recv before 2020-11-30T22:00:00Z; derived_unsealed_files.tsv and its files; reports/stage_e31_briefs/
   work/pilot/runs/) and adds: Z1 (ZM MBO) and Z2 (ZS MBP-1) files; E.31's Z1 split store; every derived/e33 path
   other than split/ZL (split/ZS, features, labels, search, proofs, implB included); data/vendor/databento/rolls/*;
   reports/stage_e20_briefs/pages/ZL/fred_PSOILUSDM.csv; every other root's market data; ~/.cache/propexp_*; .env.
   On import it raises if `databento` is already in sys.modules, else sets sys.modules["databento"] = None so any
   later `import databento` fails. CLI `dry-check`: guard33's four probes, a ZL ohlcv-1m name in 2020-11, an E.33
   results folder (derived/e33/search), derived/e33/split/ZS, a Z2 file, a CL bar path, .env, the FRED csv, a rolls
   file and `import databento` must all be refused, plus a positive control (the first Z3 file allowed); print each
   line verbatim; exit 0 only if every probe behaves. LT6 tests (tests/test_guard36.py): one test per refused class,
   plus allowed cases.
2. data36.py with the INTERFACE36 section 4 API. load_zl_raw reads E.33's split store per date (np.load; never the
   whole store), checks the window (data33._check_window logic), returns ts_recv order (count and report ts_recv
   decreases on 3 dates). drop_records applies P1.2 rules (1)-(3) exactly: (1) F_SNAPSHOT (32) or F_BAD_TS_RECV (8);
   (2) ts_event < 2020-11-30T22:00:00Z or ts_recv - ts_event > 86,400 s; (3) instrument_id != cal36.zl_front(D).
   load_bars_raw decodes the ohlcv-1m files with zstandard + databento_dbn or numpy (NEVER `import databento`),
   caches per month under DERIVED/bars/<root>/ with source sha256, returns D's bars by ts_event in D's window.
   zl_definitions decodes the Z4 files the same way (keep the ZL records), caches under DERIVED/defs/ with source
   sha256 and a manifest. Tests in tests/test_data36.py (drop rules on synthetic records: LT9's unit part).
3. cal36.py with the INTERFACE36 section 4 API. Fronts: zl_front(D) = the ZL.v.0 id for D in the Z3 symbology
   (measure31.instrument_on, as cal33 does); bar_ids(root, D) = the set of instrument_ids on D's bars. excluded(D)
   (P1.4): (i) a ZL roll date (ZL front differs from the previous trade date's; measure31.roll_reasons applied to ZL)
   and the trade date after it, (ii) early-close and scheduled late-open dates (measure31.calendar_reason); print
   counts by reason. segment_id(D) (P4 G2): maximal runs of trade dates on which the ZL front and the ZS and ZM bar
   ids are all unchanged; a date whose bars carry two ids for a root is a front change of that root; print the count
   of such dates per root (ZL, ZS, ZM bars). releases(D): E.32 rule 3 word for word for the discovery dates (reuse
   cal33's release code; R = 11:00 CT for NOPA; assert the counts and raise on any other). limits(D): the ZL front's
   last definition record with ts_recv <= 08:30:00 CT on D (one as-of pass in ts_recv order, state carried across
   files and dates; UNDEF_PRICE or 0 -> None; count None dates). expiry_trade_dates(D), monday_or_after_closure(D),
   jja(D), tick(root) (E.31's checked_tick with the ZS/ZL fix; ZL must be 10,000,000 and USD 6.00 a tick).
   grid_ns(D, h) is a pure function of the date (no guard, no data). Tests in tests/test_cal36.py, including LT10
   (previous trade date of 2020-12-01 refused or none) and LT13 (grid count 278 - h for h in 15, 30, 60 on every
   ordinary trade date of 2020-12-01..2024-02-29 AND of 2017-05-22..2020-11-30 from the grains calendar alone,
   across every CST/CDT change; no market data of the test window is read).
4. Real data counts (no outcome): (a) LT9 real drop counts by rule over all 816 dates (each record under every rule
   it meets, plus the total; the overlap of rules 1 and 2 visible) -> reports/stage_e36_briefs/work/LT9_drops.md;
   (b) the G6 clock report: per month the median, p1 and p99 of ts_recv - ts_event for ZL MBP-1 ->
   reports/stage_e36_briefs/work/G6_clock_report.md; (c) the exclusion counts by reason, the segment count, the
   bar-id change dates per root, the release counts and the limit-None dates -> reports/stage_e36_briefs/work/
   DataCoder36_progress.md. Run these at nice 10 with at most 2 processes (one month or one date at a time).

## Boundaries
No features, labels, models (other workers'). Never read implB/. Write a progress file early
(reports/stage_e36_briefs/work/DataCoder36_progress.md) with the API status, because five coders poll it and code
against your module names; land guard36.py and data36.py first, cal36.py next.

## Return
Paths, a summary of at most 200 words (dry-check result, drop counts, exclusion counts, segments, release counts,
tests passed), what is unfinished, and reports/stage_e36_briefs/work/DataCoder36_readings.md.
