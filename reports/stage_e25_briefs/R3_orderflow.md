# R3 Order-book and order-flow imbalance on CME futures (Stage E.25, research only)

Reader: R3-OrderFlow-OpusHigh. Written 2026-10-18 01:56 PDT. Overlap indexes checked: r0_mechanism_index.md, r0_e20_evidence_index.md, r0_prior_sources.md (no order-book or OFI member or source found; the only related lines are D.1g C6 "passive-execution queue model (closed, not run)" and an E10 VPIN/NG row "unverified").

## 1. Answer (at most 250 words)

Order-flow imbalance (OFI) is the best-documented short-horizon variable in microstructure, but almost all of its power is contemporaneous or lives at horizons of one second to a few price changes. Cont, Kukanov and Stoikov (2014) explain 65% of 10-second mid-price changes with OFI measured over the same 10 seconds; that is impact, not a forecast. On ES itself, OFI shocks die out within one second (Takahashi 2025, 2008-2013), and an RNN on ES level-II data loses skill between the next book event and 1 s (Dixon 2018). Deep OFI models peak at about two average price changes (Kolm, Turiel, Westray 2023). At one minute, Cont, Cucuringu and Zhang (2023) find negative out-of-sample R2 for every OFI model on US stocks 2017-2019; their positive annualized PnL (0.21 to 0.43) ignores trading costs and falls from 1 to 30 minutes. The published horizon-decay curve is steep and has shortened over time: NYSE order-imbalance predictability ran to 30 minutes in 1996, 10 in 1999, 5 in 2002 (Chordia, Roll, Subrahmanyam 2005). The one minute-scale futures result found is Euro Stoxx futures (2016-2019): out-of-sample R2 of 1.5-1.7% for the next binned return, with no P&L or costs. VPIN carries no incremental volatility information on ES after controls and is not directional (Andersen and Bondarenko 2014). At retail latency (100 ms to seconds) the queue-imbalance and microprice signals are gone. No source in this pass publishes a per-trade gross above the MES/MNQ hurdle at 1-30 minutes. Two weak, unsized candidates are listed. Data: MBP-10 or MBO, not owned; Databento Standard $199/month gives only 1 month of L2/L3 history, Unlimited $4,500/month gives all of it.

## 2. Candidate hypotheses

| id | hypothesis | instruments | window CT | hold | published effect | gross/trade (micro ticks) | grade | data | owned | testable | overlap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R3-C1 | Minute-scale order-flow state (multi-level OFI / book-flow modes from MBP-10, 1-5 min bins) predicts the sign of the next 1-5 minute MES/MNQ return; trade the sign only when the forecast exceeds a cost threshold | MES, MNQ | 08:30-15:00 CT (RTH), any minute | 1-5 minutes (one bin of 20 significant price changes in the source) | out-of-sample R2 of next binned return 1.46% (VAR(1)) to 1.7% (VAR(8)); no per-trade P&L, no costs | not published | working-paper | MBP-10 (or MBO) for MES/MNQ or ES/NQ, research window; at least trades+BBO (TBBO) for a reduced version | no | partial | D.1g C6 (passive queue model, closed, not run) |
| R3-C2 | Cross-asset lagged OFI (ES/NQ/ZN/CL best-level or integrated OFI) forecasts the next 1-minute MES/MNQ return; trade only when /forecast/ exceeds the spread | MES, MNQ | 08:30-15:00 CT | 1 minute (to 30 min in the horizon plot) | annualized gross PnL 0.21 (own OFI) to 0.43 (cross OFI) at 1-min horizon, trading costs ignored; OS R2 negative (-0.10 to -0.37) | not published | peer-reviewed | MBP-10 or MBP-1 for several CME roots, synchronized | no | partial | K8 (cross-market, daily/multi-hour legs) |

Why each is weak, and the field-by-field record (mechanism, quote, decay, cost, prop notes): see the JSON. Neither candidate has a published per-trade gross; no source in this pass gives one for CME futures at 1-30 min.

