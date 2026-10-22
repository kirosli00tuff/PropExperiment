"""Build A1_metals.json from facts recorded in A1_metals.md (pages under pages/A1_metals/)."""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parents[2] / "A1_metals.json"
def f(value, unit=None, window=None, src=None, quote=None, note=None):
    return {"value": value, "unit": unit, "window": window, "source_file": src, "quote": quote, "note": note}
P = "reports/stage_e28_briefs/pages/A1_metals/"
HOURS = f("Sun-Fri 17:00-16:00 CT, 60-minute break 16:00-17:00 CT", "CT", "2024 guide; in force 2023-24",
          P + "cme_metals_prod_guide_2024.txt",
          "[quote removed: 17 words]",
          "[quote removed: 23 words]")
LIMITS = lambda role: f(f"Rule 589 dynamic price fluctuation limits, 10% over rolling 60-minute look-back, 2-minute halt; {role}",
          None, "effective trade date 2020-04-06 (5% from 2019-04-01)", P + "cftc_ptc032320comex_DCB_5to10pct.txt",
          [quote removed: 19 words]
          "No hard daily limit-lock in the saved rule texts (F9).")
LIMIT_HITS = f(None, "days per year", "2019-2024", None, None,
          "[quote removed: 27 words]")
RELEASES = f(0, "product-specific high-impact releases per week", "current", P + "cme_newsletter_2026-10-micro-metals-products-update.html.txt",
          "Key Economic Events in October/November 2026:",
          "[quote removed: 62 words]")
WEEKEND = f("no crypto-type weekend exposure; Globex closed Fri 16:00-Sun 17:00 CT", None, "2019-2024", P + "cme_metals_prod_guide_2024.txt",
          "Except on Friday – Closes at 4:00 p.m. and reopens Sundays at 5:00 p.m.",
          "[quote removed: 34 words]")
JUMPS_UNK = f(None, "days per year with |daily return| > 4 daily SD", "2019-2024", None, None,
          "Not found published for this product; owned-bar computation is outside this worker's remit.")
NONE_SPREAD = lambda c: f(None, "ticks", None, None, None, f"No published median spread for {c} found (CME articles, newsletters, OpenAlex, WebSearch).")
NONE_DEPTH = lambda c: f(None, "contracts", None, None, None, f"No published best-level depth for {c} found.")
NONE_VPM = f(None, "contracts per minute", None, None, None, "No published traded volume per minute found for any metals product.")
NONE_QUEUE = f(None, "contracts", None, None, None, "No published touch-queue size found.")
FIFO_SI_HG = f("FIFO (by reference)", None, "2022-08 filing", P + "cftc_rule062122comexdcm002_SI_HG_weekly_algo.txt",
          [quote removed: 31 words]
          "The amended contracts moved 'from K to FIFO'; the product is not named individually.")
ALGO_GOLD = f(None, None, "2023-09 filing", P + "cftc_rules0926237018_gold_TAS_algo.txt",
          [quote removed: 31 words]
          "[quote removed: 23 words]")
