# Stage E.36 shared interface (lead, 2026-10-29)

Every E.36 coder works from this file, reports/stage_e36_briefs/RULES36.md (binding) and protocol v1.1
reports/stage_e34_zl_protocol_v1.1.md ("P<n>"; P1-P8 are identical to v1.0). The ZL protocol writes many rules "as E.32
Pn.m": then the E.32 protocol reports/stage_e32_discovery_protocol.md (sha256 c4ffb9d7...) applies word for word after
the mirror substitutions of P0.4 (ZM -> ZL as traded leg, ZM MBO book -> ZL MBP-1 book, f 0.528 -> 0.880, F1 -> F09c,
F2 -> F09p, F3 -> F10, F4 -> none, sigma_ZM -> sigma_ZL, 300 -> 200 configurations, ...). The protocol governs; this
file fixes only what the protocol leaves to the run stage (file layout, names, module split). Report any conflict.

## 0. Inherited readings (lead reading R-0)
E.33 resolved many ambiguities of the E.32 text. For every rule the ZL protocol inherits from E.32, E.33's lead readings
and rulings in reports/stage_e33_protocol_readings.md lines 1-213 (sha256 da58c77f..., frozen in E.33's pipeline
freeze) apply after P0.4's substitutions, unless (a) the ZL protocol states the rule in full (its text governs), or
(b) the reading concerns an item absent here (ZM MBO book and queue, F3.4, F3.8, F4, FH05, ZS or ZM books). When code
applies one, cite it: `# READING E33:<id>`. The appendix (lines 214-2030) holds the coder readings those rulings
decide; read an entry there only when a ruling cites it. New readings get IDs `<Role>-<n>`.

## 1. Paths
- REPO = /home/kiros-li/Documents/GitHub/PropExperiment
- Pipeline A (production): REPO/reports/stage_e36_briefs/work/pipeline/ (flat modules; unit tests in pipeline/tests/).
  Owners: guard36.py, data36.py, cal36.py (DataCoder36); feat36.py, build_features36.py (FeatureCoder = Coder-A
  features); lab36.py, build_labels36.py (LabelCoder = Coder-A labels); search36.py, run_search36.py, select36.py
  (SearchCoder); synth36.py, run_proofs36.py (ProofCoder, later); cost36.py (StatsCostCoder, later); tests_b3/,
  tests_b4/ (TestCoder, later). Each coder edits only its own files; report needed changes to another's file.
- Implementation B (independent second implementation, B2): REPO/reports/stage_e36_briefs/work/implB/. Owners:
  FeatureCoder2, LabelCoder2.
- Lineage separation (B2 independence). B may import from pipeline/ ONLY guard36.py and the raw loaders of data36.py
  (load_zl_raw, load_bars_raw, zl_definitions), and may read E.33's implB/ code (its lineage). B never opens any other
  file under E.36 pipeline/, nor E.33's feat33.py, build_features33.py, lab33.py, build_labels33.py, cal33.py. A never
  opens E.33's or E.36's implB/. Both may read E.31's library and E.33's readings, INTERFACE.md and briefs.
- E.31 library (P1.2 allows it): REPO/reports/stage_e31_briefs/work/pilot/ (measure31, measure31_core, mbo_book31,
  canary_check31, stats31_core). Import; never copy-edit; never open pilot/runs/. measure31's DBN reader imports the
  `databento` package: never call it (guard36 blocks that import; RULES36 rule 3).
- Large outputs: DERIVED = /mnt/large-storage/market_data/PropExperiment/derived/e36/ with subfolders features/,
  labels/, implB/, bars/, defs/, proofs/, search/, b3/, b4/, probes/, dc/. Nothing large goes into git.
- Read-only data stores: E.33's ZL split derived/e33/split/ZL (816 .npy, 79-byte E.33 MBP1_SPLIT records, verified
  by DataCheck: reports/stage_e36_briefs/work/DataCheck_report.md); bar files pinned by
  reports/stage_e36_briefs/bar_files_e36.sha256 (117 files, the P1.1 reference list).
- B3 dates: reports/stage_e36_briefs/b3_dates.json (20 OOF dates, fixed by rule before any computation).

## 2. Conventions
- Clock: every record's time is ts_recv (int64 ns UTC). Ordering, look-backs and as-of lookups use ts_recv only. A
  record is known at u iff ts_recv <= u. ts_event is read only by the P1.2 drop rules, as the trade-set key of F10.10
  and F10.11, and by count reports (G6, LT8).