- **R3-C1** why: Only published minute-scale futures OFI evidence found; R2 of 1.5% implies, for a sign rule, expected gross per trade of about rho*sigma*sqrt(2/pi) = 0.10 x the bin return sd (R3 arithmetic, assumes Gaussian returns; not a published figure). Whether 0.10 sigma of a 1-5 min MES/MNQ return clears 3.0 MES / 6.2 MNQ ticks is for the lead to compute from sigma.
- **R3-C2** why: The only published 1-30 min horizon-decay curve for OFI forecasts; but it is on single stocks, uses a portfolio weight not a per-trade rule, and ignores costs, so it is weak support at best. Index futures already aggregate the cross-section, which the paper says is where cross-impact helps.

## 3. Evidence table

| claim | number | verbatim quote | location | source | grade | saved path |
|---|---|---|---|---|---|---|
| OFI explains CONTEMPORANEOUS 10-second mid-price changes (not a forecast); trade imbalance explains half as much | average R2 65% (OFI) vs 32% (trade imbalance); 50 S&P 500 stocks, April 2010 TAQ | [quote removed: 46 words] | Sec. 1.1 (p. 2-3) and Sec. 4.1 (Table 4 text) | Cont, Kukanov, Stoikov (2014), J. Financial Econometrics 12(1); arXiv:1011.6402v3 | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_1011.6402.pdf |
| CKS regressions are contemporaneous: OFI_k and the price change are measured over the same 10-s interval | 10-second intervals, 273 half-hour subsamples per stock, ~180 obs each | where Pk are the 10-second mid-price changes and OFIk are the contemporaneous order flow imbalances. These regressions were estimated using 273 half-hour subsamples | Table 2 note | Cont, Kukanov, Stoikov (2014) | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_1011.6402.pdf |
| Multi-level OFI improves CONTEMPORANEOUS fit with each extra level (6 Nasdaq stocks) | out-of-sample fit improves with each level (contemporaneous) | [quote removed: 43 words] | Abstract | Xu, Gould, Howison (2019), arXiv:1907.06230 (multi-level OFI) | working-paper | reports/stage_e25_briefs/pages/R3/arxiv_1907.06230.pdf |
| Integrated/cross-impact OFI: one-minute-ahead out-of-sample R2 is NEGATIVE for every model (own OFI, cross OFI, returns-only) | OS R2 (percent units as printed): FPI[1] -0.37, FCI[1] -0.10, FPI^I -0.36, FCI^I -0.10, AR -0.36, CAR -0.10; top-100 S&P 500 Nasdaq stocks 2017-2019 | Table 8: Out-of-sample performance for one-minute-ahead returns. ... OS R2 -0.37 -0.10 -0.36 -0.10 -0.36 -0.10 | Sec. 4.2, Table 8 (p. 23) | Cont, Cucuringu, Zhang (2023), Quantitative Finance; arXiv:2112.13213 | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_2112.13213.pdf |
| Forecast-implied 1-minute strategy is profitable only before costs; trading costs are ignored | annualized PnL 0.21 (own best-level OFI) to 0.43 (cross-impact OFI); costs ignored; trades only when /forecast/ > relative spread | Table 11: Economic performance of forecast-implied trading strategy. ... PnL 0.21 0.43 0.23 0.39 0.23 0.40 ... It is worth noting that in the [quote removed: 16 words] | Sec. 4.2, Table 11 and text (p. 26-27); weight rule Eq. (18) | Cont, Cucuringu, Zhang (2023) | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_2112.13213.pdf |
| Horizon-decay: OFI-based PnL plotted at 1, 3, 10, 30 min; cross-asset OFI PnL declines faster at longer horizons | Figure 10, y-axis about 0.15-0.40 annualized, horizons 1-30 min (values only plotted; not tabulated) | [quote removed: 22 words] | Sec. 4.3, Figure 10 (p. 27) | Cont, Cucuringu, Zhang (2023) | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_2112.13213.pdf |
| E-mini S&P 500 (ES) OFI at 1-second frequency: impulse responses die out within one second | responses beyond one 1-s lag nearly negligible; 1,490 trading days 2008-01-02..2013-12-31; 37,029 SVAR estimations | [quote removed: 26 words] | Sec. 5.3 (Impulse Responses), Figure 3; sample Sec. 2 line "The sample covers 1,490 trading days from January 2, 2008 to December 31, 2013" | Takahashi (2025), arXiv:2508.06788 (Returns and Order Flow Imbalances: Intraday Dynamics and Macroeconomic News Effects) | working-paper | reports/stage_e25_briefs/pages/R3/arxiv_2508.06788.pdf |
| ES long-run price impact of an unexpected flow shock is a fraction of a basis point | 1,000-contract flow shock ~1.42 bp long run; one-sd flow shock ~0.48 bp | [quote removed: 53 words] points | Sec. 5.3, Table 4 text | Takahashi (2025), arXiv:2508.06788 | working-paper | reports/stage_e25_briefs/pages/R3/arxiv_2508.06788.pdf |
| ES level-II RNN price-flip prediction decays from next book event to 1 s; CME latency 100 us-1 ms assumed | ESU6, August 2016; ROC decays with horizon (next event to 1 s) | [quote removed: 44 words] | Sec. 4, Figure 9 text (p. 16-17) | Dixon (2018), Applied Mathematical Finance; arXiv:1707.05642 (Sequence classification of the LOB using RNNs) | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_1707.05642.pdf |
| Deep OFI (115 Nasdaq stocks): effective forecast horizon about two average price changes | ~2 average price changes | [quote removed: 17 words] | Abstract (RePEc IDEAS record of the published article) | Kolm, Turiel, Westray (2023), Mathematical Finance 33(4):1044-1081, doi:10.1111/mafi.12413 | peer-reviewed [secondary-only] | reports/stage_e25_briefs/pages/R3/repec_kolm2023.html |
| Queue imbalance predicts the NEXT mid-price move (one tick ahead), strongest for large-tick stocks | binary classification improves 50-60% (large tick), 10-30% (small tick) vs null; 10 Nasdaq stocks | [quote removed: 25 words] | Sec. 1 (Introduction, p. 3) | Gould, Bonart (2016), Market Microstructure and Liquidity; arXiv:1512.03492 | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_1512.03492.pdf |
| High LOB forecasting power does not translate into actionable trades | qualitative (15 Nasdaq stocks; horizons 10/50/100 LOB updates) | [quote removed: 33 words] | Abstract | Briola, Bartolucci, Aste (2024/2025), arXiv:2403.09267 (Deep LOB forecasting: a microstructural guide) | working-paper | reports/stage_e25_briefs/pages/R3/arxiv_2403.09267.pdf |
| Value of imbalance signals is eroded by latency | qualitative / numerical latency cost | [quote removed: 40 words] | Abstract | Lehalle, Mounjid (2017), Market Microstructure and Liquidity; arXiv:1610.00261v4 | peer-reviewed | reports/stage_e25_briefs/pages/R3/arxiv_1610.00261.pdf |
| Agent-based simulation: OBI trader profit falls with latency | qualitative (simulation, not market data) | latency is inversely related to profit for the OBI traders | Abstract | Byrd, Palaparthi, Hybinette, Balch (2020), arXiv:2006.08682 | working-paper | reports/stage_e25_briefs/pages/R3/arxiv_2006.08682.pdf |
| Order-imbalance predictability horizon shrank over time: 30 min (1996) -> 10 min (1999) -> 5 min (2002) | NYSE 150 largest stocks; OIB# adj. R2 (%) at 5/10/15/30/60 min: 1996 2.61/0.79/0.44/0.28/0.22; 1999 0.56/0.20/0.12/0.10/0.15; 2002 0.28/0.08/0.08/0.07/0.06 | [quote removed: 62 words] | Sec. 4 text (p. 11-12) and Table 2 (p. 26-27) | Chordia, Roll, Subrahmanyam (2005), J. Financial Economics 76(2):271-292; UCLA working paper (June 22, 2004) | peer-reviewed (working-paper version read) | reports/stage_e25_briefs/pages/R3/escholarship_crs2005_8wb6140g.pdf |
| Euro Stoxx 50 FUTURES, minute scale: order-flow VAR predicts next binned return with small out-of-sample R2 | OOS R2 for return 1.46% (VAR(1)) to 1.7% (VAR(8)); past return alone 0.49%; bins = 20 significant price changes; 545 days Sep 2016-Aug 2019 | [quote removed: 58 words] | Sec. 4.1-4.2, Tables 3 and 5; data Sec. 2 ("545 days of the futures contract on EuroStoxx from September 2016 to August 2019"); binning Sec. 2.2 ("binning consecutive significant price changes into groups of 20") | Bouchaud group: "Microstructure Modes - Disentangling the Joint Dynamics of Prices & Order Flow" (2024), arXiv:2405.10654 | working-paper | reports/stage_e25_briefs/pages/R3/arxiv_2405.10654.pdf |
| VPIN (E-mini S&P 500, Jan 2008-Jul 2010) is a poor short-run volatility predictor; peaked after, not before, the flash crash | qualitative; no incremental power after controls | [quote removed: 48 words] | Abstract | Andersen, Bondarenko (2014), J. Financial Markets 17; CREATES RP 2011-50 (May 2013 version) | peer-reviewed (working-paper version read) | reports/stage_e25_briefs/pages/R3/creates_rp11_50.pdf |
| VPIN: no incremental predictive power for future volatility once current volume and volatility are controlled | qualitative | [quote removed: 27 words] | Abstract | Andersen, Bondarenko (2014b) "Reflecting on the VPIN dispute", J. Financial Markets; CREATES RP 2013-42 | peer-reviewed (working-paper version read) | reports/stage_e25_briefs/pages/R3/creates_rp13_42.pdf |
| Vendor ES example: 10-level imbalance and top-of-book skew have R2 about 0.01 against a 500-trade markout (one RTH day, 2023-12-06, no costs) | R2 ~ 0.01; one day of ES mbp-10 | [quote removed: 31 words] | blog body (features section); data request start="2023-12-06T14:30" end="2023-12-06T20:30" ES.n.0 mbp-10 | Databento blog "Building high-frequency trading signals with sklearn" | vendor | reports/stage_e25_briefs/pages/R3/databento_blog_hft-sklearn-python.html |
| Databento published plan prices for CME history: Standard $199/month (1 yr L1, 1 month L2/L3); Unlimited $4,500/month license fees (16+ yr all schemas); usage-based $/GB with no CME $/GB printed | $199/mo; $1,750/mo; $4,500/mo; $125 signup credit buys e.g. "1 product(ES) MBO 14 months, MBP-1 12 months, TBBO 15 months, Trades 16 months" | ### Standard ... $199 per month ... [quote removed: 21 words] ... ### Unlimited ... $4,500 license fees per month ... 16+ years in all schemas ... [quote removed: 23 words] | pricing page, plan cards and "Example ways to use your signup credits" (excerpt file) | Databento pricing page (fetched 2026-10-18) | vendor | reports/stage_e25_briefs/pages/R3/databento_pricing_excerpt.md |
| Program-internal Databento quotes (Stage D.1e, 2026-09-22, quotes only): MES per-day cost of book data | mean $/day over 5 days: mbo RTH $0.7836 (445.8 MiB), mbo full $1.0000, mbp-10 RTH $1.2088 (2.42 GiB), mbp-10 full $1.5286 (3.06 GiB) | / mbo/rth / 5 / $0.7836 / 445.8 MiB / ... / mbp-10/rth / 5 / $1.2088 / 2.42 GiB / ... / mbp-10/full / 5 / $1.5286 / 3.06 GiB / | reports/stage_d1e_quotes.md, "Means and linear scalings" table (lines ~196-206) | PropExperiment Stage D.1e quote run (not a published price) | vendor (program quote log) |  |