def research(items): return f(items, None, None, None, None, "[quote removed: 18 words]")
R_GC = [
 {"study": "Iwatsubo, Watkins, Xu (Kobe DP 1722, 2017; J. Commodity Markets 2018)", "relation": "same product (GC)" , "result": "descriptive/mixed: 1-minute variance ratios; NY gold more efficient than Tokyo; no order-book predictability test", "source_file": P + "kobe_2017_intraday_seasonality_platinum_gold_futures.txt", "quote": [quote removed: 25 words]
 {"study": "Richards, Peters, Dunsmuir (Quant. Finance 2015, arXiv 1210.7215)", "relation": "same product (GC, SI)", "result": "descriptive: heavy-tailed LOB volume profiles; no predictability test", "source_file": P + "arxiv_1210.7215_LOB_volume_profiles_futures.txt", "quote": [quote removed: 16 words]
 {"study": "Haynes and Roberts (CFTC 2015, 2017, 2019)", "relation": "same product (GC, SI, HG)", "result": "descriptive: automated shares, passive-order speeds", "source_file": P + "cftc_ats_update2_2019.txt", "quote": [quote removed: 24 words]
 {"study": "Elder, Miao, Ramchander (J. Banking & Finance 2012)", "relation": "same product (GC, SI, HG)", "result": "descriptive event study of macro news; not order-book", "source_file": P + "csu_elder_miao_ramchander_metal_futures_news.txt", "quote": "the response of metal futures to economic news surprises is both swift and significant"},
 {"study": "Sobti (EFMA 2024 paper)", "relation": "same product (GC)", "result": "descriptive: intraday jumps 2010-2018; not order-book", "source_file": P + "efma2024_sobti_gold_jumps.txt", "quote": [quote removed: 24 words]
 {"study": "Forecast-to-Fill (arXiv 2511.08571, 2025, unrefereed)", "relation": "same product (CME gold)", "result": "positive claim for daily trend/momentum; not order-book or short-horizon", "source_file": P + "arxiv_2511.08571_forecast_to_fill_gold.txt", "quote": "Out-of-sample, the strategy delivers a Sharpe ratio of 2.88"},
 {"study": "none found", "relation": None, "result": "[quote removed: 24 words]", "source_file": "reports/stage_e28_briefs/work/A1_metals/A1_metals_openalex_out1.txt", "quote": None},
]
def by_ref(note): return research([{"study": "see GC entry", "relation": note, "result": "[quote removed: 16 words]", "source_file": None, "quote": None}])
def cot(window_val, latest_val, cat, note=""):
    return f({"2022-11..2023-10": window_val, "latest_52_reports_2025-10-21..2026-10-13": latest_val}, "% of open interest", "weekly COT, mean",
             P + "cftc_fut_disagg_txt_2022.zip; cftc_fut_disagg_txt_2023.zip; cftc_fut_disagg_txt_2025.zip; cftc_fut_disagg_txt_2026.zip",
             None, f"{cat}; computed by work/A1_metals/A1_metals_cot.py, output A1_metals_cot_out.txt. {note}".strip())
RETAIL_NONE = lambda extra: f(None, "% of volume", None, None, None, "No CME or regulator retail share figure found. " + extra)
C = []
C.append({"candidate": "MGC",
 "product_name": f("Micro Gold Futures", None, None, P + "cftc_ptc032320comex_DCB_5to10pct.txt", "Micro Gold Futures                       120                  MGC", "Formerly E-micro Gold."),
 "code": f("MGC"),
 "contract_size": f(10, "troy ounces", "rulebook 2025 snapshot", P + "comex_rulebook_ch120_MGC.txt", "The contract unit shall be ten (10) troy ounces."),
 "tick_size": f(0.10, "USD per troy ounce", None, P + "comex_rulebook_ch120_MGC.txt", "The minimum price fluctuation shall be ten cents ($0.10) per troy ounce."),
 "tick_value": f(1.00, "USD", None, None, None, "Derived: 10 oz x $0.10."),
 "launch_date": f("2010-10-04", "trade date", None, P + "mondovisione_2010_MGC_launch.html.txt", "Globex to begin trading on October 3 for trade date October 4."),
 "globex_60_dates_pilot": f(True, None, "2023-11-01..2024-02-29", None, None, "Inferred from listing since 2010 and continuity evidence (F12); no market data read; not counted."),
 "matching_algorithm": ALGO_GOLD, "trading_hours": HOURS, "price_limits": LIMITS("Associated contract of GC"), "limit_hit_days": LIMIT_HITS,
 "adv_window": f(75000, "contracts/day", "2023 YTD to Q3 (approx.)", P + "cme_metals_update_2023-q3.html.txt", [quote removed: 24 words] "DERIVED by subtracting SIL ~10.5K and MHG ~4.6K; not stated by CME."),
 "adv_latest": f(350000, "contracts/day", "Q2 2026", P + "cme_metals_update_2026-q3.html.txt", [quote removed: 16 words] "Quarter, not 12 months. Dec 2025: 475,825 (cme_newsletter_2025-12). 2025 annual 325,000 is search-snippet only [unverified]."),
 "oi_window": f(29244, "contracts", "13 COT weeks within 2022-11..2023-10", P + "cftc_fut_disagg_txt_2023.zip", None, "COT prints MGC only in weeks it meets thresholds."),
 "oi_latest": f(69367, "contracts", "52 COT reports 2025-10-21..2026-10-13", P + "cftc_fut_disagg_txt_2026.zip", None, None),
 "retail_share": RETAIL_NONE("[quote removed: 20 words]"),
 "commercial_share_cot": cot(0.2, 0.1, "producer/merchant", "Swap dealers 0.0% and 3.8%."),
 "nonreportable_share_cot": cot(50.4, 45.1, "nonreportable"),
 "market_maker_programs": f("futures MM program 2010-10-04..2012-03-31; none found for 2023-24; options MM program from 2023-10-01", None, None, P + "cftc_rul101311comex002_MGC_MM_2011.txt", "E-micro Gold Futures Market Maker Program on Globex", "Options program: cftc_rules0914236526_MGC_options_MM.txt ('The Program will become effective on October 1, 2023')."),
 "automated_share": f(None, "% of volume", None, None, None, "CFTC studies cover GC, not MGC."),
 "median_spread_ticks": NONE_SPREAD("MGC"), "depth_best_level": NONE_DEPTH("MGC"), "touch_queue": NONE_QUEUE, "volume_per_minute": NONE_VPM,
 "scheduled_releases_per_week": RELEASES, "weekend_gap": WEEKEND, "jump_frequency": JUMPS_UNK,
 "research": by_ref("micro version of GC (same underlying)"),
})
C.append({"candidate": "GC",
 "product_name": f("Gold Futures", None, None, P + "cftc_ptc032320comex_DCB_5to10pct.txt", "Gold Futures                             113                  GC                   Primary"),
 "code": f("GC"),
 "contract_size": f(100, "troy ounces", None, P + "comex_rulebook_ch113_GC.txt", "The contract unit shall be one hundred (100) troy ounces."),
 "tick_size": f(0.10, "USD per troy ounce", None, P + "comex_rulebook_ch113_GC.txt", "The minimum price fluctuation shall be ten cents ($0.10) per troy ounce."),
 "tick_value": f(10.00, "USD", None, None, None, "Derived: 100 oz x $0.10."),
 "launch_date": f(None, None, None, P + "cftc_ptc031819_dynamic_limits_2019.txt", None, "Launch date not sourced; listed in the 2019 and 2020 COMEX filings, so before 2023-11."),
 "globex_60_dates_pilot": f(True, None, "2023-11-01..2024-02-29", None, None, "Inferred from continuous listing (F12); not counted."),
 "matching_algorithm": ALGO_GOLD, "trading_hours": HOURS, "price_limits": LIMITS("Primary contract"), "limit_hit_days": LIMIT_HITS,
 "adv_window": f(None, "contracts/day", "2022-11..2023-10", None, None, "Not found in fetched CME text. Historical: 380,000 in Q1 2018 (cme_liquidity_gold_silver_asia_hours)."),
 "adv_latest": f(None, "contracts/day", None, P + "cme_GC_specs.html.txt", [quote removed: 17 words] "Not a GC ADV: may count all gold contracts in 100-oz equivalents (snapshot 2025-12-28)."),
 "oi_window": f(456983, "contracts", "53 COT reports 2022-11-01..2023-10-31", P + "cftc_fut_disagg_txt_2023.zip"),
 "oi_latest": f(410422, "contracts", "52 COT reports 2025-10-21..2026-10-13", P + "cftc_fut_disagg_txt_2026.zip"),
 "retail_share": RETAIL_NONE("[quote removed: 27 words]"),
 "commercial_share_cot": cot(6.8, 7.0, "producer/merchant", "Swap dealers 37.4% and 38.7%; managed money 27.9% and 26.7%."),
 "nonreportable_share_cot": cot(7.6, 8.5, "nonreportable"),
 "market_maker_programs": f(None, None, None, P + "cftc_rule032720comexdcm001.txt", "Implementation of the Gold (Enhanced Delivery) Futures Market Maker Program", "[quote removed: 20 words]"),
 "automated_share": f({"ATS_share": 67.6, "ATS_ATS": 50.2}, "% of volume", "2016-11-01..2018-10-31", P + "cftc_ats_update2_2019.txt", "[quote removed: 16 words]", "2012-14: ATS-ATS 24.0% (cftc_haynes_roberts_2015.txt)."),
 "hft_passive_within_100ms": f(8.2, "% of two-sided volume (passive ATS, 0-100 ms)", "2016-11..2018-10", P + "cftc_ats_update2_2019.txt", "Gold                              4.8     8.2    1.3   0.5      3.3   3.7"),
 "median_spread_ticks": f(1, "ticks", "2017-Q1 2018, all hours", P + "cme_liquidity_gold_silver_asia_hours.html.txt", "The gold market exhibited tight bid/ask spread of one tick during almost all trading hours.", "Average, not median; no session split in text."),
 "depth_best_level": f({"asia_hours_avg": "15-24", "2010_level1_median": 4.62}, "contracts", "2017-18 (Asia); 2010 (level-1)", P + "cme_liquidity_gold_silver_asia_hours.html.txt; " + P + "arxiv_1210.7215_LOB_volume_profiles_futures.txt", "the average quantity during Asia hours is healthy, ranging from 15 to 24 lots", "US-hours depth only in figures. 2010 Table 2 row: 'GOLD Bid 172.96 1 4.62 6.78'."),
 "touch_queue": NONE_QUEUE, "volume_per_minute": NONE_VPM,
 "scheduled_releases_per_week": RELEASES, "weekend_gap": WEEKEND,
 "jump_frequency": f({"jump_day_probability_5min_test": 32.15, "intraday_jumps": 1101}, "% of days; count", "2010-01-01..2018-03-31", P + "efma2024_sobti_gold_jumps.txt", [quote removed: 24 words] "Intraday 5-minute jump tests, not the C4 4-SD daily count, which is unknown."),
 "research": research(R_GC),
})
C.append({"candidate": "SIL",
 "product_name": f("Micro Silver Futures (1,000 oz)", None, None, P + "cftc_ptc032320comex_DCB_5to10pct.txt", "Micro Silver Futures                     121                  SIL"),
 "code": f("SIL"),
 "contract_size": f(1000, "troy ounces", None, P + "comex_rulebook_ch121_SIL.txt", "The contract unit shall be one thousand (1,000) troy ounces."),
 "tick_size": f(0.005, "USD per troy ounce (outright)", "same text in 2021, 2024-05 and 2025 snapshots", P + "comex_rulebook_ch121_SIL.txt", [quote removed: 18 words] "At 2013 launch the outright tick was $0.01 (cme_micro_silver_article.txt)."),
 "tick_value": f(5.00, "USD", None, None, None, "Derived: 1,000 oz x $0.005."),
 "launch_date": f("2013-06", None, None, P + "mondovisione_2013_SIL_launch.html.txt", "scheduled to begin trading in June 2013", "Article: 'begins trading on June 15' (cme_micro_silver_article.txt)."),
 "globex_60_dates_pilot": f(True, None, "2023-11-01..2024-02-29", P + "cme_newsletter_2023-10-micro-metals-products-update.html.txt", "Micro Silver futures (SIL) YTD ADV of 10,496 contracts", "Inferred from listing and ADV level; rulebook digest unchanged 2022-07..2024-06 (F12); not counted."),
 "matching_algorithm": FIFO_SI_HG, "trading_hours": HOURS, "price_limits": LIMITS("Associated contract of SI"), "limit_hit_days": LIMIT_HITS,
 "adv_window": f(10496, "contracts/day", "2023-01..2023-09 (YTD)", P + "cme_newsletter_2023-10-micro-metals-products-update.html.txt", "Micro Silver futures (SIL) YTD ADV of 10,496 contracts"),
 "adv_latest": f(74000, "contracts/day", "Q2 2026", P + "cme_metals_update_2026-q3.html.txt", "Micro Silver (SIL) futures averaged 74K ADV", "Dec 2025: 74,901 (cme_newsletter_2025-12). 2025 annual 48,000 is search-snippet only [unverified]."),
 "oi_window": f(None, "contracts", "2022-11..2023-10", None, None, "No COT market for SIL in 2022-2023 files."),
 "oi_latest": f(27254, "contracts", "6 COT reports 2026-01-13..2026-10-13", P + "cftc_fut_disagg_txt_2026.zip", None, "'MICRO SILVER - COMMODITY EXCHANGE INC.'"),
 "retail_share": RETAIL_NONE("Launch aimed at 'individual investors' (mondovisione_2013_SIL_launch); Korea retail-broker volume rebate since 2022-11-01."),
 "commercial_share_cot": cot(None, 0.0, "producer/merchant", "2026 only (6 reports); swap 0.1%."),
 "nonreportable_share_cot": cot(None, 42.3, "nonreportable", "2026 only (6 reports)."),
 "market_maker_programs": f("[quote removed: 18 words]", None, None, P + "cftc_rules07162610546_Korea_retail_SIL_rebate.txt", [quote removed: 23 words]
 "automated_share": f(None, "% of volume", None, None, None, "CFTC studies cover SI, not SIL."),
 "median_spread_ticks": NONE_SPREAD("SIL"), "depth_best_level": NONE_DEPTH("SIL"), "touch_queue": NONE_QUEUE, "volume_per_minute": NONE_VPM,
 "scheduled_releases_per_week": RELEASES, "weekend_gap": WEEKEND, "jump_frequency": JUMPS_UNK,
 "research": by_ref("micro version of SI (same underlying)"),
})
C.append({"candidate": "SI",
 "product_name": f("Silver Futures", None, None, P + "cftc_ptc032320comex_DCB_5to10pct.txt", "Silver Futures                           112                  SI                   Primary"),
 "code": f("SI"),
 "contract_size": f(5000, "troy ounces", None, P + "comex_rulebook_ch112_SI.txt", "The contract unit shall be five thousand (5,000) troy ounces."),
 "tick_size": f(0.005, "USD per troy ounce (outright)", None, P + "comex_rulebook_ch112_SI.txt", "The minimum price fluctuation shall be $0.005 per troy ounce for outright transactions"),
 "tick_value": f(25.00, "USD", None, None, None, "Derived: 5,000 oz x $0.005."),
 "launch_date": f(None, None, None, P + "cftc_ptc031819_dynamic_limits_2019.txt", None, "Not sourced; listed in 2019 and 2020 filings."),
 "globex_60_dates_pilot": f(True, None, "2023-11-01..2024-02-29", None, None, "Inferred from continuous listing (F12)."),
 "matching_algorithm": FIFO_SI_HG, "trading_hours": HOURS, "price_limits": LIMITS("Primary contract"), "limit_hit_days": LIMIT_HITS,
 "adv_window": f(None, "contracts/day", "2022-11..2023-10", None, None, "Not found. Historical: 'more than 100,000 lots in the first quarter of 2018'."),
 "adv_latest": f(64000, "contracts/day", "Q2 2026", P + "cme_metals_update_2026-q3.html.txt", "Benchmark Silver (SI) futures averaged 64K ADV in Q2", "Nov 2025: 108,000 (Kitco report of CME data, kitco_2025-12-02_retail_cme)."),
 "oi_window": f(132890, "contracts", "53 COT reports 2022-11-01..2023-10-31", P + "cftc_fut_disagg_txt_2023.zip"),
 "oi_latest": f(123798, "contracts", "52 COT reports", P + "cftc_fut_disagg_txt_2026.zip"),
 "retail_share": RETAIL_NONE("CFTC small-trader share of volume 33.1% (2016-11..2018-10; size class)."),
 "commercial_share_cot": cot(13.8, 11.0, "producer/merchant", "Swap 31.5% and 35.9%."),
 "nonreportable_share_cot": cot(14.0, 15.9, "nonreportable"),
 "market_maker_programs": f(None, None, None, None, None, "None found for SI futures (2 WebSearch calls on COMEX programs)."),
 "automated_share": f({"ATS_share": 67.1, "ATS_ATS": 51.5}, "% of volume", "2016-11-01..2018-10-31", P + "cftc_ats_update2_2019.txt", "[quote removed: 16 words]"),
 "hft_passive_within_100ms": f(7.9, "% of two-sided volume (passive ATS, 0-100 ms)", "2016-11..2018-10", P + "cftc_ats_update2_2019.txt", "Silver                            5.0     7.9    0.9   0.4"),
 "median_spread_ticks": f(1, "ticks", "2017-Q1 2018, most hours", P + "cme_liquidity_gold_silver_asia_hours.html.txt", [quote removed: 19 words]
 "depth_best_level": f({"asia_hours_avg": "22-27", "2010_level1_median": 6.56}, "contracts", "2017-18 (Asia); 2010", P + "cme_liquidity_gold_silver_asia_hours.html.txt; " + P + "arxiv_1210.7215_LOB_volume_profiles_futures.txt", "it is still decent during Asia hours, ranging from 22 lots to 27 lots"),
 "touch_queue": NONE_QUEUE, "volume_per_minute": NONE_VPM,
 "scheduled_releases_per_week": RELEASES, "weekend_gap": WEEKEND, "jump_frequency": JUMPS_UNK,
 "research": research([r for r in R_GC if "Iwatsubo" not in r["study"] and "Sobti" not in r["study"] and "Forecast" not in r["study"]]),
})
C.append({"candidate": "MHG",
 "product_name": f("Micro Copper Futures", None, None, P + "cme_chadv22_133R_MHG_launch.txt", "Micro Copper Futures                                             MHG             MHG          CX MHG"),
 "code": f("MHG"),
 "contract_size": f(2500, "pounds", None, P + "cme_chadv22_133R_MHG_launch.txt", "Product Size                2,500 pounds", "Financially settled."),
 "tick_size": f(0.0005, "USD per pound", None, P + "cme_chadv22_133R_MHG_launch.txt", "Minimum Price Increment     0.0005"),
 "tick_value": f(1.25, "USD", None, P + "cme_chadv22_133R_MHG_launch.txt", "Value Per Tick / Currency   2,500 x 0.0005 = $1.25"),
 "launch_date": f("2022-05-02", "trade date", None, P + "cme_chadv22_133R_MHG_launch.txt", "Listing Date                Trade Date Monday, May 2, 2022"),
 "globex_60_dates_pilot": f(True, None, "2023-11-01..2024-02-29", P + "cme_metals_prod_guide_2024.txt", "Micro Copper futures ADV grew to 4,882 contracts", "Inferred from 2023 ADV and the quoting program running to 2025-01-31; not counted."),
 "matching_algorithm": FIFO_SI_HG,
 "trading_hours": f("Sun-Fri 17:00-16:00 CT, 60-minute break from 16:00 CT", "CT", None, P + "cme_chadv22_133R_MHG_launch.txt", [quote removed: 20 words]
 "price_limits": f("dynamic price limits (circuit breakers), Rule 589", None, None, P + "cme_MHG_faq.html.txt", "Micro Copper Futures utilize dynamic price limits (circuit breakers).", "HG complex at 10% rolling 60-minute since 2020 (F9)."),
 "limit_hit_days": LIMIT_HITS,
 "adv_window": f(4578, "contracts/day", "Q3 2023", P + "cme_newsletter_2023-10-micro-metals-products-update.html.txt", "Micro Copper futures (MHG) Q3 ADV of 4,578 contracts", "Nov 2022: 4,381 (ADOI 2,122); calendar 2023: 4,882 (cme_metals_prod_guide_2024)."),
 "adv_latest": f(25000, "contracts/day", "2026 YTD to end Q2", P + "cme_metals_update_2026-q3.html.txt", "Micro Copper futures are up 76% YTD at the end of Q2, with 25K ADV."),
 "oi_window": f(2122, "contracts (ADOI)", "Nov 2022", P + "cme_newsletter_2022-12-micro-gold-and-silver-products-update.html.txt", "Average Daily Open Interest of 2,122 contracts", "No COT market for MHG in 2022-2023."),
 "oi_latest": f(15220, "contracts", "3 COT reports 2026-01-27..2026-05-12", P + "cftc_fut_disagg_txt_2026.zip"),
 "retail_share": RETAIL_NONE(""),
 "commercial_share_cot": cot(None, 1.0, "producer/merchant", "2026 only (3 reports)."),
 "nonreportable_share_cot": cot(None, 44.3, "nonreportable", "2026 only (3 reports)."),
 "market_maker_programs": f("Micro Copper Market Development Program with two-sided quoting obligations, 2022-05-01..2025-01-31", None, "covers the pilot window", P + "cftc_rules01162410870_MHG_MDP_mod2024.txt", [quote removed: 27 words] "Hours RTH 07:00-12:00 CT and ETH 17:00-07:00 CT."),
 "automated_share": f(None, "% of volume", None, None, None, "CFTC studies cover HG, not MHG."),
 "median_spread_ticks": NONE_SPREAD("MHG"), "depth_best_level": NONE_DEPTH("MHG"), "touch_queue": NONE_QUEUE, "volume_per_minute": NONE_VPM,
 "scheduled_releases_per_week": RELEASES, "weekend_gap": WEEKEND, "jump_frequency": JUMPS_UNK,
 "research": by_ref("micro version of HG (same underlying)"),
})
C.append({"candidate": "HG",
 "product_name": f("Copper Futures", None, None, P + "cftc_ptc032320comex_DCB_5to10pct.txt", "Copper Futures                           111                  HG                   Primary"),
 "code": f("HG"),
 "contract_size": f(25000, "pounds", None, P + "comex_rulebook_ch111_HG.txt", "The contract unit shall be twenty-five thousand (25,000) pounds."),
 "tick_size": f(0.0005, "USD per pound", None, P + "comex_rulebook_ch111_HG.txt", "Prices shall be quoted in multiples of five one-hundredths of one cent per pound."),
 "tick_value": f(12.50, "USD", None, P + "cme_MHG_faq.html.txt", "$12.50 per contract", "From the MHG FAQ comparison table (Copper futures column)."),
 "launch_date": f(None, None, None, P + "cftc_ptc031819_dynamic_limits_2019.txt", None, "Not sourced; listed in 2019 and 2020 filings."),
 "globex_60_dates_pilot": f(True, None, "2023-11-01..2024-02-29", None, None, "Inferred from continuous listing (F12)."),
 "matching_algorithm": FIFO_SI_HG, "trading_hours": HOURS, "price_limits": LIMITS("Primary contract"), "limit_hit_days": LIMIT_HITS,
 "adv_window": f(None, "contracts/day", "2022-11..2023-10", None, None, "Not found in fetched CME text."),
 "adv_latest": f(None, "contracts/day", "Q2 2026", P + "cme_metals_update_2026-q3.html.txt", "Benchmark Copper (HG) futures averaged 258K ADOI during the quarter.", "Only open interest (258K ADOI) published; ADV not found."),
 "oi_window": f(201194, "contracts", "53 COT reports 2022-11-01..2023-10-31", P + "cftc_fut_disagg_txt_2023.zip"),
 "oi_latest": f(264823, "contracts", "52 COT reports", P + "cftc_fut_disagg_txt_2026.zip"),
 "retail_share": RETAIL_NONE("[quote removed: 18 words]"),
 "commercial_share_cot": cot(21.8, 27.9, "producer/merchant", "Swap 19.4% and 18.7%."),
 "nonreportable_share_cot": cot(7.7, 5.8, "nonreportable"),
 "market_maker_programs": f(None, None, None, None, None, "None found for HG futures; Asia-Pacific bank fee discount 2011-2014 is search-snippet only [unverified]."),
 "automated_share": f({"ATS_share": 70.2, "ATS_ATS": 52.2}, "% of volume", "2016-11-01..2018-10-31", P + "cftc_ats_update2_2019.txt", "[quote removed: 16 words]"),
 "median_spread_ticks": NONE_SPREAD("HG"), "depth_best_level": NONE_DEPTH("HG"), "touch_queue": NONE_QUEUE, "volume_per_minute": NONE_VPM,
 "scheduled_releases_per_week": RELEASES, "weekend_gap": WEEKEND, "jump_frequency": JUMPS_UNK,
 "research": research([r for r in R_GC if r["study"].startswith(("Haynes", "Elder", "none"))]),
})
OUT.write_text(json.dumps(C, indent=1, ensure_ascii=False))
print(len(C), "candidates;", sum(len(c) for c in C), "fields")