- CT = America/Chicago (zoneinfo, DST-aware). Trade date D = ts_recv in [D-1 16:00 CT, D 16:00 CT); bars of D = bars
  whose ts_event (bar start) lies in that window.
- Decision minutes: index i = 0..262 for t = 08:35:00 CT + i minutes on D. G_h(D) = {i : 0 <= i <= 277 - h} (13:12 - h):
  263, 248, 218 minutes at h = 15, 30, 60 (278 - h; LT13). Grids are built per date in CT.
- Labels: F15, F30, F60 (fixed horizon h = 15, 30, 60), T15, T30 (triple barrier, vertical h = 15, 30).
- L = 1.000 s; f = 0.880 ZL ticks per round trip (Topstep USD 5.28 / USD 6.00). ZL tick 0.01 cents/lb = 10,000,000 in
  Databento's 1e-9 price units = USD 6.00. ZS tick 0.25 cents/bu, ZM tick 0.10 USD/short ton (read ticks from
  cal36.tick / the definitions, never hard-code a different value).
- Bar timing (P0.3 rule B): at decision time t the last usable bar of a root is its latest bar stamped <= t - 1 min;
  a root whose last bar with volume > 0 is stamped earlier than t - 2 min is stale at t. The saved schema page
  reports/stage_e36_briefs/pages/databento_schemas_ohlcv.md (sha256 c2bb1b93...) says a bar's ts_event is [quote removed: 16 words]
- Feature columns: the protocol IDs with "." replaced by "_", float64, in this order (43):
  C_1..C_13, C_15 (14; C.14 does not exist), L1_1..L1_8 (F09c), L2_1..L2_9 (F09p), F10_1..F10_12 (F10).
  Sets: S_crush = C + L1 (22), S_prop = C + L2 (23), S_book = C + F10 (26), S_pool = all 43.
- Trade-date lists: the 816 regular grains trade dates 2020-12-01..2024-02-29; the first 20 burn-in; 796 OOF (P1.4).

## 3. Files
### 3.1 Feature table (FeatureCoder; FeatureCoder2 writes the same schema under DERIVED/implB/features/)
DERIVED/features/<code_sha12>/<YYYY-MM-DD>.parquet, one file per OOF date (all 796; excluded dates included). Columns:
`date` (str), `i` (int16, 0..262), `t_ns` (int64 UTC ns of the decision time), then the 43 feature columns.
<code_sha12> = the first 12 hex of the sha256 of the concatenated feature code files (manifest.json lists each file
with its sha256). Day statistics: DERIVED/features/<code_sha12>/_day/<YYYY-MM-DD>.json for all 816 dates with at least
`sigma_zl`, `sigma_zs`, `sigma_zm` (ticks of each root, P0.3; null when undefined), `fronts` ({"ZL": front id from
the Z3 symbology, "ZS": [bar ids of D], "ZM": [bar ids of D]}), `segment` and the L1.3 fit (`l13`: a, b_S, b_M, sd_e,
n_dates, or null when invalid). The label builder and the selection read sigma_zl from here (TB barrier P3.4; P8 G5
terciles). The builder accepts `cutoff_ns` that truncates ALL inputs at that instant (ZL MBP-1 and definitions at
ts_recv <= cutoff_ns; bars to those usable at cutoff_ns under rule B), for LT1.
### 3.2 Label and outcome table (LabelCoder; LabelCoder2 writes the same schema under DERIVED/implB/labels/)
DERIVED/labels/<code_sha12>/<LABEL>/<YYYY-MM-DD>.parquet, one file per (label, OOF date), one row per i in G_h(D)
(every grid minute; on a date excluded by P1.4 every flag is false). Columns:
- `i` (int16), `t_ns` (int64)
- `entry_ok` (bool): the entry rules hold at t (P3.6 rules 1-4, 6, the limit-proximity part of rule 5, the ZL book at
  t has both sides and is not bad, D not excluded)