### Horizon-decay curve of OFI / order-imbalance predictability (as published)

| source | market, years | horizon grid | what decays | numbers |
|---|---|---|---|---|
| Chordia, Roll, Subrahmanyam 2005, Table 2 | NYSE 150 largest, 1996/1999/2002 | 5, 10, 15, 30, 60 min | adj. R2 (%) of lagged OIB# on next mid-quote return | 1996: 2.61, 0.79, 0.44, 0.28, 0.22; 1999: 0.56, 0.20, 0.12, 0.10, 0.15; 2002: 0.28, 0.08, 0.08, 0.07, 0.06 |
| Cont, Cucuringu, Zhang 2023, Table 8 and Fig. 10 | Nasdaq top-100, 2017-2019 | 1, 3, 10, 30 min | 1-min OS R2 negative (-0.10 to -0.37); annualized gross PnL (costs ignored) about 0.15-0.43, falling with horizon, faster for cross-asset OFI | values plotted only, not tabulated |
| Kolm, Turiel, Westray 2023 | 115 Nasdaq stocks | multiple, in price changes | forecast skill | effective horizon about 2 average price changes [secondary-only] |
| Dixon 2018, Fig. 9 | ES (ESU6), Aug 2016 | next event to 1 s | ROC of RNN price-flip classifier | decays within 1 s |
| Takahashi 2025, Fig. 3 | ES, 2008-2013 | 1-s lags | impulse response of return to OFI shock | negligible beyond 1 lag (1 s) |
| Microstructure Modes 2024, Tables 3-5 | Euro Stoxx futures, 2016-2019 | 1 bin of 20 significant price changes (minute scale) | OOS R2 of next return | 1.46% to 1.7% (vs 0.49% for past return alone) |

