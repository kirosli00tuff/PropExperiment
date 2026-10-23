# Stage E.31 data, calendar and contract facts (ZM order-book pilot)

Worker: DataResearch-OpusHigh (opus, high). Written 2026-10-22.
Evidence pages: `reports/stage_e31_briefs/research/pages/data/` (raw files; grep the `.txt` siblings).
Fetch log with URL, UTC time, sha256 and method: `data_fetch_log.md`. Calendar: `usda_releases.csv`.
No Databento API call, no API key, no market data download.

Conventions:
- **[derived]** = computed or inferred by this worker from quoted text. It is not a quote.
- **[unverified]** = not supported by fetched text.
- File names in brackets are the evidence files.

---

## (a) Databento GLBX.MDP3 historical data

Sources:
- Databento docs pages fetched live on 2026-10-22: common fields `db_common_fields.html`, MBO `db_mbo.html`, MBP-1 `db_mbp1.html`, definition `db_definitions.html`, GLBX.MDP3 `db_glbx.html`, MBO snapshots `db_mbo_snapshot.html`, symbology `db_symbology.html`, continuous example `db_ex_continuous.html`, historical API basics `db_symbology_hist.html`.
- Installed `databento_dbn` 0.63.0 `_lib.pyi`.
- Two Context7 queries (/websites/databento).

### a1. MBO snapshots (start of day / request / roll)

| Fact | Value | Source | Verbatim quote |
|---|---|---|---|
| Historical MBO carries a synthetic book snapshot each UTC day | yes, at 00:00:00 UTC, Monday to Friday | db_mbo_snapshot, db_glbx | "The order book snapshot is generated at 00:00:00 UTC each weekday (Monday-Friday)." / "Databento includes an order book snapshot at 00:00:00 UTC each weekday (Monday-Friday)." |
| It is streamed only if the request window contains that midnight | yes | db_mbo_snapshot | [quote removed: 19 words] |
| A request that starts mid-day gets no snapshot (warning returned) | yes | db_symbology_hist (API warnings list) | [quote removed: 24 words] Example header: [quote removed: 22 words] |
| Snapshot structure | per instrument: one R (clear) record, then zero or more A (add) records in priority order | db_mbo_snapshot | [quote removed: 17 words] snapshot records preserve the priority order (per instrument) at each price level" |
| Snapshot flags | F_SNAPSHOT and F_BAD_TS_RECV on all records; ts_recv = generation time; the last record of an instrument also has F_LAST (example flags 40 and 168) | db_mbo_snapshot | [quote removed: 19 words] |
| Empty book | a single R record with F_SNAPSHOT and F_LAST | db_mbo_snapshot | [quote removed: 22 words] |
| Example: ES.c.2 continuous request across 2024-06-17 00:00 UTC | the snapshot (R then A..., ts_recv 1718582400000000000 = 2024-06-17T00:00:00Z) sits between normal records | db_mbo_snapshot | `client.timeseries.get_range(dataset="GLBX.MDP3", symbols="ES.c.2", stype_in="continuous", schema="mbo", start="2024-06-16T23:58:50", end="2024-06-17T00:00:10")` |
| CME's own weekly-open snapshot (GTC orders carried over) | published at the start of the weekly session; Databento re-sorts it into priority order; F_SNAPSHOT and F_BAD_TS_RECV set | db_glbx | [quote removed: 51 words] |
| Its ts_event is the snapshot time, not the order entry time | yes | db_glbx | [quote removed: 31 words] |
| Daily FIFO priority survives the snapshot | yes | db_glbx | "Our daily MBO snapshots also preserve FIFO order priority." |
| Locked or crossed books outside trading | normal | db_glbx | [quote removed: 34 words] |
| R (clear) records outside snapshots | come from CME Channel Reset | db_glbx | "[quote removed: 16 words]" |

**Mid-week request start [derived].**
- A request starting at 00:00 UTC on a weekday gets that day's snapshot, so the book is complete from the first record.
- A request starting at any other time has no snapshot. Its book is incomplete until the next weekday 00:00 UTC snapshot that falls inside the window.

**Continuous symbols at a roll: NOT FOUND in fetched docs.**
- No fetched page or Context7 result says whether the newly mapped instrument's records start with a snapshot when ZM.v.0 changes instrument.
- Facts that bear on it:
  - Mappings are date-based: [quote removed: 18 words] (db_symbology). The support file has d0/d1 dates, e.g. `{ "d0": "2023-01-01", "d1": "2023-03-19", "s": "206299"}`.
  - Snapshots are generated per instrument at 00:00 UTC on weekdays.
