# Stage E.0 research log: cluster K8 cross-cluster relationships

## 0. Header

- Region: K8 cross-cluster relationships (partition sections 2 and 3): legs of one mechanism in two of K1 to K7. Covered here: rates and equity index; the dollar and gold; the dollar and commodities; crude and CAD (and AUD, NZD); crude and equities; energy and rates; one cluster's announcement response used for another cluster's product; every "Flags for K8" line in the K1 to K7 logs.
- Traded exposures in scope: MNQ/NQ, M2K/RTY, MYM/YM; ZT, ZF, ZN, TN, ZB, UB; 6E, 6A, 6B, 6C, 6J, 6S, 6N; CL, NG, RB, HO; GC, SI, HG, PL; ZC, ZW, ZS, ZM, ZL, HE, LE; MBT. Signal legs only: ES/MES, NKD, 6M, MET.
- Worker: ClusterReader-K8-OpusHigh.
- Start: 2026-09-24 01:23 PDT. End: 2026-09-24 01:57 PDT.
- Stop reason by branch: (a) the 60-read cap was NOT reached (5 full-text reads); (b) every container 2 to 11 has at least 4 logged queries and its last 2 produced no new passing item (section 2); (c) every routed flag has a disposition (section 1: 47 rows; 4 read and passed, 4 duplicates or not-K8 rulings, 2 handled as searches, the rest rejected with reasons). The K6 log's section 4 was re-read at the end: unchanged, 9 flags, all disposed.
- Counts:
  - Items considered: 47 routed-flag rows (about 55 titles) plus about 650 listing lines from the container queries (many duplicates across queries; most rejected on title and grouped in section 3).
  - Passed pre-filter and logged in section 4: 7 (K8-001, 002, 003, 004, 006, 007, 008), plus K8-005, claimed and read in full, which did not survive (not cross-cluster).
  - Full-text reads: 5 (K8-001, K8-002, K8-005, K8-006, K8-008). Lede-level page reads for pre-filtering (not counted as full text): CME OpenMarkets soybean oil and crude, Milton FMR, Aligrithm, Quantpedia crude-equity strategy page, FEDS Note 2016, Beyond Passive refiners.
  - Abstract only: 3 (K8-003, K8-004, K8-007); full text blocked or not found for each (routes named in their blocks).
  - Blocked outright (no abstract either): none among passed items. Blocked or missing among screened items: Baltas and Karyampas (SSRN removed), Dobrev and Schaumburg (not found), Kinlay blog (HTTP 406 and Wayback 404), Quantpedia strategy pages (HTTP 466).
  - Rejected: R-K8-001 to R-K8-082 (82 lines; several group many titles).
  - [unverified] markers in section 4: 20.
- Researched without WebSearch or Firecrawl (session budget exhausted). Semantic Scholar (HTTP 429 throughout) and OpenAlex (daily budget exhausted) were unavailable; Crossref, CORE, arXiv, IDEAS, the Wayback Machine and direct pages were used.
- Registry: 8 lines appended (K8-001 to K8-008), append-only; three of them re-open items another cluster had claimed but not read in full (K4-008, K4-009, K2-017), each with a "read by K8; first claimed by K#" note.
- Notes for the lead (decisions not taken here): K3-001 ownership (F09); two K4-region items not in the registry (Geman and Li 2018, R-K8-058; Bu 2021, R-K8-071); one K1-region title not in the registry (Iwanaga and Sakemoto 2026, R-K8-048); one known cross-market paper not located (Dobrev and Schaumburg, R-K8-045).

## 1. Routed flags

Container 1 times: start 01:23, pre-filter done 01:33, full-text done 01:31 PDT (the K6 log was re-read at the end, see the note under the table).

