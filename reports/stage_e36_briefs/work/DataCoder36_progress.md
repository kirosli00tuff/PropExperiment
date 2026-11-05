# DataCoder36 progress (pipeline A data layer: guard36, data36, cal36)

Updated: 2026-10-29 17:23 PDT (America/Vancouver, from `date`). Status: ALL DELIVERABLES DONE.

Module folder: reports/stage_e36_briefs/work/pipeline/ (put it on sys.path, then `import guard36` FIRST, then
`import data36`, `import cal36`). Names follow INTERFACE36 section 4; functions may be added, never renamed.
Readings: reports/stage_e36_briefs/work/DataCoder36_readings.md (DataCoder36-1..13; E.33 readings cited in code).

## Status
| Module | Functions | Status |
|---|---|---|
| guard36 | check_path, check_date, check_request, check_records, check_reference, `python guard36.py dry-check`, databento block on import; extras: bar_files(root), source_entries("Z3"/"Z4"), verify_source_sha(path), discovery_manifest() | DONE; tests/test_guard36.py (LT6) 102 pass; dry-check rc 0 |
| data36 | load_zl_raw(D, cutoff_ns=None), drop_records(arr, D, front=None), load_zl(D, cutoff_ns=None), load_bars_raw(root, D, cutoff_ns=None), zl_definitions(cutoff_ns=None); extras: window(D), truncate(arr, cutoff, key), drop_masks(arr, front), decode_dbn, MBP1_SPLIT, BAR_DTYPE, DEF_FIELDS, DROP_KEYS, F_* flags, ORDER_LOG | DONE; tests/test_data36.py (LT9 unit part, LT4 order, rule-B cutoff, guard, decode equal to databento_dbn's decoder) 17 pass |
| cal36 | trade_dates, burn_in, oof_dates, previous_trade_dates, day_bounds, ct_ns, grid_ns, zl_front, bar_ids, segment_id, excluded, releases, limits, expiry_trade_dates, monday_or_after_closure, jja, tick; extras: is_trade_date, exclusion_counts, front_change_dates, multi_id_dates, segment_count, front_definition, limits_of, limits_none_dates, release_table, parse_release_lines | DONE; tests/test_cal36.py (incl. LT10, LT11, LT13) 33 pass |

All three test files: 152 passed (`uv run python -m pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests/test_guard36.py ...test_data36.py ...test_cal36.py`, about 10 s). ruff: clean.

## Notes for other coders
- load_zl_raw returns E.33's MBP1_SPLIT (ts_recv, ts_event int64; action/side uint8 ASCII; prices int64 1e-9 units), ts_recv order, no drops. load_zl = load_zl_raw + drop_records.
- load_bars_raw returns BAR_DTYPE (ts_event int64, instrument_id uint32, open/high/low/close int64 1e-9 units, volume int64), ts_event order, bars with ts_event in [D-1 16:00 CT, D 16:00 CT); with cutoff_ns it keeps ts_event <= cutoff_ns - 60 s (rule B). Caches: DERIVED/bars/<root>/<YYYY-MM>.npy + .json (source sha256).
- zl_definitions returns E.33's DEF_FIELDS (26 fields; ts_recv/ts_event int64), every asset "ZL" record (outrights F and spreads S), ts_recv order, read-only. Cache: DERIVED/defs/zl_definitions.npy + manifest + DONE.
- bar_ids(root, D) returns a sorted tuple of ints. grid_ns(D, h) returns int64 UTC ns, 278 - h elements. tick: ZL 10,000,000; ZS 250,000,000; ZM 100,000,000 (1e-9 units).
- drop_records counts keys: records, rule1, rule1_snapshot, rule1_bad_ts_recv, rule2, rule2_ts_event_before_seal_end, rule2_delta_over_86400s, rule3, rule1_and_rule2, rule1_and_rule3, rule2_and_rule3, rule1_and_rule2_and_rule3, total, kept.

## Dry-check (verbatim; reports/stage_e36_briefs/work/DataCoder36/dry_check.out)
```
[sealed test-window path] GuardRefused: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/sealed/SOY_test_v1/data/processed_hist/ext2010h/ZL/ohlcv-1m_ZL_v_0_2010-07-01_2019-04-30_ext2010h.parquet.sealed lies under data/sealed/
[test-window date 2019-03-05] GuardRefused: REFUSED (P1.2 soy test window): date 2019-03-05 lies in the sealed soy test window 2017-05-01..2020-11-30 (ZM, ZS, ZL)
[date 2024-03-01] GuardRefused: REFUSED (P1.2 on or after 2024-03-01): date 2024-03-01 is on or after 2024-03-01
[E.31 runs/ path] GuardRefused: REFUSED (P1.2 E.31 measured outputs): /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e31_briefs/work/pilot/runs/measure31 lies under reports/stage_e31_briefs/work/pilot/runs/
[ZL ohlcv-1m 2020-11] GuardRefused: REFUSED (P1.2 sealed soy test data): /home/kiros-li/Documents/GitHub/PropExperiment/data/vendor/databento/GLBX.MDP3/ohlcv-1m/ZL_v_0/range=2020-11-01_2020-12-01.dbn.zst is the original location of a sealed file (SOY_TEST_MANIFEST.json raw_files)
[E.33 results folder derived/e33/search] GuardRefused: REFUSED (P1.2 E.33 outputs): /mnt/large-storage/market_data/PropExperiment/derived/e33/search lies under derived/e33 outside derived/e33/split/ZL (E.33's labels, features, search, proofs, implB and ZS split are refused)
[derived/e33/split/ZS] GuardRefused: REFUSED (P1.2 E.33 outputs): /mnt/large-storage/market_data/PropExperiment/derived/e33/split/ZS lies under derived/e33 outside derived/e33/split/ZL (E.33's labels, features, search, proofs, implB and ZS split are refused)
[Z2 file (ZS MBP-1)] GuardRefused: REFUSED (P1.2 Z1/Z2 discovery series): /home/kiros-li/Documents/GitHub/PropExperiment/data/vendor/databento/GLBX.MDP3/mbp-1/Z2_ZS_v_0/range=2020-11-30T220000Z_2020-12-31T220000Z.dbn.zst lies under the Z2 folder Z2_ZS_v_0 (ZM MBO or ZS MBP-1; not read by E.36)
[CL ohlcv-1m bar file] GuardRefused: REFUSED (P1.2 other market data): /home/kiros-li/Documents/GitHub/PropExperiment/data/vendor/databento/GLBX.MDP3/ohlcv-1m/CL_v_0/range=2021-01-01_2021-02-01.dbn.zst is market data outside the E.36 allowlist (other roots, other schemas, other months; CL, HO, RB included)
[.env] GuardRefused: REFUSED (P1.2 .env): /home/kiros-li/Documents/GitHub/PropExperiment/.env is an environment file (keys are never read)
[FRED csv] GuardRefused: REFUSED (P1.2 FRED soybean-oil csv): /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e20_briefs/pages/ZL/fred_PSOILUSDM.csv is reports/stage_e20_briefs/pages/ZL/fred_PSOILUSDM.csv
[rolls file] GuardRefused: REFUSED (P1.2 rolls files): /home/kiros-li/Documents/GitHub/PropExperiment/data/vendor/databento/rolls/ZL_v_0_rolls.jsonl lies under data/vendor/databento/rolls/
[import databento] ModuleNotFoundError: import of databento halted; None in sys.modules
[positive control: first Z3 file] ALLOWED /mnt/large-storage/market_data/PropExperiment/data/vendor/databento/GLBX.MDP3/mbp-1/Z3_ZL_v_0/range=2020-11-30T220000Z_2020-12-31T220000Z.dbn.zst
dry-check: 13 of 13 refused; positive control allowed
rc=0
```

## (a) LT9 real drop counts (all 816 dates; full table reports/stage_e36_briefs/work/LT9_drops.md)
records 158,044,028; rule 1 816 (snapshot 816, bad ts_recv 816; exactly 1 per date); rule 2 7 (ts_event before 2020-11-30T22Z 0, delta > 86,400 s 7); rule 3 83 on 14 dates (= DF34 section 5: 83 records on 14 dates); overlaps rule1&2 7 (every rule-2 record is a snapshot record), rule1&3 0, rule2&3 0; total 899; kept 158,043,129. ts_recv decreases on load: 0 over 816 dates (ORDER_LOG empty).

## (b) G6 clock report (reports/stage_e36_briefs/work/G6_clock_report.md)
Per month, kept records: median 0.198..0.513 ms, p1 -1.360..0.124 ms, p99 8.404..31.062 ms across the 39 months. ts_recv - ts_event > 1 s: 1 kept record (324 over all records); ts_event > ts_recv: 230,475 records (= DF34's 230,475). Columns for all records and for records without rule-1 flags (E.33 G6-1) are in the report.

## (c) Calendar counts (reports/stage_e36_briefs/work/DataCoder36/cal36_summary.json, `cal36.py summary`)
- Trade dates 816, burn-in 20, OOF 796 (first OOF 2020-12-30).
- Exclusions (P1.4), 816 dates: {'after_roll_day': 25, 'cme_holiday_or_early_close': 4, 'excluded_dates': 53, 'roll_day': 25, 'scheduled_late_open': 5}; OOF dates: {'after_roll_day': 24, 'cme_holiday_or_early_close': 3, 'excluded_dates': 50, 'roll_day': 24, 'scheduled_late_open': 5}. A date counts under each reason; excluded_dates is distinct.
- Excluded dates (53): 2020-12-22, 2020-12-23, 2020-12-24, 2021-02-22, 2021-02-23, 2021-04-05, 2021-04-06, 2021-04-07, 2021-04-08, 2021-04-09, 2021-04-12, 2021-04-13, 2021-06-21, 2021-06-22, 2021-06-29, 2021-06-30, 2021-07-01, 2021-07-06, 2021-11-22, 2021-11-23, 2021-11-26, 2021-12-16, 2021-12-17, 2022-02-18, 2022-02-22, 2022-04-18, 2022-04-19, 2022-06-24, 2022-06-27, 2022-06-30, 2022-07-01, 2022-07-05, 2022-11-21, 2022-11-22, 2022-11-25, 2022-12-19, 2022-12-20, 2023-02-16, 2023-02-17, 2023-04-14, 2023-04-17, 2023-06-22, 2023-06-23, 2023-07-05, 2023-11-20, 2023-11-21, 2023-11-24, 2023-12-18, 2023-12-19, 2023-12-26, 2024-01-02, 2024-02-22, 2024-02-23.
- ZL front changes (25, each a roll date; LT11 equal to DF34 section 5): 2020-12-22, 2021-02-22, 2021-04-05, 2021-04-07, 2021-04-08, 2021-04-09, 2021-04-12, 2021-06-21, 2021-06-29, 2021-06-30, 2021-11-22, 2021-12-16, 2022-02-18, 2022-04-18, 2022-06-24, 2022-06-30, 2022-07-01, 2022-11-21, 2022-12-19, 2023-02-16, 2023-04-14, 2023-06-22, 2023-11-20, 2023-12-18, 2024-02-22.
- Segments (P4 G2): 54 (also 54 without the ZL bar ids in the key; READING DataCoder36-4).
- Dates whose bars carry two instrument ids: ZL 0, ZS 0, ZM 0. ZL bar ids differ from the ZL front on 0 dates.
- Bar-id change dates ZL (25): 2020-12-22, 2021-02-22, 2021-04-05, 2021-04-07, 2021-04-08, 2021-04-09, 2021-04-12, 2021-06-21, 2021-06-29, 2021-06-30, 2021-11-22, 2021-12-16, 2022-02-18, 2022-04-18, 2022-06-24, 2022-06-30, 2022-07-01, 2022-11-21, 2022-12-19, 2023-02-16, 2023-04-14, 2023-06-22, 2023-11-20, 2023-12-18, 2024-02-22.
- Bar-id change dates ZS (19): 2020-12-23, 2021-02-24, 2021-04-19, 2021-06-21, 2021-06-28, 2021-06-29, 2021-10-29, 2021-12-23, 2022-02-24, 2022-04-21, 2022-06-27, 2022-10-28, 2022-12-27, 2023-02-23, 2023-04-19, 2023-06-20, 2023-10-30, 2023-12-22, 2024-02-26.
- Bar-id change dates ZM (23): 2020-12-18, 2021-02-22, 2021-04-16, 2021-06-24, 2021-06-28, 2021-06-29, 2021-11-22, 2021-12-22, 2022-02-18, 2022-04-18, 2022-06-24, 2022-06-27, 2022-06-30, 2022-11-23, 2022-12-12, 2022-12-14, 2022-12-19, 2023-02-21, 2023-04-17, 2023-06-22, 2023-11-15, 2023-12-18, 2024-02-16.
- Releases (P3.6 rule 3, asserted): {'NASS Acreage': 3, 'NASS Crop Production': 39, 'NASS Crop Production Annual': 4, 'NASS Grain Stocks': 13, 'NASS Prospective Plantings': 3, 'NOPA Monthly Crush (not USDA)': 37, 'NOPA rule date': 2, 'USDA WASDE': 39}; NOPA rule dates 2022-11-15, 2022-12-15; 87 release dates, 86 of them trade dates (84 OOF); not a trade date: 2022-04-15 (Good Friday).
- Limits (P3.6 rule 5): None on 0 of 816 dates (0 OOF).
- C.7 expiry_trade_dates: None on 0 dates, range 14..123. C.10 true on 173 dates; C.15 true on 193.
- Ticks {'ZL': 10000000, 'ZS': 250000000, 'ZM': 100000000}; bar prices off tick {'ZL': 0, 'ZS': 0, 'ZM': 0}.
- LT13: grid 278 - h for h 15, 30, 60 on 807 ordinary discovery dates (6 CST/CDT changes) and 870 ordinary test-window dates (7 changes), calendars only.

## Timings (from `date`)
- 17:02:54 start; 17:12 guard36 landed (tests pass); 17:16 data36 landed; 17:19:01-17:19:41 LT9 + G6 pass over 816 dates (one process, nice 10, 40 s); 17:23 all done.