## 4. Negative evidence

- ES OFI shocks die out within one second (2008-2013). Quote: [quote removed: 26 words] (Takahashi (2025), arXiv:2508.06788, Sec. 5.3)
- 1-minute-ahead OFI forecasts have negative out-of-sample R2 for all models (US stocks 2017-2019); the positive PnL ignores costs. Quote: "[quote removed: 17 words]" (Cont, Cucuringu, Zhang (2023), Tables 8 and 11)
- Order-imbalance predictive horizon shrank from 30 to 5 minutes between 1996 and 2002 (NYSE); adj. R2 at 5 min fell from 2.61% to 0.28%. Quote: [quote removed: 23 words] (Chordia, Roll, Subrahmanyam (2005), Table 2)
- Deep-learning OFI forecasts have an effective horizon of about two price changes. Quote: "the effective horizon of stock specific forecasts is approximately two average price changes" (Kolm, Turiel, Westray (2023), abstract [secondary-only])
- ES level-II price-flip prediction decays already between the next event and 1 s. Quote: [quote removed: 23 words] (Dixon (2018), Sec. 4)
- Forecast accuracy on LOB data does not imply tradeable signals. Quote: "their high forecasting power does not necessarily correspond to actionable trading signals" (Briola et al. (2024), abstract)
- VPIN (ES 2008-2010): no incremental predictive power for volatility; and it is a volatility, not a direction, measure. Quote: "we find no evidence of incremental predictive power of VPIN for future volatility" (Andersen and Bondarenko (2014b), abstract)
- Vendor ES example: imbalance R2 about 0.01 on one day, no costs, 500-trade markout. Quote: "it’s common to see useful features like this with R² ≈ 0.01" (Databento blog (vendor))