| # | flag | from | disposition | registry id |
|---|---|---|---|---|
| F01 | Kurov, Olson, Wolfe (2024, J. Commodity Markets 10.1016/j.jcomm.2024.100446; SSRN 4573178), "Have the causal effects between equities, oil prices, and monetary policy changed over time?" (also flagged by K4 as "Basistha, Kurov & Wolfe", same title; the Crossref author list is Kurov, Olson, Wolfe) | K1, K4 | rejected at pre-filter, R-K8-001: Crossref abstract says it estimates "contemporaneous causal effects" identified from intraday volatility shifts; no lead or intraday predictive horizon | none |
| F02 | Zangelidis and Rezitis (2026, Resources Policy), realized-volatility HAR-VAR topology across commodity indices, copper, dollar index, NASDAQ | K1 | rejected, R-K8-002: volatility-spillover topology on daily realized volatilities; no return lead | none |
| F03 | Sharma (arXiv 1705.08022), macro forecasts in FX mean-reversion pairs | K2 | rejected, R-K8-003: arXiv abstract describes machine-learning forecasts of macro variables blended into a currency pairs strategy; macro-variable frequency, no intraday horizon | none |
| F04 | Alquist, Ellwanger, Jin (2020, JFM), oil inventory news and asset markets | K2, K3, K4 | READ in full (claimed by K4 as K4-008, "not read"); passed | K8-001 |
| F05 | K2 note: K8 should search rates-equity and rates-energy itself | K2 | handled in containers 2 and 5 | n/a |
| F06 | Aligrithm, "FX Edge Lives in Other Markets (cross-asset series)" (practitioner) | K3 | rejected, R-K8-004: lede read; its sources are monthly ("next month's log change") or daily-rebalanced network momentum on 64 futures (Pu, Roberts, Dong, Zohren), gross of costs | none |
| F07 | Peng, Chollete, Hughen (2026, SSRN 6524301), "Forecasting Volatility of Currencies and Oil with Brown Firms: A Mixed-frequency Approach" | K3 | rejected, R-K8-005: volatility forecasting, mixed-frequency (MIDAS-type), no intraday trade | none |
| F08 | Quantpedia "equity-momentum-spillover-to-currencies" and "stock-and-bond-returns-predict-currency-returns" | K3 | rejected, R-K8-006: pages return HTTP 466 now (HTTP 500 for K3), no Wayback copy; the second one's source is described by Aligrithm (F06) as a monthly forecast; the first is title only, horizon [unverified] | none |
| F09 | K3 ownership note on K3-001 (Melvin and Prins: non-US equity returns as the signal for the month-end FX fix trade) | K3 | not a K8 read: K3-001 is read by K3; whether an equity-index signal makes it K8's is an ownership decision reserved for the lead | K3-001 |
| F10 | Alturki and Kurov (2022, JFM), "Market inefficiencies surrounding energy announcements" | K4 | READ in full through the dissertation version (claimed by K4 as K4-009, abstract only); passed | K8-002 |
| F11 | Quantpedia "Crude Oil Predicts Equity Returns" | K4 | rejected, R-K8-007: page read; "Period of Rebalancing Monthly"; source paper uses monthly oil returns | none |
| F12 | Hao, He, Ma (2023, JFM 10.1002/fut.22410), "[quote removed: 16 words]" | K4 | rejected, R-K8-008: Crossref abstract; volatility spillover by session (intraday versus overnight realized volatility), no return lead; the only result for the XFA is that "the US stock market dominates intraday volatility spillover to the oil market" | none |
| F13 | Rosa (2013), NY Fed SR 598: FOMC moves energy through the dollar | K4 | duplicate: read by K4 as K4-025; the dollar-channel passage is P-K4-025-a ("[quote removed: 16 words]"). Not re-read. The mechanism is contemporaneous (1-hour window) | K4-025 |
| F14 | Nowak and Anderson (2014, JBF), public information and trading frequency in airline stocks | K4 | rejected, R-K8-009: single stocks (off-universe); trading intensity, not returns | none |
| F15 | Wu, Guan, Myers (2010, JFM), corn and crude volatility spillover and cross-hedging | K4 | rejected, R-K8-010: abstract: a volatility spillover model from crude to corn cash and futures, time-varying, used for cross-hedging; no intraday horizon stated | none |
| F16 | "Spillover Effects of Energy and Grain Futures Volatility" (J. Agricultural Economics 2025, agr.70089) and Zhang (Agribusiness 2026) "...WTI, Natural Gas, and EUA Futures on U.S. Wheat, Corn, and Soybean Markets" | K4, K6 | rejected, R-K8-011: volatility spillover (titles and flaggers' notes); no intraday return lead. Title-level only; the two may be one paper | none |
| F17 | Chiang and Hughen (2017, JBF 10.1016/j.jbankfin.2017.02.012), "Do oil futures prices predict stock returns?" | K4 | rejected, R-K8-012: abstract: the curvature factor "predicts monthly stock returns" | none |
| F18 | Quantpedia blog "Financialization of crude oil market" | K4 | rejected, R-K8-013: variance decomposition of crude returns on VIX and S&P 500 over ten years; no intraday lead (title and flagger's note; not fetched: Quantpedia HTTP 466) | none |
| F19 | Milton FMR, "Pairs Trading An Advanced Strategy: CAD – Crude Oil" | K4 | rejected, R-K8-014: lede read; cointegration spread with z-scores on the "last 8 trading days", backtest 01.2018 to 05.2021; daily, multi-day holds | none |
| F20 | arXiv 1209.0900 (biofuels wavelet coherence) and 1210.6080 ("Food for fuel") | K4, K6 | rejected, R-K8-015: abstracts read; wavelet co-movement "strongly connected at low frequencies"; 1210.6080 is an energy-policy essay | none |
| F21 | gold against the dollar and real rates (no source pinned) | K5 | handled as container 3 searches | n/a |
| F22 | Wright Blogs, "Metals as Macro Signals" | K5 | rejected, R-K8-016: macro commentary (title); no intraday mechanism | none |
| F23 | Baur and Kuck (2020, FRL), "The timing of the flight to gold" | K5 | passed; abstract only (SSRN full text blocked) | K8-003 |
| F24 | Semeyutin, Gozgor, Lau (2021, Energy Economics), co-jumps on oil, gold, copper | K5 | rejected, R-K8-017: CORE abstract read; one-minute data but the question is portfolio allocation and diversification under contemporaneous co-jumps, no lead or trading response | none |
| F25 | arXiv 2409.08355, copper and S&P 500 GARCH-MIDAS/DCC-MIDAS | K5 | rejected, R-K8-018: abstract; low-frequency macro drivers of long-run correlation | none |
| F26 | Quantpedia "Cross-asset price-based regimes for gold" | K5 | rejected, R-K8-019: allocation regimes (title; page returns HTTP 466); no intraday indication | none |
| F27 | Ebrahimi and Ferris (2025, JFM 10.1002/fut.70074), gold jump risk and expected stock returns | K5 | rejected, R-K8-020: abstract; option-implied disaster index predicting expected (monthly-horizon) stock returns | none |
| F28 | CME OpenMarkets (2023), "Are Soybean Oil and Crude Oil Playing a Game of Tag?" | K6 | rejected, R-K8-021: read via Wayback; the claimed lead is months ("[quote removed: 17 words]") | none |
| F29 | CME Articles (2021), "Energy Demand Revives Soybean Complex Trading Dynamics" | K6 | rejected, R-K8-022: title; biofuel demand commentary, no intraday mechanism | none |
| F30 | CME education, grain benchmarks and equities in downturns | K6 | rejected, R-K8-023: title; crisis-period co-movement | none |
| F31 | Cao, Heckelei, Ionici (2024, JCM), "USDA reports affect the stock market, too" | K6 | rejected, R-K8-024: abstract; responses of individual food-sector stocks (off-universe) to USDA surprises; no index-futures leg | none |
| F32 | CFTC OCE (2024), agricultural swaps and equity markets in COVID | K6 | rejected, R-K8-025: title; crisis co-movement of swap positions | none |
| F33 | CFTC OCE, "Convective Risk Flows in Commodity Futures Markets" | K6 | rejected, R-K8-026: daily positions conditioned on VIX (flagger's note); no intraday horizon | none |
| F34 | K6-032 (Avileis and Swanson, EPA/CARB announcements and the soybean complex) | K6 | not K8: the lead ruled it stays in K6 (non-CME signal belongs to the traded product's cluster) | K6-032 |
| F35 | Conlon, Corbet, Oxley (2024, JFM 10.1002/fut.22541), investor sentiment, unexpected inflation and bitcoin basis | K7 | sentiment, shelved (R-K8-027) | none |
| F36 | Kose et al. (2024, JFM 10.1002/fut.22487), bitcoin price and price uncertainty | K7 | rejected, R-K8-028: SVAR on daily and weekly data | none |
| F37 | Aalborg et al. (2018, SSRN 3233977) | K7 | rejected, R-K8-029: daily drivers (flagger's note and title) | none |
| F38 | Mourey, Shahrour, Șoiman (2025, SSRN 5382090), crypto-stock weekend effect | K7 | passed; abstract only | K8-004 |
| F39 | arXiv 2505.14655, (Micro)Strategy and bitcoin | K7 | rejected, R-K8-030: abstract: daily log returns of 39 single stocks | none |
| F40 | Krause (2026, SSRN 6925619); Lee (2024, SSRN 5033066), bitcoin ETF-era correlations | K7 | rejected, R-K8-031: correlation-regime change, daily (titles and flagger's note) | none |
| F41 | Shakourloo (2026, SSRN 6377464), bitcoin and global macro variables | K7 | rejected, R-K8-032: Crossref abstract; copula Granger causality in a threshold VAR on macro-financial tail shocks; no intraday horizon | none |
| F42 | Joo (2023, SSRN 4355765), hedging bitcoin with HG, NG, GC, CL | K7 | rejected, R-K8-033: hedge ratios, daily | none |
| F43 | Mazur (2024), Spot Bitcoin ETF (K7-027) | K7 | duplicate of K7-027 (read by K7); ETF flow substitution is daily; not a K8 passing item | K7-027 |
| F44 | CME economic research on bitcoin and equities, bitcoin and gold (2025, 2026) | K7 | rejected, R-K8-034: correlation-regime commentary (titles; the Wayback CDX listing for OpenMarkets economics shows these as macro commentary) | none |
| F45 | Pinchuk (K7-026): 5-year note futures as a control for bitcoin's CPI response | K7 | duplicate of K7-026 (read by K7); rates enter only as a control; no rates-to-bitcoin trading relation is claimed | K7-026 |
| F46 | Quantpedia blog items on bitcoin and gold or equities (five titles) | K7 | rejected, R-K8-035: allocation, dual momentum and ETF-spread ideas, daily or longer (titles) | none |
| F47 | Alquist et al. (K2's mention) | K2 | duplicate of F04 | K8-001 |

K6 re-read note: the lead confirmed at the start that K6 section 4 is final (9 flags; F28 to F34 and F16, F20 above cover them).

## 2. Containers

Tools used: Crossref REST API (bibliographic query; ISSN filter for JFM 1096-9934 and J. Financial Markets 1386-4181; DOI-prefix filter for the Federal Reserve Board 10.17016 and the New York Fed 10.59576), CORE API v3 (search and records), arXiv API, Wayback Machine copies of SSRN abstract pages, IDEAS abstract pages, the AUT DSpace API, Quantocracy site search, direct blog and agency listings, and one DuckDuckGo HTML results page fetched by curl (it located the K8-006 working paper; later DuckDuckGo requests returned a bot challenge). Semantic Scholar returned HTTP 429 on every attempt and OpenAlex reported its daily budget exhausted, so neither contributed.

| # | container | queries (logged) | start | pre-filter done | full-text done | new passing items |
|---|---|---|---|---|---|---|
| 1 | Routed flags | one lookup per flag: Crossref title lookups (2 batches), Wayback SSRN pages, arXiv id_list, IDEAS, CORE, Quantocracy, CME OpenMarkets via Wayback CDX, direct pages | 01:23 | 01:33 | 01:31 | K8-001, K8-002 (full text), K8-003, K8-004 (abstract only) |
| 2 | Rates and equity-index intraday lead-lag | q2.1 Crossref "intraday lead-lag Treasury bond futures stock index futures"; q2.2 Crossref "high-frequency price discovery across stock and bond futures markets cross-market"; q2.3 Crossref "high-frequency lead-lag effects cross-asset linkages multi-asset lagged adjustment model"; q2.4 Crossref "Dobrev Schaumburg high-frequency cross-market trading"; q2.5 Crossref "stock bond return correlation intraday five-minute futures lead"; arXiv title search "lead AND lag AND asset"; q2.6 Crossref "cross-market trading high frequency Treasury E-mini lead lag Federal Reserve"; q2.7 Crossref "Dobrev Schaumburg cross-market"; q2.8 Crossref "bond market reaction predicts stock market reaction macroeconomic announcement minutes futures"; q2.9 Crossref "interest rate futures returns predict equity index futures returns high frequency"; q2.10 Crossref "cross-asset intraday momentum first half-hour ..."; q2.11 Crossref "overnight return of one market predicts intraday return of another market futures spillover" | 01:33 | 01:36 (q2.10-2.11 at 01:53) | 01:51 | K8-008 (full text, found through a CORE record of the AUT repository while re-trying K2-017). K8-005 read and dropped. The last two queries (q2.10, q2.11) produced nothing new |
| 3 | Dollar and gold; dollar and commodities | q3.1 Crossref "intraday gold futures dollar exchange rate high-frequency lead-lag"; q3.2 Crossref "gold price reaction US dollar intraday macroeconomic news high frequency co-movement"; q3.3 Crossref "commodity currencies commodity futures intraday five-minute Granger causality"; q3.4 Crossref "gold safe haven intraday stock market crash high frequency minutes"; q3.5 Crossref "gold real interest rates TIPS breakeven intraday high-frequency response"; q3.6 Crossref "dollar index futures commodity futures high frequency spillover minute" | 01:36 | 01:39 | n/a | none beyond K8-003 (flag) and K8-006 (found by q3.3/q4.1); q3.5 and q3.6 produced nothing |
| 4 | Crude and CAD; AUD, NZD | q4.1 Crossref "exchange rates and commodity prices measuring causality at multiple horizons"; q4.2 Crossref "oil price Canadian dollar high frequency intraday causality"; q4.3 Crossref "Australian dollar gold price intraday high-frequency lead lag commodity currency"; q4.4 Crossref "commodity currency exchange rate response to oil price jumps high frequency co-jumps"; q4.5 Crossref "crude oil inventory announcement exchange rate Canadian dollar response intraday" | 01:37 | 01:40 | 01:38 | K8-006 (full text); q4.4 and q4.5 produced nothing |
| 5 | Crude and equities; energy and rates | q5.1 Crossref "crude oil futures stock index futures intraday lead-lag high-frequency returns"; q5.2 CORE title search oil AND (stock OR equity) AND (intraday OR high-frequency); q5.3 CORE title search (oil OR crude) AND (inflation OR breakeven) AND (high-frequency OR intraday OR daily); q5.4 Crossref Fed-prefix "oil prices inflation compensation" (a second Fed-prefix query, "oil price breakeven inflation", failed with a Crossref error); q5.5 arXiv abs:oil AND abs:equity AND abs:intraday (no hits); q5.6 Crossref JFM-ISSN "crude oil stock market intraday high-frequency" | 01:39 | 01:43 | n/a | K8-007 (abstract only, from q5.2); q5.5 and q5.6 produced nothing |
| 6 | Same scheduled release, one market's first-minutes response predicting another's | q6.1 Crossref JFM-ISSN "macroeconomic announcement cross-market stock bond futures response speed"; q6.2 Crossref "which market reacts first to macroeconomic news stock bond foreign exchange futures seconds"; q6.3 CORE title search announcement AND (cross-market OR cross-asset OR spillover) AND (intraday OR high-frequency OR minute); q6.4 Crossref "FOMC announcement intraday transmission dollar gold crude oil futures response sequence"; q6.5 Crossref "employment report nonfarm payroll intraday reaction equity bond currency commodity futures cross-asset" | 01:42 | 01:43 | n/a | none (K8-001 and the Rosa dollar channel, K4-025, are the items for this container) |
| 7 | JFM and J. Financial Markets | q7.1 JFM-ISSN "cross-market lead-lag intraday currency commodity equity futures"; q7.2 JFM-ISSN "gold futures intraday stock market dollar spillover"; q7.3 JFinMkts-ISSN "cross-market information transmission intraday futures lead lag price discovery"; q7.4 JFinMkts-ISSN "stock bond currency commodity high frequency macroeconomic news cross-asset" (plus q5.6 and q6.1, which were JFM-ISSN queries) | 01:43 | 01:44 | n/a | none |
| 8 | Fed, NY Fed, BIS, CFTC OCE | Fed prefix: "cross-market trading high frequency", "lead lag Treasury equity futures intraday", "stock bond correlation intraday", "oil prices inflation compensation"; NY Fed prefix: "cross-market trading high frequency", "stock bond intraday lead"; CFTC OCE research-paper listing (first page); BIS: CORE query and the BIS working-paper listing | 01:35 | 01:45 | n/a | none (the FEDS note was read at lede level and rejected) |
| 9 | arXiv q-fin.TR, q-fin.ST | q9.1 cat:q-fin.ST AND abs:"lead-lag" AND abs:futures; q9.2 cat:q-fin.TR AND abs:"cross-asset"; q9.3 abs:gold AND abs:intraday (first form with equity/stock/dollar returned nothing; re-run); q9.4 abs:oil AND abs:"high-frequency" AND (exchange rate OR stock OR equity OR bond) | 01:44 | 01:51 | n/a | none (arXiv returned "Rate exceeded" once; queries were re-run after pauses) |
| 10 | Quantpedia (to primary paper) | Quantpedia pages now return HTTP 466 to curl, so discovery went through Quantocracy: "quantpedia intraday", "quantpedia cross-asset", "quantpedia lead", "quantpedia bonds equities", "quantpedia commodities currencies"; plus the Quantpedia pages for F08, F11, F18, F26 | 01:46 | 01:48 | n/a | none |
| 11 | Practitioner blogs (discovery only) | Quantocracy: "cross-asset intraday", "lead-lag", "bonds stocks intraday", "oil stocks", "gold dollar", "treasury equity" (the last three returned only the site sidebar); Quantitative Brokers blog index; Kinlay search (live HTTP 406; Wayback 404); Robot Wealth search "cross asset"; Carver (qoppac) search "intraday"; CME OpenMarkets economics and energy URL listings through the Wayback CDX API | 01:26 | 01:49 | n/a | none |
| + | Named author Alexander Kurov | IDEAS author page https://ideas.repec.org/f/pku378.html (31 works listed) checked against the registry | 01:28 | 01:29 | 01:31 | K8-002 (Alturki and Kurov, via the WVU dissertation). The other cross-cluster Kurov paper (Kurov, Olson, Wolfe 2024) is rejected (R-K8-001). His other listed works are single-product (announcement effects on one product), sentiment (Twitter, presidential tweets: shelved), or already in the registry (K2-007, K3-007, K3-034, K3-035, K4-002, K4-010, K4-011, K4-012, K4-029, K5-030, K1-015, K1-016); the one other cross-cluster title, Kurov, Olson, Zaynutdinova (2022, JBF) "When does the fed care about stock prices?", is R-K8-082 |

## 3. Rejected items

R-K8-001 to R-K8-035 are the routed flags rejected in section 1 (reasons given there). Items below come from the container queries. "Title" means rejected on the title (and journal or listing context) alone; "abstract" means the abstract was read.

- R-K8-036 | C2 q2.1, q2.2, q2.5 | index-versus-cash and index-versus-options lead-lag studies (Korea, China, Malaysia, Australia, Taiwan, Vietnam, Turkey, Netherlands; Frino, Walter, West 2000; de Jong and Donders 1998; Fung, Lau, Tse 2015; Kim, Szakmary, Schwarz 1999; Hou and Li 2012 and similar) | one cluster (equity) or non-CME; title.
- R-K8-037 | C2 q2.1, q2.5, q6.2 | Martinez and Tse (2008, JFM), intraday volatility in bond, FX and stock-index futures | see K3-030 (panel, claimed and read by K3).
- R-K8-038 | C2, C8 | Andersen, Bollerslev, Diebold, Vega (2007; IFDP 871), real-time price discovery in stock, bond and FX markets | see K2-015 (panel, read by K2; its [K1][K2][K3] passages apply). Contemporaneous announcement responses, no cross-market lead.
- R-K8-039 | C2 q2.5, C6 q6.1 | Christiansen and Ranaldo (2007, JFM), realized bond-stock correlation and macro announcements | abstract: announcement-day effect on daily realized correlation; no lead.
- R-K8-040 | C2 q2.3 | Buccheri, Corsi, Peluso (2020, JBES), multi-asset lagged adjustment (claimed as K8-005, full text read) | the application is NYSE stocks and SPY only; "cross-asset" means across stocks.
- R-K8-041 | C2 arXiv | arXiv 1111.7103 (Huth and Abergel, futures/stocks in one equity market), 1708.03992 (NASDAQ-100 assets), 1401.0462 (equities), 2209.00268 (regime clustering of asset-class indices, low frequency), 1712.09854, 1612.01232, 1303.4871 (methods), 1906.10388 (FX only), 2201.02040 (crypto only), 2511.00390, 1909.10807, 2501.03171 | abstracts or titles: one cluster, non-CME or method-only.
- R-K8-042 | C2 q2.9 | Chevallier and Sévi (2014, Energy Studies Review; SSRN 2292496), "A fear index to predict oil futures returns" | abstract (Wayback SSRN): oil's own variance risk premium predicting WTI excess returns; single cluster (K4), not intraday.
- R-K8-043 | C2 q2.9 | Zhang (SSRN 5055238/5025599), commodity sentiment predicting S&P 500 index futures | sentiment, shelved.
- R-K8-044 | C2 q2.9 | Thomakos, Wang, Wu (2008, JFM), Eurodollar and Treasury futures intraday covariance | abstract: both legs K2.
- R-K8-045 | C2 q2.4, q2.6, q2.7 | Dobrev and Schaumburg, "High-frequency cross-market trading: model free measurement and applications" (known title) | NOT FOUND: Crossref returned only the authors' volatility-estimation papers (NBER w15533, J. Econometrics 2012, IFDP 2012.1078); no copy located. Open lead for the lead; its content is [unverified]. Other hits (SSRN 3233332 HFT in Treasuries around news; Treasury trading at the close = K2-003; Chaboud et al.) are single-cluster or duplicates.
- R-K8-046 | C2 q2.8 | single-stock event studies (splits, dividends, green bonds, budgets) | title: off-topic.
- R-K8-047 | C2 q2.9 | Puri, Kuan, Philippatos (rate futures own activity); Smales (Australian rate futures); Procasky and Yin (2022, JFM, HY equity and CDS indexes); Seo, Byun, Kim (options open interest); Wang and Balvers; Shang; Jiranyakul | title: one cluster, off-universe or low frequency.
- R-K8-048 | C2 q2.10, q2.11 | Iwanaga and Sakemoto (2026, NAJEF), overnight return and first half-hour return of US indices; Aleti, Bollerslev, Siggaard (SSRN 4388560), factor returns predicting intraday market returns; Chinese metal and crude futures night-trading items | one cluster (K1) or non-CME. Note for the lead: the Iwanaga and Sakemoto title is K1's region and is not in the registry.
- R-K8-049 | C3 q3.1 | Orlowski (SSRN 5057292), dollar elasticity of gold by fed funds zones | abstract (Wayback SSRN): contemporaneous regressions by interest-rate regime; no intraday horizon.
- R-K8-050 | C3 q3.2 | Song and Bhattacharyya (SSRN 3798844), intraday impact of US news on several asset classes | abstract: separate responses per instrument, no cross-product signal (a panel outside K8's region; not claimed).
- R-K8-051 | C3 q3.2 | Evans (2011, JBF), intraday jumps and US macro news | title: jump responses by market, no cross-product signal (panel; not claimed by K8).
- R-K8-052 | C3 q3.2, C4 q4.3 | Haque, Topal, Lilford (2015), gold and AUD; Yang, Lin, Chen (SSRN 2137108), dollar, oil and gold in time-frequency space; Wang and Chueh (2013, Economic Modelling), rates, dollar, gold, oil transmission; Hatzinikolaou and Polasek (2005); Simpson (2002) | titles: cointegration or time-frequency analysis at daily or lower frequency.
- R-K8-053 | C3 q3.4 | gold safe-haven studies (Triki and Ben Maatoug 2021; Dutta, Das, Jana 2020; Chen and Wang 2018; Hood and Malik 2013; Chkili 2017; Indian and Chinese market items; tokenized-gold items) | titles: daily or weekly safe-haven regressions, mostly non-US equity markets.
- R-K8-054 | C3 q3.5 | Faust, Rogers, Wang, Wright (IFDP 784), high-frequency response of exchange rates and interest rates to announcements | title: joint announcement responses (K2, K3), no cross-product signal (panel; not claimed by K8).
- R-K8-055 | C3 q3.6 | Xiang and Borjigin (2024, JFM), EPU and commodity futures; Chinese soybean and commodity-sector spillover items; cross-commodity arbitrage in crude | titles: daily spillover networks, non-CME or one cluster.
- R-K8-056 | C3 q3.3 | Ahmed (2020, Economics Letters; SSRN 3478350), "Commodity currencies and causality: Some high-frequency evidence" | abstract (Wayback SSRN): one natural experiment (the 14 Sep 2019 Saudi refinery attack), cross-section of 30 currencies; not a repeatable intraday rule.
- R-K8-057 | C3 q3.3 | Belasen and Demirer (SSRN 3128354), commodity-currencies causality | abstract: return and volatility spillover tests, no intraday horizon stated.
- R-K8-058 | C4 q4.5 | Geman and Li (2018, J. Energy Markets), intraday market response to crude inventory shocks | abstract (risk.net): CL only; K4's region. Not in the registry; the lead may route it to K4 (it reports a 10:20-10:25 ET pre-release move).
- R-K8-059 | C4 q4.3, q4.4 | Jawadi, Louhichi, Ameur (2019, Energy Journal), oil and USD co-jumps for volatility forecasting; Koike (SSRN 2924301), S&P 500 and its derivatives; Baltas and Karyampas (SSRN 2121570), co-jumps within and across asset classes | abstracts, and the Baltas-Karyampas SSRN page says the paper was removed (title only): volatility forecasting, one cluster, or contemporaneous co-jumps.
- R-K8-060 | C3 q3.3, C4 | Kearns (2007), Groen and Pesenti (2010), Capelle-Blancard and Coulibaly; Esposti (2026) | titles: low-frequency commodity-currency or commodity-network studies.
- R-K8-061 | C4 q4.2 | Benhmad (2012), wavelet Granger causality oil and dollar; Nazlioglu and Soytas (2012), panel cointegration oil, ags, dollar; De Schryder and Peersman | titles: low frequency.
- R-K8-062 | C5 q5.1 | Chinese index-futures lead-lag and INE crude items; Echaust, Just, Kliber (hedging) | titles: non-CME or hedging.
- R-K8-063 | C5 q5.2 | coffee and crude weekly GARCH items; "Forecasting oil prices: high-frequency financial data are indeed useful" (daily financial predictors, monthly oil); "Oil shocks and directional predictability of macroeconomic uncertainties" (daily); "Intraday pair trading strategies on high frequency data: the case of oil companies" (single stocks) | abstracts in CORE: low frequency or off-universe.
- R-K8-064 | C5 q5.3 | "Measuring Oil Price Shocks" (CORE 323060203), "Oil supply shocks and inflation tail risks", "Ranking of US macroeconomic news impacting WTI crude oil volatility risk" | abstracts in CORE: macro-level shock measurement, or single-cluster (K4) volatility.
- R-K8-065 | C5 q5.4 | FEDS Note (2016), "The Relationship Between Oil Prices and Inflation Compensation" (10.17016/2573-2129.19) | lede read: "we start with a simple daily regression"; daily and contemporaneous.
- R-K8-066 | C9 q9.4 | Baruník et al., arXiv 1307.5981, oil-stocks diversification with a dynamic copula and high-frequency data | abstract: dependence forecasting for diversification; no lead.
- R-K8-067 | C5 q5.6, C7 q7.1 | Cui and Gong (2026, JFM), equity capital-gains overhang and crude volatility (monthly-scale); Dark (2021, JFM), oil price rises leading equity-market beliefs and preferences (abstract: option-implied beliefs, no intraday horizon); INE-China volatility items | abstracts or titles.
- R-K8-068 | C6 q6.1 | regime switching in daily stock-index and Treasury futures returns (2009, JFM, fut.20439, abstract: daily); second-moment response to announcements (2018, JFM, fut.21898, abstract: volatility and jumps by market); currency carry and macro news (2016, JFM); investor attention and announcements in stock-index futures (2015, JFM) | abstracts or titles: daily, volatility-only or one cluster.
- R-K8-069 | C6 q6.2 | Kraeussl and Canto (SSRN 925180), European index futures interactions; Kim, McKenzie, Faff (2004), announcement responses in US bond, stock and FX markets; Evans thesis (CORE 161880573), euro FX | titles or CORE abstract: equity-only (non-CME), a per-market panel, or one market.
- R-K8-070 | C6 q6.3 | single-market announcement-volatility studies (FX surveys, JGB futures, euro FX, Treasury long memory, USD/MXN) | titles.
- R-K8-071 | C6 q6.4, q6.5 | Bu (SSRN 3996860/3964392), CL, RB, HO responses to inventory news (abstract: energy only; K4's region, not in the registry; the lead may route it to K4); Iwanaga and Sakemoto (SSRN 4622968), equity-futures and currency cross-momentum portfolios (abstract: momentum portfolio sorts; no intraday horizon stated); Donninger (SSRN 2544445), short VIX futures on FOMC days (K1); Miao and Yang (SSRN 4680994) = K4-007 | abstracts or titles.
- R-K8-072 | C7 q7.1, q7.2 | JFM lists: FX intraday reversals (K3), dollar index futures efficiency (1990, daily), gold futures noise trading (1989 = K5-022), gold price discovery spot/futures/ETF (K5-021), hedging-effectiveness items | titles: one cluster or duplicates.
- R-K8-073 | C7 q7.3, q7.4 | Underwood (2009, JFinMkts), cross-market information content of stock and bond order flow (abstract: aggregate order imbalances "explaining cross-market returns", contemporaneous; horizon not stated); Guidolin, Hansen, Pedio (2019), crisis contagion (title); Bangsgaard and Kokholm (2024) = K1-003; intraday time-series momentum global evidence (panel, K1); climate risk and commodity-currency realized volatility (daily) | abstracts or titles.
- R-K8-074 | C8 | Fed and NY Fed DOI-prefix lists: HFT and hard information (FEDS 2014-033), EBS FX items (K3-032, K3-033 region), Treasury liquidity notes, off-the-run Treasury items, basis-trade notes | titles: one cluster.
- R-K8-075 | C8 | CFTC OCE research listing (first page): stop orders in ES, ZN, CL (= K4-043, panel), agricultural swaps and equities (= F32), basis trade (= K2-009), interest-rate swap usage | titles: no cross-market intraday item.
- R-K8-076 | C8 | BIS working-paper listing and CORE query; "Common intraday periodicity" (CORE 6454838); euro-area CDS and bonds intraday | titles: within-market or off-universe.
- R-K8-077 | C9 | arXiv 1102.2138 (S&P 500 leads rates, monthly and weekly data per the abstract), 2608.24703 (clustering method), 2605.30442 (crypto, FX and S&P 500 correlation networks, rolling daily), 2607.00475 (portfolio timing policies on sixteen CME futures, no intraday horizon in the abstract), 1910.13729 (VIX and VIX futures, K1), 1811.09312 (stock-pairs estimation method), 1912.12590 (gold hedge coefficient, low frequency), 2304.05517 (commodities and EPU, low frequency) | abstracts or titles.
- R-K8-078 | C10 | Quantpedia titles surfaced through Quantocracy: inflation data for gold and Treasury strategies (monthly CPI), dual momentum gold and bitcoin, the attention factor linking crypto and equities (attention-based; sentiment, shelved), liquidity fragility across asset classes, pre-announcement drift for BoE, BoJ, SNB (one market each), equities, bonds and commodities against the dollar (long-term), CTA and ETF momentum, clustering and allocation items | titles.
- R-K8-079 | C11 | Beyond Passive, "A Cross-Asset Lead-Lag Trade in US Refiners" | lede read: crack spread (K4) leading refiner stocks (single stocks, off-universe).
- R-K8-080 | C11 | Myalo, "Does High Interest Rate Volatility Predict Market Turbulence?" (title; page text not extractable); Quantitative Brokers blog index (Treasury, roll and liquidity posts, no cross-market item); Robot Wealth (crypto cross-sectional momentum); Carver (no cross-asset intraday post); Kinlay (blocked: live HTTP 406, Wayback 404) | titles or blocked.
- R-K8-081 | C11 | CME OpenMarkets economics and energy titles from the Wayback CDX listing (for example "Why Is Gold Outpacing the Stock Market", "The Flight To US Dollar", "Crude Oil: Cause or Effect of Inflation", "Why Bitcoin's Relationship with Equities Has Changed", "Could Higher Rates and Lower Equities Come into Conflict") | titles: economist commentary on multi-week or multi-month co-movement.
- R-K8-082 | Kurov seed | Kurov, Olson, Zaynutdinova (2022, JBF), "When does the fed care about stock prices?" | title: monetary-policy reaction to stock prices; policy-level, no intraday trade.

## 4. Passed items

### K8-001 (read by K8; first claimed by K4 as K4-008, not read there)
- Citation: Alquist, R., Ellwanger, R., Jin, J. [quote removed: 19 words] 40(7). DOI 10.1002/fut.22096. Working paper: Bank of Canada Staff Working Paper 2020-8 (last updated 23 March 2020). One source.
- Retrieval: full text of the working paper. URL read: https://www.bankofcanada.ca/wp-content/uploads/2020/03/swp2020-8.pdf (curl, pdftotext), located through https://ideas.repec.org/p/bca/bocawp/20-8.html. The JFM version was not read (Wiley paywall); numbers are from the working paper.
- Mechanism: EIA Weekly Petroleum Status Report inventory surprises move WTI futures inside a [-5, +10]-minute window; used as an instrument, that oil move is associated, inside the same window, with moves in the S&P 500 (SPY and sector ETFs), 2-, 5- and 10-year Treasury futures and USD exchange rates. After September 2008, higher oil goes with higher equities, lower 10-year futures and a weaker dollar, most against CAD, MXN, AUD, NZD. The relationship is contemporaneous within the 15-minute window; the paper does not test whether the non-oil leg lags the oil move.
- Legs: signal = WPSR surprise and the CL move it causes (K4). Responding legs = S&P 500 via SPY (K1 exposure: ES/MES leg only; NQ/RTY/YM not in the sample), ZT/ZF/ZN (K2), 6A, 6C, 6E, 6B, 6N and MXN (K3).
- Horizon: 15-minute window around 10:30 ET Wednesday release (09:30 CT); robustness at 5 and 30 minutes. Intraday.
- Cost assumptions: none (no trading exercise).
- Data window: October 2003 to October 2017; FX coverage shorter (AUD, CAD, EUR, GBP from April 2006; NZD, ZAR from July 2007; MXN from May 2009).
- Quality tells: identification-focused (IV, first-stage F above 56); a structural break at 2008M9 flips the equity and bond signs, so a pooled rule would be unstable; equities measured with ETFs, not futures; the bond results are called economically small by the authors; FX pre-crisis sample thin. No lead-lag or post-window drift reported.
- Verified passages:
  - P-K8-001-a (Non-technical summary): [quote removed: 48 words]
  - P-K8-001-b (Sec. 3.3, p. 7): [quote removed: 28 words]
  - P-K8-001-c (Sec. 4.2, p. 9): [quote removed: 24 words]
  - P-K8-001-d (Sec. 4.3, pp. 10-11): [quote removed: 84 words]
  - P-K8-001-e (Sec. 4.4, p. 11): [quote removed: 59 words]"
  - P-K8-001-f (Table 5, marginal effects post-2008M9, exchange-rate columns): "post-2008M9 ... 0.059*** 0.090*** 0.025*** 0.026*** 0.065*** 0.045*** 0.057***" (columns AUS, CAD, EUR, GBP, MXN, NZD, ZAR; the 10-year bond futures column reads "-0.0066***").
  - P-K8-001-g (Sec. 3.2, p. 7): "The sample period for all data except the exchange rates are 2003M10 to 2017M10."
  - P-K8-001-h (Sec. 4.5, p. 13): "[quote removed: 32 words]
- Numeric claims: equities -0.8% / +1.1% per +10% oil, pre/post crisis (P-K8-001-c); 10-year yield +0.7 bp per +10% oil post-crisis (P-K8-001-d); CAD elasticity 0.090 post-crisis, the largest of the currencies listed (P-K8-001-f); sample 2003M10 to 2017M10 (P-K8-001-g); robust to 5 and 30-minute windows (P-K8-001-h). The first-stage figures (for example crude -0.57% per one-s.d. crude surprise pre-crisis) are in Sec. 4.1 and were read; not needed for K8.
- Tags: new to the program (a cross-asset transmission of the EIA report; the CL response itself is K4's). Intraday-feasible: the window lies inside the XFA session (09:25 to 09:40 CT), but the evidence is contemporaneous; a trade on the lagging leg would need a lag the paper does not measure. Clusters: K4 (signal), K1, K2, K3 (responses).

### K8-002 (read by K8; first claimed by K4 as K4-009, abstract only there)
- Citation: Alturki, S., Kurov, A. (2022). "Market inefficiencies surrounding energy announcements." Journal of Futures Markets 42(1), 172-188. DOI 10.1002/fut.22264. Read as Essay 2 of Alturki, S. (2020), "Three Essays on Energy Markets," PhD dissertation, West Virginia University (chair A. Kurov), DOI 10.33915/etd.7647; the dissertation says "This essay is based on a paper coauthored with Alexander Kurov." One source; the JFM text may differ.
- Retrieval: full text of the dissertation. URL read: https://web.archive.org/web/2026id_/https://researchrepository.wvu.edu/cgi/viewcontent.cgi?article=8561&context=etd (Wayback copy of 2024-07-19; curl, pdftotext). Failed routes: the live WVU repository PDF (Cloudflare challenge page); Semantic Scholar (HTTP 429); Wiley (paywall).
- Mechanism: the CL return in the 30 minutes after the Tuesday API release predicts the CL return in the 60 minutes before Wednesday's EIA release (the CL part is K4's and is logged in K4-009). The cross-cluster part: the same post-API CL return predicts the return of oil-company stocks on EIA day, and the NYSE Arca Oil and Gas Index absorbs it in the first ten minutes after the 09:30 ET stock open; no predictability after 09:40 ET.
- Legs: signal = post-API CL return (K4). Responding leg = energy-sector equities (CRSP oil companies; NYSE Arca Oil and Gas Index). No equity-index future is tested; the equity leg is off-universe (a sector index, not NQ, RTY, YM or ES).
- Horizon: signal 15:30 to 16:00 CT Tuesday; equity response 08:30 to 08:40 CT Wednesday; CL response in the hour before 09:30 CT Wednesday.
- Cost assumptions: none in the Sharpe calculation (P-K8-002-e describes a mean over standard deviation Sharpe with no cost term).
- Data window: January 2011 to August 2019, 385 announcements (CRSP column to December 2018, 354).
- Quality tells: dissertation version; the energy-stock R2 is 0.026 at 09:30 to 09:40 ET; effect confined to low-liquidity, low-attention periods (for the CL part); "Large values" Sharpe on 77 events; Sharpe computed without costs.
- Verified passages:
  - P-K8-002-a (Sec. 2.4.4, p. 49): [quote removed: 38 words]"
  - P-K8-002-b (Sec. 2.4.4, p. 49): [quote removed: 32 words]
  - P-K8-002-c (Table 5, p. 59): "[quote removed: 39 words]".
  - P-K8-002-d (Sec. 2.4.1, p. 46): [quote removed: 29 words]"
  - P-K8-002-e (Table 8 note and body, p. 62): [quote removed: 38 words]".
- Numeric claims: energy-index slope 0.13 on the post-API CL return, 09:30 to 09:40 ET, R2 0.026, insignificant after 09:40 (P-K8-002-c); CL-only strategy Sharpe 0.67 full sample, 2.1 on extreme-decile events, no costs (P-K8-002-e; K4's domain). The JFM published figures are [unverified].
- Tags: new to the program (API-to-energy-equity open). Intraday-feasible: timing yes (signal read the evening before, response in the first 10 minutes of the cash open), but the responding leg is a sector index that the XFA cannot trade; the only traded-universe implication (ES, NQ, YM at the cash open) is not tested. Clusters: K4 (signal), K1 (off-universe sector equities).

### K8-003
- Citation: Baur, D. G., Kuck, K. [quote removed: 19 words] 33, 101187 (Crossref lists it as 2020; the SSRN page says "Finance Research Letters, Forthcoming", dated April 19, 2019). DOI 10.1016/j.frl.2019.05.005; SSRN 3243111. One source.
- Retrieval: abstract only. URL read: https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3243111 (Wayback copy of the SSRN abstract page; curl, BeautifulSoup). Failed routes: live SSRN (curl gets "Content Blocked"); Crossref (no abstract); Semantic Scholar (HTTP 429); OpenAlex (daily budget exhausted); CORE API (no record under the title); UWA research repository search (Cloudflare challenge). Everything beyond the abstract is [unverified].
- Mechanism: extreme negative 5-minute S&P 500 returns are followed by a positive gold reaction, and on days with extreme stock declines gold keeps rising after US stock trading hours; extreme daily equity declines accumulate over several hours.
- Legs: signal = S&P 500 5-minute return (K1; ES/MES are legs only, never traded). Traded = gold (GC/MGC, K5).
- Horizon: 5-minute signal; the gold response is "fast", with continuation after the US stock close (16:00 ET = 15:00 CT; the XFA flat time is 15:08 CT, so post-close continuation is only partly holdable).
- Cost assumptions: [unverified] (abstract silent; no trading exercise mentioned).
- Data window: 2007 to 2018, high-frequency intraday gold and S&P 500 (P-K8-003-a). Whether gold is spot or COMEX futures is [unverified].
- Quality tells: short letter; conditions on "extreme" negative returns, so the event count is small and the threshold choice matters; lead length in minutes [unverified].
- Verified passages:
  - P-K8-003-a (SSRN [quote removed: 33 words]
  - P-K8-003-b (SSRN abstract): [quote removed: 47 words]
  - P-K8-003-c (SSRN abstract): [quote removed: 23 words]
- Numeric claims: sample 2007 to 2018 (P-K8-003-a); 5-minute return frequency (P-K8-003-b). Response sizes, lags and thresholds [unverified].
- Tags: new to the program (flight-to-safety lead from the equity index to gold). Intraday-feasible: likely; the trigger and the fast response sit inside the session; the "continues post US stock trading hours" leg (after 15:00 CT) cannot be held past 15:08 CT. Clusters: K1 (signal), K5 (traded).

### K8-004
- Citation: Mourey, M., Shahrour, M. H., Șoiman, F. (2025). "A Crypto-Stock Weekend Effect: Predicting Monday Stock Returns Using Weekend Cryptocurrency Returns." SSRN working paper 5382090, 17 pages, posted 6 Aug 2025. DOI 10.2139/ssrn.5382090.
- Retrieval: abstract only. URL read: https://web.archive.org/web/2026/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5382090 (Wayback copy; curl, BeautifulSoup). Failed routes: live SSRN (blocked); Crossref (no abstract); CORE (API error); Semantic Scholar (429). All detail beyond the abstract is [unverified].
- Mechanism: negative weekend crypto returns and higher weekend crypto volatility predict weaker Monday stock-index returns; the effect became clearer after the LUNA crash (mid-2022).
- Legs: signal = weekend crypto returns and volatility (K7; spot crypto; MBT is not open on weekends). Traded = stock indexes on Monday (K1; which indexes, and cash versus futures, [unverified]).
- Horizon: weekend signal, Monday return (definition [unverified]; if close-to-close, the Friday-close to Sunday-17:00-CT part is not tradeable, and the Sunday 17:00 CT open to Monday 15:08 CT part is).
- Cost assumptions: [unverified]. Data window: [unverified] (includes mid-2022 per the abstract).
- Quality tells: Bayesian regression with a Kalman filter; regime dependence (post-LUNA) suggests instability; working paper; no trading test mentioned in the abstract.
- Verified passages:
  - P-K8-004-a (SSRN abstract): "[quote removed: 21 words]"
  - P-K8-004-b (SSRN abstract): "[quote removed: 31 words]"
- Numeric claims: none in the abstract; all magnitudes [unverified].
- Tags: new to the program (weekend crypto move as a Monday equity-index signal; related in timing to D.1 family A session-clock gap handling). Intraday-feasible: partly; a rule can read the weekend crypto move at the Sunday 17:00 CT reopen and hold MNQ/M2K/MYM to 15:08 CT Monday; the paper's return window may include the untradeable weekend gap. Clusters: K7 (signal), K1 (traded).

### K8-006
- Citation: Zhang, H. J., Dufour, J.-M., Galbraith, J. W. [quote removed: 17 words] DOI 10.1016/j.jempfin.2015.10.005. SSRN 2369438. One source.
- Retrieval: full text of the authors' accepted version ("This version: September 2015", compiled 7 Feb 2016). URL read: https://jeanmariedufour.research.mcgill.ca/Zhang_Dufour_Galbraith_2014_CommoditypriceXRateCausality_W.pdf (curl, pdftotext). Found through a DuckDuckGo HTML results page fetched by curl; abstract also read at https://ideas.repec.org/a/eee/empfin/v36y2016icp100-120.html.
- Mechanism: Granger causality measured at several horizons between commodity prices and commodity-currency exchange rates. Causality runs mainly from the commodity to the currency, strongest at horizon one, and fades with horizon. At 5-minute frequency (Canada only) the evidence is weak in both directions, stronger from WTI to CAD at one step, and dies after the first step.
- Legs: signal = WTI crude (K4; also gold K5 and copper K5 at daily frequency). Traded = CAD/USD (K3, 6C); daily analysis also AUD (6A), NOK, CLP. Conditioning variable: S&P 500 (K1 leg).
- Horizon: 5-minute VAR with 11 lags ("only about one hour"); daily for the other pairs.
- Cost assumptions: none (causality measurement, no trading test).
- Data window: 5-minute CAD/USD, WTI, S&P 500 from 3 Jan 2005 to 31 Dec 2009 (CQG); daily 1986 to 2015.
- Quality tells: the 5-minute evidence is described by the authors as "weak"; causality measures are tiny in absolute terms (Figure 11 axis tops at 0.0024); the 5-minute sample ends 2009 and uses spot WTI/CAD from CQG (futures or spot not stated for the 5-minute series) [unverified]; no out-of-sample test (the authors list it as future work).
- Verified passages:
  - P-K8-006-a (Sec. 4 robustness, p. 15): [quote removed: 27 words]
  - P-K8-006-b (Sec. 4 robustness, p. 15): [quote removed: 52 words]
  - P-K8-006-c (Conclusion, p. 16): [quote removed: 30 words]
  - P-K8-006-d (Abstract, IDEAS and p. 1): [quote removed: 45 words]
  - P-K8-006-e (Table 1 note, p. 9): [quote removed: 17 words]
- Numeric claims: 5-minute window 2005-01-03 to 2009-12-31 (P-K8-006-a); causality concentrated at horizon one, i.e. 5 minutes (P-K8-006-b); VAR lag length 11 five-minute periods (P-K8-006-c). Figure 11 magnitudes (maximum axis 0.0024 for oil to CAD) are chart axes, not tabulated values; [unverified] as point estimates.
- Tags: new to the program (crude leading CAD at 5 minutes). Intraday-feasible: yes in timing (one-step, 5-minute lead, flat intraday), but the documented effect is weak and lasts one bar; a market-order 6C trade on it would need an edge larger than the 6C spread, which the paper does not address. Clusters: K4 (signal), K3 (traded), K1 (conditioning).

### K8-007
- Citation: Phan, D. H. B., Sharma, S. S., Narayan, P. K. (2016). "Intraday volatility interaction between the crude oil and equity markets." Journal of International Financial Markets, Institutions and Money 40, 1-13. DOI 10.1016/j.intfin.2015.07.007.
- Retrieval: abstract only. URL read: https://ideas.repec.org/a/eee/intfin/v40y2016icp1-13.html (curl, BeautifulSoup). Failed routes: Crossref (no abstract); Elsevier API text view (INVALID_INPUT without key); CORE (record without full text); Wayback (no Deakin repository copy); Semantic Scholar (429). Everything beyond the abstract is [unverified].
- Mechanism: bid-ask spread, volume and volatility from the other market improve 5-minute volatility forecasts for both crude oil and US equities, in and out of sample; a trading strategy on the predictive regression gives utility gains to a mean-variance investor.
- Legs: crude oil (K4) and US equity market (K1), in both directions. Which instruments (futures or ETFs) is [unverified].
- Horizon: 5-minute data.
- Cost assumptions: [unverified]. Data window: 2009 to 2012 (P-K8-007-a).
- Quality tells: the predicted quantity is volatility, not direction; the "utility gains" are mean-variance certainty-equivalent measures, not net trading P&L; short 4-year sample.
- Verified passages:
  - P-K8-007-a (IDEAS abstract): "[quote removed: 24 words]"
  - P-K8-007-b (IDEAS abstract): "[quote removed: 50 words]"
- Numeric claims: 5-minute data, 2009 to 2012 (P-K8-007-a). Size of the gains [unverified].
- Tags: new to the program as a cross-cluster volatility-state input (closest to D.1 family D, volatility state, with a cross-market conditioning variable). Intraday-feasible: as a filter only; it gives no direction. Clusters: K4 and K1.

### K8-008 (read by K8; first claimed by K2 as K2-017, abstract only there)
- Citation: Indriawan, I., Jiao, F., Tse, Y. [quote removed: 20 words] 39(7), 779-802. DOI 10.1002/fut.22015. Read as the authors' manuscript "The Impact of the US Stock Market Opens on Price Discovery of Government Bond Futures" (file 172461-F-Jiao-IJT_2018May18-2.pdf, dated 18 May 2018) in the AUT repository, https://hdl.handle.net/10292/12699. One source; the manuscript predates the published version.
- Retrieval: full text of the manuscript. URL read: https://openrepository.aut.ac.nz/server/api/core/bitstreams/e1c7c388-f556-4786-975c-ec486378d282/content (curl, pdftotext), found through the AUT DSpace API. The published abstract was read in the CORE record of the AUT item (api.core.ac.uk search on doi:10.1002/fut.22015). Wiley full text not read (paywall).
- Mechanism: information shares of 10-year Treasury note (TY/ZN), Bund and Gilt futures rise after 09:30 ET when US stocks open; the effect disappears on US statutory holidays (US equities closed, futures open). The published abstract adds that a cross-market analysis ties the increase to US stock-market returns and net order flow; that analysis is not in the manuscript read, so its content is [unverified].
- Legs: timing signal = the US cash-equity open (K1 clock event); stock returns and net order flow as the cross-market driver (K1, published version only). Responding = ZN (K2); Bund and Gilt are non-CME.
- Horizon: 10, 20 and 30-minute windows either side of 09:30 ET (08:30 CT).
- Cost assumptions: none (price-discovery study).
- Data window: January 2010 to June 2017 (Table 4 note).
- Quality tells: information share is a price-discovery statistic, not a return forecast; no trading test; the manuscript's state-space robustness (Table 7) finds "little variation" in information share around the open, which the authors attribute to the holiday design; the cross-market return claim appears only in the published abstract.
- Verified passages:
  - P-K8-008-a (manuscript Sec. 4.1, p. 12): [quote removed: 45 words]
  - P-K8-008-b (manuscript Sec. 4, p. 18): [quote removed: 32 words]
  - P-K8-008-c (published abstract, CORE record of AUT item): "[quote removed: 60 words]".
  - P-K8-008-d (manuscript Sec. 4, p. 17): [quote removed: 21 words]
  - P-K8-008-e (manuscript Table 4 note): [quote removed: 17 words]
- Numeric claims: TY information share +12.2% after the open (P-K8-008-a); sample January 2010 to June 2017 (P-K8-008-e). Any stock-return-to-ZN coefficient is [unverified] (published version not read).
- Tags: port of D.1 family A (session clock: the 08:30 CT equity open as a clock for ZN), cross-cluster because the driver is the equity market. Intraday-feasible: yes in timing; but the finding is about informativeness, not a directional lead. Clusters: K1 (clock and driver), K2 (responding).

### K8-005 (claimed and read; did not survive: not cross-cluster)
- Citation: Buccheri, G., Corsi, F., Peluso, S. (2020). [quote removed: 17 words] DOI 10.1080/07350015.2019.1697699 (SSRN 2938619, "Hidden Leaders").
- Retrieval: full text, accepted version from City Research Online via CORE: https://core.ac.uk/download/286715504.pdf (curl, pdftotext).
- Outcome: "cross-asset" means across individual stocks; the empirical application uses NYSE stocks and SPY only (no second cluster). Logged as R-K8-040; no passages carried.

## 5. Registry ids appended

- K8-001 Alquist, Ellwanger, Jin (2020), claimed 01:27 (note: read by K8; first claimed by K4, K4-008, not read).
- K8-002 Alturki, Kurov (2022), claimed 01:29 (note: read by K8; first claimed by K4, K4-009, abstract only).
- K8-003 Baur, Kuck (2020), claimed 01:31.
- K8-004 Mourey, Shahrour, Șoiman (2025), claimed 01:31.
- K8-005 Buccheri, Corsi, Peluso (2020), claimed 01:35 (read; did not survive, R-K8-040).
- K8-006 Zhang, Dufour, Galbraith (2016), claimed 01:37.
- K8-007 Phan, Sharma, Narayan (2016), claimed 01:40.
- K8-008 Indriawan, Jiao, Tse (2019), claimed 01:52 (note: read by K8; first claimed by K2, K2-017, abstract only).