- **[derived, unverified]** If the roll date d0 is a weekday and the window includes 00:00 UTC of d0, the new instrument's 00:00 UTC snapshot should be in the stream. If d0 falls on a Sunday or Monday, the alignment of the Sunday-evening session (22:00/23:00 UTC Sunday) with the date-based mapping is not documented.
- Safe design [derived]: request the raw symbols of both contracts (or the parent ZM.FUT) from a 00:00 UTC weekday start, and map rolls yourself.

**Docs inconsistency.**
- The continuous example page says "the v indicates the calendar roll rule" (db_ex_continuous).
- The symbology reference defines v as volume: [quote removed: 20 words] The calendar rule is c, open interest is n (db_symbology).
- The reference page governs; the example's wording is wrong.
- The same example shows ES.v.0 switching instrument mid-week, on the 2025-03-19 daily bar: "changes mid-week as the volume shifts to the new contract".

### a2. MBO actions, sides, flags, sequence, timestamps

| Item | Value | Source | Verbatim quote |
|---|---|---|---|
| A Add | inserts an order | db_common_fields | "Add A Insert a new order into the book." |
| M Modify | price and/or size change | db_common_fields | "Modify M Change an order's price and/or size." |
| C Cancel | full or partial cancel | db_common_fields | "Cancel C Fully or partially cancel an order from the book." |
| R Clear | remove all resting orders | db_common_fields | "Clear R Remove all resting orders for the instrument." |
| T Trade | aggressing order; does not change the book | db_common_fields | "Trade T An aggressing order traded. Does not affect the book." |
| F Fill | resting order filled; does not change the book | db_common_fields | "Fill F A resting order was filled. Does not affect the book." |
| N None | no book effect; may carry flags | db_common_fields | [quote removed: 16 words] |
| Side on T records = aggressor side | A = seller aggressor, B = buyer aggressor, N = none | db_common_fields | [quote removed: 25 words] |
| Side on F records = resting side | A = resting sell filled, B = resting buy filled | db_common_fields | [quote removed: 20 words] |
| Side on R | always N | db_common_fields | "When action is cleaR book, side will always be N" |
| When side is N on trades (general) | auctions, non-displayed, implied, off-exchange, or source gives no side | db_common_fields | [quote removed: 34 words] |
| When side is N on trades (CME) | implied trades | db_glbx | [quote removed: 19 words] |
| How a fill appears | 1 T record per CME trade summary (order_id = aggressor's ID if defined), then 1 F record per passive order ID | db_glbx | [quote removed: 69 words] |
| Aggressor's own F record | only if it already rested on the book | db_glbx | [quote removed: 46 words] |
| Book reduction after a fill [derived] | T and F "do not affect the book", so the reduction of the resting order must come from the following C/M records on that order_id | db_common_fields / db_glbx | quotes above |
| Fill detail only in MBO | MBP-n and trades schemas carry T but not F | db_glbx | "The MBP-n and trades schemas include Trade records, but do not include Fill detail records." |
| F_LAST (128) | last record of an event per instrument_id; book is valid only after it | db_common_fields, db_glbx | "Marks the last record in a single event for a given instrument_id." / [quote removed: 26 words] |
| F_TOB (64) | top-of-book message | db_common_fields | "Top-of-book message, not an individual order." |
| F_SNAPSHOT (32) | from a replay or snapshot | db_common_fields | "Message sourced from a replay, such as a snapshot server." |
| F_MBP (16) | aggregated price level | db_common_fields | "Aggregated price level message, not an individual order." |
| F_BAD_TS_RECV (8) | ts_recv inaccurate | db_common_fields | "The ts_recv value is inaccurate due to clock issues or packet reordering." |
| F_MAYBE_BAD_BOOK (4) | unrecoverable gap | db_common_fields | "An unrecoverable gap was detected in the channel." |
| F_PUBLISHER_SPECIFIC (2) | ignore on GLBX | db_glbx | "The F_PUBLISHER_SPECIFIC flag provides no additional meaning in this dataset and can be safely ignored." |
| Flag testing | bitwise AND, never equality | db_common_fields | [quote removed: 27 words] |
| Package constants (match docs) | F_LAST 128, F_TOB 64, F_SNAPSHOT 32, F_MBP 16, F_BAD_TS_RECV 8, F_MAYBE_BAD_BOOK 4, F_PUBLISHER_SPECIFIC 2 | databento_dbn 0.63.0 | printed by `dir(databento_dbn)` |
| sequence | venue message sequence number | db_mbo | "sequence The message sequence number assigned at the venue." |
| Message order | never reordered per instrument_id | db_glbx | "Messages for a single instrument_id are never reordered, even if they have the same timestamps." |
| ts_event | matching-engine receive time (CME tag 60) | db_glbx, db_common_fields | "ts_event 60-TransactTime The matching-engine-received timestamp." / [quote removed: 19 words] | ts_recv minus CME SendingTime (tag 52) | db_glbx | "ts_in_delta 52-SendingTime The matching-engine-sending timestamp." |
| ts_recv | Databento capture time; monotonic per symbol; the index and filter timestamp | db_common_fields | "these receive timestamps are always guaranteed to be monotonic for any given symbol." / [quote removed: 31 words] |
| Implied liquidity in MBO / MBP-1 | NO. Implied book is only in CMBP-1 / CBBO-1s / CBBO-1m (merged real + implied top of book) | db_glbx | [quote removed: 44 words] |

### a3. Definition schema (field meanings; CBOT grain values)

| Field | Meaning (verbatim) | Source |
|---|---|---|
| match_algorithm | "The matching algorithm used for the instrument, typically FIFO. See Matching algorithm." | db_definitions |
| enum values | F FIFO, K "A configurable match algorithm.", C Pro-Rata, T FIFO with LMM, O Threshold Pro-Rata, S FIFO with Top Order and LMM, Q Threshold Pro-Rata with LMM, Y Eurodollar Futures, P Time Pro-Rata, V Institutional Prioritization, A Allocation, ' ' Undefined | db_definitions; databento_dbn `MatchAlgorithm` |
| security_update_action | "Indicates if the instrument definition has been Added, Modified, or Deleted." (A/M/D; package also has '~' INVALID) | db_definitions; databento_dbn |
| market_depth_implied | "The implied book depth on the price level data feed." | db_definitions |
| market_depth | "The (outright) book depth on the price level data feed." | db_definitions |
| inst_attrib_value bit 19 | "Whether the instrument is eligible for implied matching." (CME tag 872) | db_glbx |
| min_price_increment | "The minimum constant tick for the instrument in units of 1e-9" | db_definitions |
| min_price_increment_amount | "The minimum price increment amount disseminated by the venue. Converted to units of 1e-9" | db_definitions |
| display_factor | [quote removed: 16 words] | db_definitions |
| unit_of_measure_qty | "The contract size for each instrument, in combination with unit_of_measure, in units of 1e-9" | db_definitions |
| contract_multiplier | "The number of deliverables per instrument, i.e. peak days." (an electricity field, NOT a dollar multiplier; contract_multiplier_unit "Either 1 for hours, or 2 for days.") | db_definitions |
| high_limit_price / low_limit_price | "The allowable high [low] limit price for the trading day in units of 1e-9" | db_definitions |
| max_price_variation | "The differential value for price banding in units of 1e-9" | db_definitions |
| expiration / activation | "The last eligible trade time ..." / "The time of instrument activation ..." | db_definitions |
| Point-in-time definitions; daily snapshot | [quote removed: 31 words] | db_definitions |
| Trading status | Separate `status` schema, not in definition. Fields: action, reason, trading_event (TradingEvent includes IMPLIED_MATCHING_ON/OFF), is_trading, is_quoting, is_short_sell_restricted. "Status records are normalized from Market Data Security Status messages." / "the status state fields (is_trading and is_quoting) may be incorrect before activation or after expiration." | db_glbx; databento_dbn `StatusMsg`, `TradingEvent` |
| Matching on CME | [quote removed: 16 words] | db_glbx |

Values expected for CBOT grains:
- No fetched page lists ZM/ZS/ZL definition values.
- **[derived from CBOT rules in (d), not from Databento]**, in 1e-9 units:
  - ZM min_price_increment = 0.10 -> 100,000,000; min_price_increment_amount $10.00; unit 100 short tons.
  - ZS 0.25 cents/bu = $12.50 per tick.
  - ZL 0.01 cents/lb = $6.00 per tick.
- Exact encodings (cents or dollars, display_factor) need one definition record to confirm.
- match_algorithm value for ZM: not researched here; the K algorithm is owned by KResearch-OpusHigh.

### a4. MBP-1

| Fact | Source | Verbatim quote |
|---|---|---|
| Content | db_mbp1 | [quote removed: 42 words] |
| Fields | db_mbp1; databento_dbn MBP1Msg | ts_recv, ts_event, rtype, publisher_id, instrument_id, action, side, depth, price, size, flags, ts_in_delta, sequence, bid_px_00, ask_px_00, bid_sz_00, ask_sz_00, bid_ct_00, ask_ct_00 |
| Actions | db_mbp1 | "The event action. Can be Add, Cancel, Modify, cleaR book, or Trade." (no Fill) |
| Trade side = aggressor | db_mbp1 | [quote removed: 37 words] |
| N for two-sided updates | db_mbp1 | [quote removed: 30 words] |
| Real book only | db_glbx | MBP-1 is built from MBO; the merged implied top of book is CMBP-1 (quote in a2) |

---

## (b) USDA and NOPA release calendar 2022-11-01..2024-02-29

Output: `usda_releases.csv`.
- Columns: date, time_et, report, source_url, evidence. The fifth column (`evidence`) was added so that unverified rows are marked in the file itself.
- 182 rows: FAS 70, NASS Crop Progress 39, NASS Crop Production 16, WASDE 16, NASS Fats & Oils 16, NOPA 16 (2 of them MISSING), Grain Stocks 5, Crop Production Annual 2, Prospective Plantings 1, Acreage 1.
- Prospective Plantings and Acreage are extra rows on Grain Stocks days. Drop them if they are not wanted.

| Report | Dates and time | Evidence | Verbatim quote |
|---|---|---|---|
| NASS Crop Production, Grain Stocks, Crop Progress, Fats & Oils | From the NASS calendar list view, one page per month (`nass_cal_list_YYYYMM.html`). Every target row has status "Published". | nass_cal_list_202301.html.txt | "[quote removed: 20 words]"; "Tue, 01/03/23 / 3:00 pm ET / Fats & Oils / Published" |
| NASS Crop Progress | Mondays 16:00 ET, 2022-11-07..11-29 and 2023-04-03..11-27. Tuesday releases: 2023-05-30, 06-20, 09-05, 10-10 (each after a Monday holiday), plus 2022-11-29 (no Monday holiday that week; reason not stated). None Dec to Mar. | same | "4:00 pm ET - Crop Progress" |
| NASS Grain Stocks | 2023-01-12, 2023-03-31, 2023-06-30, 2023-09-29, 2024-01-12, all 12:00 ET | same | rows as above |
| NASS Fats & Oils | Monthly at 15:00 ET, from 2022-11-01 to 2024-02-01 | same | "3:00 pm ET - Fats & Oils" |
| WASDE | 12:00 ET. 2022: Nov 9, Dec 9. 2023: Jan 12, Feb 8, Mar 8, Apr 11, May 12, Jun 9, Jul 12, Aug 11, Sep 12, Oct 12, Nov 9, Dec 8. 2024: Jan 12, Feb 8. All 16 equal the NASS Crop Production dates (checked by diff). | usda_oce_wasde_wb20221117212518 / wb20230128233658 / wb20240229194533 | [quote removed: 59 words] "2024 WASDE Release Dates (12:00pm ET) Jan. 12, Feb. 8, Mar. 8, ..." |
| FAS Weekly Export Sales, rule | Thursday 08:30 ET; Friday if the preceding Friday or Monday is a holiday | fas_esr_program.html.md (live 2026 text) | [quote removed: 46 words] verified dates (15) | 2022-11-25 (Fri, Thanksgiving week); 2023-03-09, 03-16, 04-06, 04-20, 05-11, 05-18, 05-25, 06-08, 06-23 (Fri, Juneteenth), 07-27, 08-10, 09-21, 09-28; 2024-02-23 (Fri, Presidents' Day) | fas_esrd1_wb*.html (Wayback captures of the ESR landing page) | "November 25, 2022 (Data for Week Ending November 17, 2022)"; "February 23, 2024 (Data for Week Ending February 15, 2024)" |
| FAS, announced dates (11) | Next-release notices: 2022-12-01, 2023-03-23, 04-13, 04-27, 06-02 (Fri, Memorial Day), 06-15, 06-29, 08-03, 08-17, 10-05, 2024-02-29 | same | "[quote removed: 19 words]" |
| FAS, grains.org notes (2) | 2023-01-06 (Fri), 2023-01-20 (Fri) | grainsorg_mp_20230105 / 20230119 | [quote removed: 45 words] |
| FAS, remaining 42 weeks | 40 rows RULE-DERIVED, UNVERIFIED (9 of them holiday-shifted to Friday: 2022-11-18, 12-30; 2023-02-24, 09-08, 10-13, 11-17, 12-29; 2024-01-05, 01-19). 2 rows UNCERTAIN: the week of 2023-07-04 (Tue holiday) and 2023-11-23 (Thanksgiving Thursday; 2022 Thanksgiving went to Friday). | rule only | The holiday list used to flag these rows is [unverified] (from memory, not fetched). |
| FAS time of day | 08:30 ET from the rule for all rows; no capture states the time per date | rule | [time unverified per date] |
| NOPA monthly crush (not USDA) | Noon ET. 2023: Jan 17, Feb 15, Mar 15, Apr 17, May 15, Jun 15, Jul 17, Aug 15, Sep 15, Oct 16, Nov 15, Dec 15. 2024: Jan 16, Feb 15. Published schedules; actual dates not checked. | nopa_release_dates_2023.pdf, nopa_release_dates_2024.pdf | [quote removed: 17 words]" |
| NOPA Nov and Dec 2022 | MISSING | - | The 2022 PDF is not on nopa.org (guessed paths 404) and not in the Wayback CDX. |

Also noted: Brownfield (2022-09-15) reports a multi-week FAS delay from "database issues". It covers weeks before this window and does not affect it.

---

## (c) CBOT daily price limits: ZM, ZS, ZL

Reset rule, from the CBOT rulebook. ZM wording, chapter 13, rule 13102.D (`cbot_ch13_soymeal_wb20221020.pdf`, Wayback capture 2022-10-20):
> [quote removed: 349 words]

| Contract | Reference contract (May / Nov reset) | Rounding and floor | Source |
|---|---|---|---|
| ZM | nearest July / nearest December | 7% of the 45-day average, [quote removed: 16 words] | ch13 13102.D (above) |
| ZS | nearest July / nearest November | [quote removed: 16 words] | ch11 11102.D (`cbot_ch11_soybeans_wb20220310.pdf`): [quote removed: 25 words] |
| ZL | nearest July / nearest December | [quote removed: 16 words] | ch12 12102.D (`cbot_ch12_soyoil_wb20211208.pdf`) |

Spread limits (SER-9190 and SER-9281): "Calendar Spreads: 2x the initial or expanded limit ... Inter-Commodity Spreads: Sum of both legs".

Limit values in effect during the pilot window:

| Period (trade dates) | ZM initial | ZM expanded | ZS initial / expanded | ZL initial / expanded | Source and quote |
|---|---|---|---|---|---|
| 2022-11-01 .. 2023-04-30 | $30/ton | $45 [derived: 1.5x, rounded up to $5; not quoted] | $1.00/bu / - | $0.045/lb / - | SER-9190 (2023-04-25), "Current Initial Price Limit" column: "ZM $30/ton", "ZS $1.00/bushel", "ZL $0.045/pound". The November 2022 notice itself (SER-9081) could not be fetched. |
| 2023-05-01 .. 2023-10-31 | $30/ton | $45/ton | $1.05 / $1.60 | $0.040 / $0.060 | SER-9190: "[quote removed: 25 words]"; ZM row "$30/ton $30/ton $45/ton" |
| 2023-11-01 .. 2024-04-30 (covers to end of pilot, 2024-02) | $25/ton | $40/ton | $0.95 / $1.45 | $0.040 / $0.060 | SER-9281 (2023-10-20): "[quote removed: 25 words]"; ZM row "$30/ton $25/ton $40/ton" |

---

## (d) ZM, ZS, ZL contract specs

| Item | ZM (soybean meal) | ZS (soybeans) | ZL (soybean oil) | Source |
|---|---|---|---|---|
| Unit | "100 short tons (~ 91 metric tons)" | "5,000 bushels (~136 metric tons)" | "60,000 pounds" | old-style CME spec pages, Wayback 2021-06-21 (`cme_specs_old_*_wb20210621.html`); rulebook 13102.B / 11102.B / 12102.B agree |
| Tick | "0.10 per short ton = $10.00" | "1/4 of one cent (0.0025) per bushel = $12.50" | "1/100 of one cent (0.0001) per pound = $6.00" | same; ch13 "ten cents ($.10) per ton ($10.00 per contract), including spreads" |
| Globex code | ZM (clearing 06) | ZS (clearing S) | ZL (clearing 07) | spec pages: "CME Globex: ZMCME ClearPort: 06Clearing: 06TAS: ZMT" |
| Months (rulebook) | "September, October, December, January, March, May, July, and August" | "September, November, January, March, May, July and August" | "September, October, December, January, March, May July, and August" | ch13/11/12 x102 |
| Listing depth | [quote removed: 37 words]" | same as ZM | spec pages 2021 |
| Globex hours (CT) | "[quote removed: 19 words]" | same | same | spec pages captured 2021-06-21. No capture inside 2022-11..2024-02 was readable (the 2023 pages are JavaScript shells), so the hours in the window are **[unverified]**. No change is known. A search snippet attributed the 1:20 close to SER-7395R (July 2015); that SER was not fetched (Wayback 404). |
| Last trading day | [quote removed: 26 words] | same rule (11102.G) | same rule (12102.G) | ch13 13102.G / ch11 / ch12; spec page "Trading terminates on the business day prior to the 15th day of the contract month." |
| Expiry-day close | [quote removed: 36 words] | same | same | ch13 13102.A |
| Delivery after LTD | "Settled by delivery no later than the second business day following the last trading day" | same | "no later than the seventh business day following the last trading day" | x102.G |
| Delivery period | [quote removed: 24 words] | same | same | CBOT ch7 rule 713 (`cbot_ch7_delivery_wb20231116.pdf`) |
| First notice day | **[derived, not a rule quote]** The last business day of the month before the delivery month: intent (position) day, then notice day, then first delivery on the first business day of the month. One dated example only. | | | CME Clearing Advisory 16-540 (Jan 2017 contracts): [quote removed: 23 words] (columns: First Holding, First Intent, First Delivery, Last Trade, Last Intent, Last Delivery) and "[quote removed: 20 words]" |
| Limits off in spot month | [quote removed: 26 words] | same | same | x102.D |
| Board crush | [quote removed: 23 words] Formula: [quote removed: 21 words] | | | `cme_soybean_crush_spreads.html` (Wayback 2023-09-23); the formula also appears in `cme_crush_ref_guide.pdf` (Wayback 2024-01-19): "Soybean Meal: 0.022 x price of soybean meal 44 lbs/2000 lbs = 0.022", [quote removed: 16 words] |
| Why volume rolls early [derived] | ZM.v.0 should move to the next contract ahead of the delivery-month approach: first notice falls at the end of the prior month, and limits are lifted on the spot month 2 business days before the delivery month. Expected roll months are Dec, Jan, Mar, May, Jul, Aug, Sep, Oct. Actual roll dates come from the symbology file. | | | inference from the rows above |

---

## Not found / conflicting

1. **Continuous roll and snapshot.** No Databento doc says whether a continuous symbol's newly mapped instrument starts with a snapshot at a roll, or what time of day a v-rule mapping switches. Treat this as unknown; the inference is in a1.
2. **Docs conflict.** The Databento continuous example page calls `v` "the calendar roll rule". The symbology reference defines `v` as previous-day volume.
3. **SER-9081** (the Nov 2022 limit reset) was not fetched: Wayback timeouts and empty body, and scrapling cannot save PDFs. The Nov 2022 to Apr 2023 ZM limit ($30) comes from SER-9190's "Current" column. The $45 expanded limit for that period is derived, not quoted.
4. **CME trading hours inside the window.** Only a 2021-06-21 capture was readable, so the hours for 2022-11 to 2024-02 are [unverified]. Firecrawl is out of credits (logged); the 2023 Wayback pages render as JavaScript shells.
5. **First notice day.** No rulebook sentence states it. It is derived from one 2016 clearing advisory.
6. **FAS export sales.** 42 of 70 weekly dates are rule-derived and unverified. 2 holiday weeks are uncertain (2023-07-04 week, Thanksgiving 2023). The 08:30 ET time is from the rule for every row.
7. **NOPA Nov and Dec 2022 dates** are missing. The NOPA 2023/2024 rows are published schedules, not checked against actual releases.
8. **ESMIS** (Cornell/NAL report archive) returned HTTP 502 during the run, so it was not used.
9. **Databento definition values for ZM** (exact min_price_increment encoding, match_algorithm, market_depth_implied, inst_attrib bit 19) are not in any fetched doc. They need one definition record, which would be an API call and is outside this brief.
10. **NASS Crop Progress** has no rows from 2022-12 to 2023-03 in the calendar. This is consistent with the season, but no NASS sentence stating the season was fetched.