## 5. Data and cost

- Needed: R3-C1 needs MBP-10 (top-10 depth plus trades) or MBO for MES/MNQ (or ES/NQ) over the research window; R3-C2 needs MBP-1 or MBP-10 for several roots. A reduced trade-imbalance version needs only trades or TBBO (R4's ground). Owned: no (section 4: only D8's five MNQ mbp-1 days and two MES mbp-10 days, which sit inside holdout-1).
- Databento published prices (https://databento.com/pricing, fetched 2026-10-18 via Firecrawl; saved excerpt pages/R3/databento_pricing_excerpt.md): "Pay as you go with usage-based pricing ($/GB), or choose a subscription plan"; Standard "$199 per month" with "1 year of L1 history" and "1 month of L2 and L3 history" and "Pay as you go for more history"; Plus "$1,750 license fees per month", annual contract, "16+ years of L1 history", L2/L3 "Last 1 month"; Unlimited "$4,500 license fees per month", annual contract, "16+ years in all schemas". Personal use on Standard: "Up to 2 devices / License fees included". Signup credit: "$125 in free credits", e.g. [quote removed: 39 words] No CME $/GB figure is printed on the pricing page or the GLBX.MDP3 dataset page (the estimator is a widget); the dataset page says "Historical data is available at usage-based rates, billed per byte consumed in $/GB".
- Program-internal quotes, not published prices (reports/stage_d1e_quotes.md, 2026-09-22, quotes only): MES mean per day over five sampled days: mbo RTH $0.7836 (445.8 MiB), mbo full $1.0000 (568.9 MiB), mbp-10 RTH $1.2088 (2.42 GiB), mbp-10 full $1.5286 (3.06 GiB); its own note: 120-day figures are "a LINEAR SCALING of the five-day mean, not a quote". Linear scaling to ~300 RTH days of the research window: about $235 (mbo RTH) or $363 (mbp-10 RTH) per MES root, MNQ likely higher (more messages). A real quote and approval would be needed (no spend in this stage).
- Terms on use: Databento Terms of Use (effective 2024-01-31) bar copying or redistributing website Materials; data licensing passes through CME terms ("for each dataset, we have to pass through the licensing restrictions from the original publisher").
- Live trading needs a live depth feed: Databento live requires a subscription ("Real-time and intraday data require a Standard, Plus, or Unlimited" plan, GLBX.MDP3 page); whether TopstepX/ProjectX exposes 10-level depth to API users was not checked (R9's ground).

## 6. Prop compatibility

- Flat by 15:10 CT: both candidates are 1-5 minute holds inside RTH; compatible.
- DLL and trailing drawdown: per-trade risk is small, but trade counts are high (tens to hundreds per day for minute signals), so commission drag, not drawdown, is the binding issue.
- P06 news rule: OFI dynamics change sharply at macro releases (Takahashi 2025: "price impact rises, flow impact declines, return volatility spikes"); a minute-scale order-flow book would naturally skip release minutes, which also keeps it clear of P06.
- HFT ban and no VPS: every signal that works in the literature (queue imbalance, microprice, 1-s OFI, MBO queue position) needs sub-second reaction (Dixon 2018 assumes 100 us to 1 ms CME latency). Only minute-scale variants are admissible for a retail API trader; they are also where the evidence is weakest.
- Automation: the TopstepX/ProjectX API permits automation (brief section 3); L2 data entitlement through it not verified.

## 7. Overlap with tested mechanisms

- No order-book, OFI, VPIN, queue-imbalance or microprice member exists in the mechanism index; every Stage D/E screen used 1-minute OHLCV.
- D.1g C6 passive-execution queue model (closed, not run): the closest relative; the latency literature supports that closure for a retail trader.
- K1-vwap and other K1 members: price/volume on bars, not signed flow. R4 owns trade-side features (delta, TBBO); R3-C1 differs by needing book depth.
- K8 cross-market legs: price-based and multi-hour; R3-C2 uses lagged cross-asset order flow at 1 minute.
- E.12/E.20 ML routes (1-min bars, FAIL): an OFI model would add features they did not have, but the published 1-minute OS R2 being negative on stocks is a warning that more features do not rescue minute horizons.

## 8. Earlier verdicts (not a re-dig reader; two incidental checks)

- V39-V41 closed directions / E.12 and E.20 ML route FAIL on 1-min OHLCV: **supports**. Our results suggest that cross-impact [quote removed: 28 words] (Cont, Cucuringu, Zhang 2023, Sec. 1.1) (arXiv:2112.13213)
- D.1g C6 passive-execution queue model (closed, not run): **supports**. we show how the added value of exploiting liquidity imbalance is eroded by latency (Lehalle and Mounjid 2017, abstract); latency on CME "in the range of 100 micro-seconds to 1ms" (Dixon 2018, Sec. 4) (arXiv:1610.00261; arXiv:1707.05642)

## 9. Fetch log

| url | UTC | sha256 | saved path | status | tool |
|---|---|---|---|---|---|
| https://arxiv.org/pdf/1011.6402 | 2026-10-18T08:44:03Z | 40d1d5f0baf7944a1b9f4c12d3644038e657acf4a3dfb500b2057c2269edd25f | reports/stage_e25_briefs/pages/R3/arxiv_1011.6402.pdf | ok | curl |
| https://arxiv.org/pdf/2112.13213 | 2026-10-18T08:44:20Z | 8a8559063f7bbe93827407cddd21b41d5b7ba80870772f2800a835b77cee44c9 | reports/stage_e25_briefs/pages/R3/arxiv_2112.13213.pdf | ok | curl |
| https://arxiv.org/pdf/2508.06788 | 2026-10-18T08:44:37Z | 79bb14f8e7d8d859e971187825433511c6d0ce00f1ff267be24887a48bbb95b2 | reports/stage_e25_briefs/pages/R3/arxiv_2508.06788.pdf | ok | curl |
| https://arxiv.org/pdf/1707.05642 | 2026-10-18T08:44:54Z | 57d457d2f740a04c54286ed3595d2182964da763caf35682f3e5d83435991277 | reports/stage_e25_briefs/pages/R3/arxiv_1707.05642.pdf | ok | curl |
| https://arxiv.org/pdf/1907.06230 | 2026-10-18T08:45:11Z | a4da688fe33e8bf981e96e265b89cee3e42d0ae7efd187aa3f6cbd5c27359460 | reports/stage_e25_briefs/pages/R3/arxiv_1907.06230.pdf | ok | curl |
| https://arxiv.org/pdf/1512.03492 | 2026-10-18T08:45:28Z | a5051285adfe2d8a2d7f46a758486f357d556a46a964bc89b245de7e7a0bc338 | reports/stage_e25_briefs/pages/R3/arxiv_1512.03492.pdf | ok | curl |
| https://arxiv.org/pdf/2403.09267 | 2026-10-18T08:45:45Z | 1642bd288da08a8bff5d53d3e94bc81dee8b7368a69ff7d310db66da3bd3f7d8 | reports/stage_e25_briefs/pages/R3/arxiv_2403.09267.pdf | ok | curl |
| https://arxiv.org/pdf/2211.13777 | 2026-10-18T08:46:02Z | 18a96000fe280aba55a9cfc396cad21fecc8faf287d88dc464766fb1e3168d49 | reports/stage_e25_briefs/pages/R3/arxiv_2211.13777.pdf | ok | curl |
| https://arxiv.org/pdf/1610.00261 | 2026-10-18T08:46:18Z | 47ab464777dcbf17f2c1d89309e493ffd6cd95adafdd9cfa732c4a8086edd72a | reports/stage_e25_briefs/pages/R3/arxiv_1610.00261.pdf | ok | curl |
| https://arxiv.org/pdf/1706.04163 | 2026-10-18T08:46:35Z | e1143e710d1401b4837e41075bdb3f0090d69a8a08b9c0ca62b1333a42070fb6 | reports/stage_e25_briefs/pages/R3/arxiv_1706.04163.pdf | ok | curl |
| https://databento.com/blog/hft-sklearn-python | 2026-10-18T08:49:23Z | 61b4e26ff8659d8215e26182aed24716e5c38f9c2c8d26a452af8eb35c069274 | reports/stage_e25_briefs/pages/R3/databento_blog_hft-sklearn-python.html | ok | curl |
| https://ideas.repec.org/a/bla/mathfi/v33y2023i4p1044-1081.html | 2026-10-18T08:49:57Z | dad1d577f491c53da9292f573c424fcf34ecd659fb3c9984292375eb39d5b21f | reports/stage_e25_briefs/pages/R3/repec_kolm2023.html | ok | curl |
| https://repec.econ.au.dk/repec/creates/rp/11/rp11_50.pdf | 2026-10-18T08:50:30Z | 1407e8ae80023259a71d9601358d7704fc37abadcd2b0769531276d91538f739 | reports/stage_e25_briefs/pages/R3/creates_rp11_50.pdf | ok | curl |
| https://repec.econ.au.dk/repec/creates/rp/13/rp13_42.pdf | 2026-10-18T08:50:39Z | 447ac8ef22c404f6c449bd028181d2adad0e52d0e17567dcdbea313e233bb8f8 | reports/stage_e25_briefs/pages/R3/creates_rp13_42.pdf | ok | curl |
| https://arxiv.org/pdf/2405.10654 | 2026-10-18T08:51:24Z | 78c418db5dd4ee4ee70c9bc4780a99071442646d00f3560d50fdff95309036f0 | reports/stage_e25_briefs/pages/R3/arxiv_2405.10654.pdf | ok | curl |
| https://arxiv.org/pdf/2505.17388 | 2026-10-18T08:51:41Z | a816e911616e859722eb561728ed2b5d3f27602080ea2e6a32ab485afff337f9 | reports/stage_e25_briefs/pages/R3/arxiv_2505.17388.pdf | ok | curl |
| https://escholarship.org/uc/item/8wb6140g.pdf | 2026-10-18T08:51:58Z | ef602b68caf977a3165c49b364d91ecc26a22c11ffb669e924137f928c098ce0 | reports/stage_e25_briefs/pages/R3/escholarship_crs2005_8wb6140g.pdf | ok | curl |
| https://arxiv.org/pdf/2004.11953 | 2026-10-18T08:51:59Z | 2bb27ea7474d74b180b209ef9014c2ae5783a949f1a2ebd720d3cdf294f82008 | reports/stage_e25_briefs/pages/R3/arxiv_2004.11953.pdf | ok | curl |
| https://arxiv.org/pdf/2006.08682 | 2026-10-18T08:53:04Z | 6c2334457b6c46e10694e1432510fd8b223fa2b5567853fc7db4502e74187d39 | reports/stage_e25_briefs/pages/R3/arxiv_2006.08682.pdf | ok | curl |
| https://databento.com/legal (Terms of Use) | 2026-10-18T08:41:30Z |  | reports/stage_e25_briefs/terms/databento.com_terms.md (excerpt) | ok | firecrawl_scrape |
| https://databento.com/pricing | 2026-10-18T08:42:20Z | 820f65009b598a61f3ae92f86be2060b2cc7b8f296acc24a155619dbbf3492c4 | reports/stage_e25_briefs/pages/R3/databento_pricing_excerpt.md | ok | firecrawl_scrape |
| https://databento.com/datasets/GLBX.MDP3 | 2026-10-18T08:42:52Z |  | reports/stage_e25_briefs/pages/R3/databento_GLBX.MDP3.html | ok | curl (Firecrawl query returned empty) |
| arxiv:1011.6402 passages | 2026-10-18T08:43:00Z |  | (tool result; PDF saved separately) | ok | firecrawl_research_read_paper |
| doi:10.1111/mafi.12413 | 2026-10-18T08:49:30Z |  |  | blocked (404 in paper index) | firecrawl_research_read_paper |
| https://api.openalex.org/works?search=... | 2026-10-18T08:46:06Z |  |  | throttled (429 IP daily budget used up) | urllib |
| https://api.semanticscholar.org/graph/v1/paper/search | 2026-10-18T08:48:00Z |  |  | throttled (429 x3) | urllib |

Terms read: arxiv.org (logged by R3), databento.com (logged by R3; ToU forbids copying Materials, so pages/R3/databento_* are in DO_NOT_COMMIT.txt), repec.econ.au.dk (logged by R3), escholarship.org (logged by R3), ideas.repec.org (cited existing line).

Budget notices:

- 2026-10-18T08:43:5xZ Firecrawl agent hint: 'their Firecrawl credits are running low' (informational; continued).
- 2026-10-18T08:44:13Z Firecrawl search 'Rate limit exceeded. Consumed (req/min): 14' (shared per-minute limit); fell back to WebSearch.
- 2026-10-18T08:46:06Z OpenAlex [quote removed: 25 words] ... resets at midnight UTC'. No OpenAlex key variable in .env. Not retried.
- 2026-10-18T08:48Z Semantic Scholar keyless: HTTP 429 three times with 60 s waits; logged throttled.
- WebSearch: 7 calls used by R3 (cap 45); no over-budget notice.

## 10. Unfinished and unverified

- Kolm, Turiel, Westray (2023) full text not read (SSRN blocked by rule; Wiley paywall; Firecrawl paper index 404): only the abstract via RePEc [secondary-only]; their horizon-by-horizon R2 table is not quoted.
- Stoikov (2018) micro-price (Quantitative Finance; SSRN 2970694) not fetched: [unverified]; no number used.
- Easley, Lopez de Prado, O'Hara VPIN papers and their 2014 rejoinder not fetched (paywalled/SSRN); only the critics' side is quoted, so the VPIN dispute is reported one-sided.
- Takahashi (2018, Keio WP) claim that OFI is 'more informative several minutes away from' news seen only in a search summary: [unverified], not used.
- No CME-futures study with a published per-trade gross at 1-30 min found; searches covered arXiv (Firecrawl paper index), WebSearch (7 calls) and author repositories. OpenAlex (IP daily budget used up) and Semantic Scholar (429 x3) were unavailable, so forward-citation sweeps of CKS 2014 and CCZ 2023 were NOT done.
- Gould-Bonart, Lucchese et al. (arXiv:2211.13777), CSI 300 futures (arXiv:2505.17388) and 'From orders to prices' (arXiv:2004.11953, XETRA: '>75% direction accuracy below 10 minutes' in its abstract) downloaded but only skimmed; the XETRA claim is not used as evidence.
- R3-C1 per-trade gross is not published; the 0.10-sigma figure is R3 arithmetic from R2 under a Gaussian assumption, for the lead to check.