- `row_ok` (bool): the row is kept (P3.6 all rules incl. the locked-book row rule; P3.7 valid M_ZL(t))
- `y` (int8; 0 when not row_ok), `n_long`, `n_short` (float64 ZL ticks net of f; NaN when not row_ok)
- `w` (float64, P3.7 uniqueness weight; NaN when not row_ok), `span_end_ns` (int64; -1 when not row_ok)
- for side s in (long, short): `s_made` (bool), `s_net` (float64 ticks net of f; NaN if not made), `s_entry_ns`,
  `s_exit_ns` (int64 fill times; -1 if not made), `s_flags` (int16 bitmask: 1 entry fallback fired, 2 exit fallback
  fired, 4 exit marked at the limit price, 8 exit marked at the last valid touch, 16 entry not made (no valid update
  before the planned exit), 32 TB entry not made (M_ZL undefined at the entry fill update)). Filled for every i with
  entry_ok. Invariant: where row_ok and no fallback fired, s_net equals n_s exactly.
- `mid_move` (float64 ZL ticks) = M_ZL(t + L + h) - M_ZL(t + L), mids as of the last good update with ts_recv <= each
  instant; TB uses the vertical h; NaN when either mid is undefined. Reported only (P6.2), never used by P8.
Per-date exclusion counts: DERIVED/labels/<code_sha12>/<LABEL>/_excl/<YYYY-MM-DD>.json (rows and minutes removed per
rule, P3.6 last line). Labels are built for real dates only for B3 comparison and hand checks before the registration
(RULES36 rule 4); the full label store is built after the C1 registration.
### 3.3 Search outputs (SearchCoder)
As E.33 INTERFACE.md 4.3: DERIVED/search/<config_id>/fold<k>.npz (k = 1..6), daily.parquet, trades.parquet,
stats.json, DONE markers per fold and per configuration. The engine reads features and labels only through 3.1 and
3.2, so the synthetic proofs can feed tables in the same schemas under DERIVED/proofs/seed<s>/.
### 3.4 Registry IDs (P7.1)
E36-<set><label><grid>: set C (S_crush), P (S_prop), B (S_book), L (S_pool); label F15, F30, F60, T15, T30; grid in
P7.1 order L001A L001E L010A L010E L100A L100E G2050 G2200 G3050 G3200. Example E36-LF15L001A. Run order: sets L, C,
B, P; inside a set F15, F30, F60, T15, T30; inside a label the grid order. 200 IDs. E36A-<...> is reserved for a
P4.1 LT7 re-registration.

## 4. data36 and cal36 API (DataCoder36; others code against these names; add functions, never rename)
- guard36: check_path(path), check_date(D), check_request(path, first_date, last_date), check_records(ts_recv,
  ts_event, where), check_reference(path); CLI `python guard36.py dry-check`; importing guard36 blocks any later
  `import databento`.
- data36 (every loader calls guard36; `cutoff_ns=None` truncates as 3.1 says):
  load_zl_raw(D, cutoff_ns=None) -> structured array of D's records from E.33's split store, ts_recv order, window-
  checked, no drops; drop_records(arr, D) -> (kept, counts) applying P1.2's three drop rules (counts by rule, each
  record under every rule it meets, and the total); load_zl(D, cutoff_ns=None) -> (kept, counts);
  load_bars_raw(root, D, cutoff_ns=None) -> structured array of D's ohlcv-1m bars (ts_event, instrument_id, open, high,
  low, close, volume; prices int64 1e-9 units) for root in {"ZL", "ZS", "ZM"}; zl_definitions(cutoff_ns=None) ->
  the ZL definition records of the Z4 files in ts_recv order (instrument_id, raw_symbol, asset, instrument_class,
  security_update_action, expiration, activation, min_price_increment, min_price_increment_amount,
  high_limit_price, low_limit_price, ts_recv, ts_event, maturity fields).
- cal36 (pipeline A's calendar; implementation B writes its own): trade_dates(), burn_in(), oof_dates(),
  previous_trade_dates(D, n) (from the 816 list only: 2020-12-01 has none, X rule 9), day_bounds(D),
  ct_ns(D, "HH:MM:SS"), grid_ns(D, h) (pure function of the date; LT13), zl_front(D), bar_ids(root, D),
  segment_id(D) (P4 G2), excluded(D) -> (bool, reasons) (P1.4), releases(D) (P3.6 rule 3), limits(D) -> (HL, LL) or
  None (P3.6 rule 5), expiry_trade_dates(D) (C.7), monday_or_after_closure(D) (C.10), jja(D) (C.15), tick(root).
