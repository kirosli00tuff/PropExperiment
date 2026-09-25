# Stage E.1 ML literature log (MLLitReader-OpusHigh)

- Worker: MLLitReader-OpusHigh (opus, high effort), literature research worker for Stage E.1.
- Start: 2026-09-24 17:44 PDT. End: 2026-09-24 18:02 PDT (America/Vancouver).
- Scope: four questions from the brief (ML model families at 15 min to 1 day horizons in liquid futures; pooled cross-asset models; leakage/validation and search-size limits; distilling fitted models into rules). This file reports evidence only. It draws no design conclusions.
- Tools used: WebSearch (10 queries), arXiv export API via a local python helper (22 queries), arxiv.org/abs pages via curl (3 abstract pre-filter fetches), curl + pdftotext for full text (29 full-text reads), OpenAlex / Semantic Scholar / Wayback availability APIs (retrieval lookups only), WebFetch (2 attempts, both HTTP 403), Firecrawl scrape (1 attempt, failed on credits). Scratch files: /tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/50cbdcb7-64e7-46db-afb0-9e956368ec58/scratchpad/mllit/ (PDFs and pdftotext output, one pair per source id).
- Quote method: every quoted passage below was copied from pdftotext output of the fetched PDF. For searching I collapsed whitespace and rejoined words split by a hyphen at a line break, so a few compounds appear as the PDF text gives them after rejoining (e.g. "treebased", "gradientboosted-trees"). Math symbols pdftotext could not render are left out, and passages were chosen from prose so nothing relies on a dropped symbol. Two-column PDFs were read in single-column (non-layout) mode, and every quote was checked to be one continuous run of text.

## Budget, credit and block events

| Time (PDT) | Event |
|---|---|
| ~17:47 | Firecrawl `firecrawl_scrape` on onlinelibrary.wiley.com/doi/full/10.1111/mafi.12413 returned "Insufficient credits". I made no further Firecrawl calls and used curl/WebFetch instead. |
| ~17:47 | Wiley PDF (pdfdirect) for Kolm, Turiel, Westray (2023) returned an HTML page instead of a PDF through curl. WebFetch of the Wiley full-text page returned HTTP 403. Semantic Scholar lists openAccessPdf as CLOSED. Wayback has no snapshot. Full text was not retrieved, so the item is [unverified]. |
| ~17:47 | SSRN Delivery.cfm for Kolm et al. (abstract 3900141) and for Liu and Stentoft (abstract 4496917) returned HTML (blocked). Not retrieved. |
| ~17:50 | SSRN Delivery.cfm for Arian, Norouzi, Seco (abstract 4686376) returned HTML (blocked). OpenAlex lists the KBS version as closed and Wayback has no snapshot. WebFetch of the SSRN abstract page (~17:51) returned HTTP 403. Not retrieved. |
| ~17:51 | en.wikipedia.org/wiki/Purged_cross-validation, which a search result listed, does not exist (the page says "Wikipedia does not have an article with this exact name"). Nothing was gathered from it. |
| ~17:53 | The arXiv export API returned entries without title or summary for three id_list lookups, probably rate limiting. I used arxiv.org/abs pages through curl for those abstract pre-filters. |
| n/a | No WebSearch budget or over-budget notice appeared at any point. |

## Query log

"Considered" counts the results whose title or abstract I pre-filtered. "Kept" counts the results that passed the pre-filter and went to full-text retrieval (retrieval could still fail; see the events table). Times are PDT. Times marked ~ are reconstructed to within about 2 minutes from the timestamps I printed between calls.

| # | Time | Tool | Query | Q | Considered | Kept |
|---|---|---|---|---|---|---|
| 1 | 17:45 | WebSearch | machine learning intraday futures return prediction out-of-sample transaction costs gradient boosting LSTM minute bars | Q1 | 9 | 1 (arXiv 2605.17724) |
| 2 | 17:45 | arXiv API | all:"intraday" AND all:futures AND (all:"deep learning" OR all:"gradient boosting") | Q1 | 0 (query returned no parsable entries) | 0 |
| 3 | 17:45 | arXiv API | abs:intraday AND abs:futures AND abs:"machine learning" | Q1 | 3 | 0 |
| 4 | 17:45 | arXiv API | abs:futures AND abs:intraday AND (abs:"deep learning" OR abs:"neural network" OR abs:LSTM OR abs:boosting) | Q1 | 8 | 1 (2605.17724, duplicate) |
| 5 | 17:45 | arXiv API | abs:"limit order book" AND abs:horizon AND abs:"deep learning" | Q1 | 7 | 0 |
| 6 | 17:45 | arXiv API | ti:"deep limit order book forecasting" OR ti:"deep order flow imbalance" OR ti:"DeepLOB" | Q1 | 3 | 2 (1808.03668, 2403.09267) |
| 7 | 17:45 | arXiv API | abs:"transformer" AND abs:"futures" AND (abs:"trend following" OR abs:momentum) | Q1/Q2 | 25 shown of 132 (about 22 off-topic physics hits) | 2 (2607.00475, 2601.05975) |
| 8 | ~17:46 | WebSearch | Kolm Turiel Westray "deep order flow imbalance" multiple horizons alpha decay | Q1 | 9 | 1 (Kolm et al. 2023, retrieval failed) |
| 9 | 17:46 | arXiv API | ti:"short-term predictability of returns in order book markets" | Q1 | 1 | 1 (2211.13777) |
| 10 | 17:46 | arXiv API | (abs:"gradient boosting" OR abs:XGBoost OR abs:LightGBM) AND (abs:"neural network" OR abs:LSTM) AND abs:futures AND abs:returns | Q1 | 3 | 0 |
| 11 | ~17:47 | WebSearch | intraday return predictability E-mini S&P 500 futures machine learning 30-minute horizon out-of-sample trading costs random forest neural network | Q1 | 9 | 2 (2112.15108 read; Liu and Stentoft SSRN blocked) |
| 12 | 17:47 | arXiv API | abs:"commodity futures" AND abs:"high-frequency" AND (abs:"machine learning" OR abs:"deep learning") | Q1 | 1 | 0 |
| 13 | 17:47 | arXiv API | abs:intraday AND abs:"return prediction" AND (abs:boosting OR abs:"random forest") AND abs:"neural" | Q1 | 0 | 0 |
| 14 | 17:49 | arXiv API | au:Poh AND au:Zohren | Q2 | 3 | 1 (2208.09968) |
| 15 | 17:49 | arXiv API | ti:"universal features of price formation" | Q2 | 1 | 1 (1803.06917) |
| 16 | 17:49 | arXiv API | abs:"pooled" AND abs:"futures" AND (abs:"deep learning" OR abs:"neural network") AND abs:"returns" | Q2 | 1 | 0 |
| 17 | ~17:49 | WebSearch | global model pooled across many futures markets machine learning effective number of independent bets cross-asset correlation panel forecasting | Q2 | 9 | 0 new (2607.00475 duplicate) |
| 18 | ~17:49 | WebSearch | "gradient-boosted trees" "deep neural networks" statistical arbitrage S&P 500 Krauss Do Huck pdf | Q1 | 9 | 1 (Krauss et al., econstor copy) |
| 19 | 17:49 | arXiv API | ti:"tree-based models still outperform deep learning" | Q1 | 1 | 1 (2207.08815) |
| 20 | 17:49 | arXiv API | (abs:"gradient boosting" OR abs:"tree-based") AND abs:"deep learning" AND abs:"financial time series" AND abs:"comparison" | Q1 | 0 | 0 |
| 21 | 17:50 | arXiv API | abs:"purged" AND (abs:"cross-validation" OR abs:"cross validation") | Q3 | 3 | 1 (2407.17645) |
| 22 | 17:50 | arXiv API | abs:"backtest overfitting" | Q3 | 11 | 1 (2608.27734) |
| 23 | ~17:50 | WebSearch | Arian Norouzi Seco "backtest overfitting in the machine learning era" combinatorial purged cross-validation comparison | Q3 | 10 | 1 (Arian et al., retrieval failed) |
| 24 | ~17:51 | WebSearch | López de Prado purging embargo cross-validation "10 reasons most machine learning funds fail" pdf | Q3 | 10 | 0 retrievable (blogs and Medium posts rejected as secondary; the Wikipedia page does not exist; SSRN abstract page only on Wayback) |
| 25 | 17:52 | arXiv API | ti:"predictive learning via rule ensembles" | Q4 | 1 | 1 (0811.1679) |
| 26 | 17:52 | arXiv API | (abs:"rule extraction" OR abs:"surrogate" OR abs:"distill") AND (abs:trading OR abs:"stock" OR abs:"financial") AND (abs:"interpretab" OR abs:"explainab") | Q4 | 0 | 0 |
| 27 | 17:52 | arXiv API | (abs:"model extraction" OR abs:"global surrogate" OR abs:"born-again") AND abs:"decision tree" AND abs:fidelity | Q4 | 3 | 0 (model-stealing security papers) |
| 28 | ~17:53 | WebSearch | extracting interpretable trading rules from machine learning model surrogate decision tree out-of-sample test futures OR stocks | Q4 | 9 | 1 (Sokolovsky et al., found on arXiv as 2103.12419) |
| 29 | 17:53 | arXiv API | (abs:"SHAP" OR abs:"Shapley") AND (abs:trading OR abs:"return prediction") AND (abs:rules OR abs:interaction) | Q4 | 20 shown of 39 | 1 (2609.06085) |
| 30 | 17:53 | arXiv API | ti:"interpreting blackbox models via model extraction" OR ti:"pitfalls to avoid when interpreting machine learning models" OR ti:"from local explanations to global understanding" | Q4 | 2 | 2 (1705.08504, 1905.04610); Molnar et al. fetched by known id 2007.04131 |
| 31 | ~17:53 | arXiv API | au:Sokolovsky | Q4 | 10 | 1 (2103.12419; 2009.09993 rejected) |
| 32 | ~17:54 | WebSearch | intraday momentum machine learning futures half-hour returns predict last half hour gradient boosting neural network out-of-sample | Q1 | 9 | 1 (Aleti, Bollerslev, Siggaard, Duke copy) |
| 33 | ~17:54 | WebSearch | knowledge distillation neural network trading strategy into decision rules interpretable out-of-sample backtest finance | Q4 | 9 | 1 (2206.04661) |

Queries per question: Q1 = 15, Q2 = 5 (plus #7 shared), Q3 = 4 (plus direct retrieval of the three Bailey/López de Prado papers and Harvey-Liu-Zhu by known URL), Q4 = 8. Full-text reads: 29 (E1-ML-01 to E1-ML-29), under the 30-read cap. The four-queries-per-question floor is met for every question.

## Sources considered and rejected

One line each: id, citation, reason. Items marked "passed, not retrieved" passed the pre-filter, but I could not get the full text, so nothing from them is used as a sourced claim.

- R01. Kolm, Turiel, [quote removed: 18 words] doi:10.1111/mafi.12413. Passed, not retrieved (Wiley 403, SSRN blocked, S2 CLOSED). The WebSearch snippet said the "effective horizon of stock specific forecasts is approximately two average price changes" [unverified, snippet only].
- R02. Liu and Stentoft, "Intraday Stock Predictability Everywhere", SSRN 4496917. Passed (intraday market and sector predictability), not retrieved (SSRN blocked). The snippet's "Sharpe ratios of 4 after transaction costs" is [unverified, snippet only].
- R03. Arian, Norouzi M., Seco [quote removed: 22 words] doi:10.1016/j.knosys.2024.112477; SSRN 4686376. Passed, not retrieved (SSRN blocked, KBS closed, Wayback empty). The snippet's claim that CPCV beats K-fold, purged K-fold and walk-forward on PBO and DSR is [unverified, snippet only].
- R04. López de Prado (2018), "The 10 Reasons Most Machine Learning Funds Fail", JPM 44(6), doi:10.3905/jpm.2018.44.6.120; SSRN 3104816; and López de Prado (2018), Advances in Financial Machine Learning, ch. 7 (purged k-fold, embargo, CPCV). Passed, not retrieved (SSRN blocked; the book is not open access). The primary definitions of purging and embargo are therefore not quoted from López de Prado. See E1-ML-21 for an applied description.
- R05. Zhang and Zohren (2021), arXiv 2105.10430, "Multi-Horizon Forecasting for Limit Order Books". LOB horizons counted in order-book events (seconds scale), below the program's horizons. DeepLOB and Lucchese et al. already cover the horizon question.
- R06. arXiv 2405.18938 (HLOB), 2502.15757 (TLOB), 2212.01807 (Axial-LOB), 1810.09965, 2505.22678. Equity LOB tick-horizon prediction, below the program's horizons.
- R07. arXiv 2007.15982, Eurodollar futures HFT sizing with deep learning uncertainties. Tick-level HFT.
- R08. arXiv 2304.04912, 2504.19309 (CNN/Transformer financial forecasting), 2506.09851 (FX ML forecasting), 2605.23962 (index-to-equity pre-training). Generic or cash-equity, with no futures intraday angle in the title/abstract.
- R09. arXiv 1808.05527 (deep learning for energy markets: electricity prices), 2204.00883 (electricity price forecasting), 2204.02891 (CSI 300 volatility and jumps), 2505.20508 (crypto FPCA). Out of scope: power spot, volatility and pure crypto.
- R10. arXiv 2412.12516, "Enhanced Momentum with Momentum Transformers". Not pre-filtered beyond the title (read budget). It appears to extend E1-ML-11.
- R11. arXiv 2012.07149 and 2105.10019 (Poh et al., learning-to-rank cross-sectional strategies). Monthly cross-sectional equity/FX ranking. E1-ML-16 from the same group was read instead because it addresses data scarcity.
- R12. arXiv 2303.16532, "Futures Quantitative Investment with Heterogeneous Continual Graph Neural Network". Title only, not read (budget).
- R13. Ghosh, Neufeld, Sahoo (arXiv 2004.10178 / FRL 2021), LSTM and random forests for intraday stock direction. Cash equities; the snippet's 0.64%/day is before costs. Not read (budget).
- R14. Macrosynergy blog, "Machine learning for international trading strategies". Secondary blog summary of country-level equity strategies.
- R15. Springer chapter, "Predicting High Frequency Prices: New Evidence from the E-mini S&P 500 Futures Market" (doi 10.1007/978-3-031-60907-7_48). Paywalled chapter, not attempted.
- R16. Gao, Han, Li, Zhou, "Market intraday momentum" (mql5.com forum copy). Not ML, and the copy is on an unofficial host.
- R17. arXiv 2209.05559 (DRL crypto with backtest-overfitting control), 1408.1159 (López de Prado, optimal trading rules without backtesting), 2608.23808 (MinervaScore, equities), 1905.05023 (covariance penalties). Relevant to Q3 but not read (budget). 2608.27734 (E1-ML-20) was kept as the closest to an automated-discovery setting.
- R18. arXiv 2512.12924, "Interpretable Hypothesis-Driven Trading: walk-forward validation framework". Hypothesis-first rules, not model distillation.
- R19. arXiv 2009.09993 (Sokolovsky and Arnaboldi, evaluation methodology for trading-platform components). A price-level pattern study, not distillation. The same group's E1-ML-23 was read.
- R20. GitHub TradeEdgeX/interpretable-ml-trading, suenot/146-decision-tree-distillation README, rdrr.io iml TreeSurrogate docs, QuantStart, Medium and Substack posts on purged CV, quantinsti blog, quantmemo. Software READMEs or blogs, not evidence.
- R21. Frosst and Hinton (2017), arXiv 1711.09784, "Distilling a neural network into a soft decision tree"; Vidal and Schiffer (2020), "Born-again tree ensembles". General-ML distillation anchors, not read (budget).
- R22. Kovalerchuk, "Interpretable machine learning for financial applications" (personal-site PDF). Not read (budget).
- R23. arXiv 2502.05325, 1609.02943, 2604.18716. Model-stealing security papers, off-topic.

## Sources read in full

### E1-ML-01. Mesfin (2026), MNQ LSTM vs gradient boosting
- Citation: Mathias Mesfin, "Sequential Structure in Intraday Futures Data: LSTM vs Gradient Boosting on MNQ", arXiv:2605.17724 (May 2026). https://arxiv.org/abs/2605.17724
- Retrieved: full text, https://arxiv.org/pdf/2605.17724 (curl + pdftotext).
- Claim: neither HistGradientBoosting nor a small LSTM predicts MNQ rest-of-session direction out of sample. The author attributes this to insufficient data.
- Quotes: [quote removed: 136 words]
- Market: MNQ (CME Micro E-mini Nasdaq-100), RTH only. Horizon: 10:30 ET to session close (about 5.5 h); the daily variant is open to close. Data: 944 usable days, one instrument, 29 to 30 features. Cost treatment: none (classification accuracy only; no transaction, commission or slippage terms appear in the text). OOS design: three expanding-window folds (train 2022, test 2023; train 2022 to 2023, test 2024; train 2022 to 2024, test 2025), hyperparameters "fixed before any walk-forward testing began", and a 200-shuffle permutation test on fold 3.
- Quality: single independent author, not peer reviewed, and the paper says it is third in a series of the author's own negative results. The small architecture was chosen on purpose. Four configurations and several target definitions were tried (Target A and B were rejected before training). This is the closest match in the log to the program's instrument class and horizon, but it is small and unreplicated.

### E1-ML-02. Zhang, Zohren, Roberts (2019), DeepLOB
- Citation: Zihao Zhang, Stefan Zohren, Stephen Roberts, "DeepLOB: Deep Convolutional Neural Networks for Limit Order Books", arXiv:1808.03668 v6. https://arxiv.org/abs/1808.03668 (journal venue not verified from the fetched text).
- Retrieved: full text, https://arxiv.org/pdf/1808.03668.
- Claim: a CNN-plus-LSTM model on raw LOB data predicts mid-price direction over horizons of k = 20 to 100 LOB events. It transfers to stocks outside the training set. The trading simulation ignores costs.
- Quotes: [quote removed: 34 words]" / [quote removed: 130 words]
- Market: five liquid LSE stocks (transfer tests on five more), plus the FI-2010 benchmark. Horizon: k up to 100 events, which is about 20 s at 0.192 s per event (my arithmetic from the quoted mean; the paper does not state seconds per horizon). Data: 12 months, more than 134 million samples. Costs: none (mid-price fills, gross profits). OOS: chronological 6/3/3-month split.
- On longer horizons (the brief's question): the paper tests nothing beyond k = 100 events. Its only statement is the one quoted above, that accuracy falls as the horizon lengthens while simulated gross profit rises. It says nothing about minutes-to-hours horizons.
- Quality: Oxford-Man group, a widely cited anchor. Profits are gross, at mid-price, and one share per trade.

### E1-ML-03. Briola, Bartolucci, Aste (2024), Deep LOB forecasting
- Citation: Antonio Briola, Silvia Bartolucci, Tomaso Aste, "Deep Limit Order Book Forecasting: A microstructural guide", arXiv:2403.09267 v4 (June 2024). https://arxiv.org/abs/2403.09267
- Retrieved: full text, https://arxiv.org/pdf/2403.09267.
- Claim: DeepLOB forecast quality depends on tick size, and good ML metrics do not mean the forecasts can be traded.
- Quotes: [quote removed: 111 words]
- Market: 15 NASDAQ stocks, 2017 to 2019. Horizon: 10, 50 and 100 LOB updates. Costs: no net-of-cost P&L; the paper proposes a "complete transactions" practicality metric instead. OOS: train/validation/test splits per year (details not extracted).
- Quality: UCL group, open code (LOBFrame). A cautionary replication of DeepLOB. Horizons are far below the program's.

### E1-ML-04. Lucchese, Pakkanen, Veraart (2023), short-term predictability in order books
- Citation: Lorenzo Lucchese, Mikko S. Pakkanen, Almut E. D. Veraart, "The Short-Term Predictability of Returns in Order Book Markets: a Deep Learning Perspective", arXiv:2211.13777 v3 (Oct 2023). https://arxiv.org/abs/2211.13777 (publication venue not checked).
- Retrieved: full text, https://arxiv.org/pdf/2211.13777.
- Claim: order-book predictability lasts up to about 50 to 300 order-book updates, which is milliseconds to about half a second. Pooled ("universal") models may learn different patterns from single-stock models.
- Quotes: [quote removed: 125 words] / Data: [quote removed: 38 words]
- Costs: none (predictability study). OOS: model confidence sets on held-out data.
- Quality: Imperial College, formal inference (Hansen model confidence sets). It is the direct evidence the brief asked for on how far LOB-driven deep-learning predictability extends in time: under a second.

### E1-ML-05. Pollok and Robik (2026), end-to-end policies on 16 CME futures
- Citation: Austin Pollok, Kevin Robik, "End-to-End Parametric Portfolio Policies for Cross-Asset Futures Timing: When Do AI Models Beat Simple Rules?", arXiv:2607.00475 (July 2026). https://arxiv.org/abs/2607.00475
- Retrieved: full text, https://arxiv.org/pdf/2607.00475.
- Claim: on daily data for 16 liquid CME futures, a transformer policy and an LSTM policy trained on a differentiable Sharpe loss beat simple rules in some sleeves but not all. The pooled cross-asset transformer only matches 1/N. Costs separate the LSTM from the transformer.
- Quotes: "[quote removed: 41 words]" / "[quote removed: 20 words]" / "[quote removed: 18 words]" / "[quote removed: 34 words]" / "[quote removed: 22 words]" / "[quote removed: 31 words]" / Costs: "[quote removed: 20 words]".
- Market: ES, NQ, RTY, ZT, ZF, ZN, ZB, 6E, 6J, CL, NG, GC, HG, SI, ZC, ZW. Horizon: daily rebalancing, so not intraday. Data: daily bars, 2000/2001 to 2024, 16 contracts. Costs: 2 bp on turnover, plus a sensitivity sweep. OOS: expanding walk-forward, first 40% of the sample for training, then refits in roughly four-year blocks; the cross-asset OOS window is 2011 to 2024. The training recipe was tuned on the LSTM and "confirmed rather than researched" on the transformer.
- Quality: two authors (USC, plus a practitioner firm), not peer reviewed. It reports a Bonferroni correction across 7 universes and a stationary bootstrap. The daily horizon is outside the program's intraday range, but the universe is close to the program's product list.

### E1-ML-06. Ferreira and Medeiros (2021), minute-by-minute SPY with LSTM and RF
- Citation: Iúri H. Ferreira, Marcelo C. Medeiros, "Modeling and Forecasting Intraday Market Returns: a Machine Learning Approach", arXiv:2112.15108 (Dec 2021). https://arxiv.org/abs/2112.15108
- Retrieved: full text, https://arxiv.org/pdf/2112.15108.
- Claim: using the VIX as a predictor, an LSTM improves one-minute-ahead SPY return forecasts; random forests do not help.
- Quotes: "[quote removed: 28 words]" / "[quote removed: 24 words]" / "[quote removed: 27 words]" / "The sample period extends from January 2005 to December 2016."
- Market: SPY ETF (cash, not futures). Horizon: 1 minute, below the program's range. Costs: none found (no "transaction cost" string in the text). OOS: rolling 30-minute windows within each day.
- Quality: working paper. Low relevance to the program's horizon. Logged because it is one of the few LSTM-versus-RF intraday comparisons on a US index proxy, and there the trees do not win.

### E1-ML-07. Aleti, Bollerslev, Siggaard, intraday market predictability from the factor zoo
- Citation: Saketh Aleti, Tim Bollerslev, Mathias Siggaard, "Intraday Market Return Predictability Culled from the Factor Zoo", manuscript MS-FIN-2023-01657.R1 submitted to Management Science. https://public.econ.duke.edu/~boller/Papers/HFML.pdf
- Retrieved: full text from the author's Duke page (not a fallback).
- Claim: 15-minute returns on the market are predictable out of sample from lagged 15-minute returns on 272 factor and industry portfolios. SPY trading on these forecasts survives half-spread costs. Several ML families were compared, and an equal-weight ensemble scored best.
- Quotes: "[quote removed: 40 words]" / "[quote removed: 26 words]" / "[quote removed: 37 words]" / "[quote removed: 44 words]" / "In particular, the overall highest R2 of 0.212% is obtained" / on cost modelling: "[quote removed: 32 words]" / OOS: "[quote removed: 44 words]" / on shorter horizons, citing others: "return predictability uncovered by their LASSO-based estimation procedures essentially vanishes over longer 5-minute return intervals."
- Market: US equity market (Fama-French market portfolio as the forecast target), traded through SPY (plus QQQ, IVV and IWM in the online appendix). Futures were not tested. Horizon: 15 minutes, inside the program's range. Data: 1996 to 2020, 272 predictor portfolios, OOS from 2004 to 2020. Costs: trade only when the forecast exceeds the half spread, and results are reported net. OOS: expanding window, annual refit.
- Quality: established authors (Bollerslev), in the R1 revision stage at a top journal. The predictors are cross-sectional equity factor returns, which a futures-only data set does not contain. Many model and strategy variants appear in Table 2, and no multiple-testing adjustment across them was found in the extracted text (not verified exhaustively).

### E1-ML-08. Krauss, Do, Huck (2017), DNN vs GBT vs RF, S&P 500 statistical arbitrage
- Citation: Christopher Krauss, Xuan Anh Do, Nicolas Huck, "Deep neural networks, gradient-boosted trees, random forests: Statistical arbitrage on the S&P 500", FAU Discussion Papers in Economics 03/2016; published as European Journal of Operational Research 259(2), 689-702, 2017, doi:10.1016/j.ejor.2016.10.031 (journal metadata from OpenAlex/Crossref).
- Retrieved: full text of the discussion-paper version, https://www.econstor.eu/bitstream/10419/130166/1/856307327.pdf (repository copy, not the journal version).
- Claim: on daily one-day-ahead cross-sectional signals, random forests beat gradient-boosted trees, which beat a lightly tuned DNN. Costs roughly halve returns, and returns decline after 2001.
- Quotes: "[quote removed: 59 words]" / "[quote removed: 62 words]" / "[quote removed: 17 words]" / "[quote removed: 17 words]" / pooling: "[quote removed: 22 words]"
- Market: S&P 500 constituents (cash equities, survivor-bias-free). Horizon: 1 day. Data: December 1992 to October 2015, with 750-day training and 250-day trading windows in 23 batches. Costs: 5 bp per half-turn. OOS: rolling non-overlapping trading windows.
- Quality: peer-reviewed (EJOR). Cash equities at a daily horizon, so the transfer to futures intraday is indirect. The DNN was deliberately not tuned, which the authors say may explain its rank.

### E1-ML-09. Grinsztajn, Oyallon, Varoquaux (2022), trees vs deep learning on tabular data (general ML)
- Citation: Léo Grinsztajn, Edouard Oyallon, Gaël Varoquaux, "Why do tree-based models still outperform deep learning on tabular data?", arXiv:2207.08815 v1 (the preprint says "Under review"). https://arxiv.org/abs/2207.08815
- Retrieved: full text, https://arxiv.org/pdf/2207.08815.
- Claim (general ML, not finance): tree ensembles beat neural networks on medium-sized tabular data. The gap seems to shrink with more training data.
- Quotes: "[quote removed: 19 words]" / "[quote removed: 30 words]" / "[quote removed: 59 words]"
- Data: 45 datasets; about 20,000 compute hours of hyperparameter search per learner. Market, horizon, costs: not applicable (no financial data; i.i.d. train/test splits).
- Quality: large, careful benchmark from INRIA. The authors frame it for i.i.d. tabular data, not time series.

### E1-ML-10. Lim, Zohren, Roberts (2019), Deep Momentum Networks
- Citation: Bryan Lim, Stefan Zohren, Stephen Roberts, "Enhancing Time Series Momentum Strategies Using Deep Neural Networks", arXiv:1904.04912 v3 (Sep 2020). https://arxiv.org/abs/1904.04912
- Retrieved: full text, https://arxiv.org/pdf/1904.04912.
- Claim: a Sharpe-optimised LSTM, pooled over 88 futures, beats TSMOM and MACD benchmarks before costs, and its edge over the benchmarks lasts up to about 2 to 3 bp of costs.
- Quotes: [quote removed: 64 words] / pooling (the training set is every asset-time pair; the Ω definition, math symbols omitted): [quote removed: 17 words] / per-asset normalisation: [quote removed: 18 words] / OOS: [quote removed: 63 words]
- Market: 88 ratio-adjusted continuous futures (Pinnacle CLC): commodities, equities, fixed income, FX. Horizon: daily. Data: 1990 to 2015. Costs: bp-of-turnover sweep; the edge over benchmarks holds to about 2 to 3 bp. OOS: expanding window, 5-year test blocks.
- Quality: Oxford-Man, widely cited. The authors developed both the method and the benchmarks. The search used 50 random-search iterations per recalibration, and no DSR-style deflation was found in the text.

### E1-ML-11. Wood, Giegerich, Roberts, Zohren (2022), Momentum Transformer
- Citation: Kieran Wood, Sven Giegerich, Stephen Roberts, Stefan Zohren, "Trading with the Momentum Transformer: An Intelligent and Interpretable Architecture", arXiv:2112.08534 v3 (Nov 2022). https://arxiv.org/abs/2112.08534
- Retrieved: full text, https://arxiv.org/pdf/2112.08534.
- Claim: an attention-LSTM hybrid (a decoder-only TFT with changepoint features) beats TSMOM and LSTM DMNs on 50 futures, improves net-of-cost results, and adapts better after regime shifts.
- Quotes: "[quote removed: 33 words]" / "[quote removed: 25 words]" / "[quote removed: 36 words]" / per-asset identity inside a pooled model: "asset’s entity embedding [32]" / costs: "[quote removed: 26 words]"
- Market: 50 futures (CM, EQ, FI, FX). Horizon: daily. Data: 1990 to 2020. Costs: bp sweep (0 bp upward). OOS: expanding window, 5-year blocks.
- Quality: Oxford-Man. Many architectures were compared on the same data (Transformer, Decoder-only, Conv, Informer, TFT, TFT-CPD). The paper cites backtest-overfitting work ("The work in [27] explores the issue of backtest over-fitting"), but no deflation of the architecture search was found in the text. How it handles correlation between assets: the extracted text shows none beyond volatility scaling; no correlation adjustment was found.

### E1-ML-12. Zhang, Zohren, Roberts (2019), Deep Reinforcement Learning for Trading
- Citation: Zihao Zhang, Stefan Zohren, Stephen Roberts, "Deep Reinforcement Learning for Trading", arXiv:1911.10107 (Nov 2019). https://arxiv.org/abs/1911.10107
- Retrieved: full text, https://arxiv.org/pdf/1911.10107.
- Claim: DQN, PG and A2C agents with volatility-scaled rewards and a cost term beat TSMOM baselines on 50 futures out of sample from 2011 to 2019.
- Quotes: "[quote removed: 59 words]" / "[quote removed: 52 words]" / "[quote removed: 16 words]"
- Market: 50 futures. Horizon: daily. Costs: a bp cost term inside the reward, with a sweep from 1 bp to 45 bp shown in a figure. OOS: 5-year refit.
- Quality: Oxford-Man. The OOS period is short (9 years). The pooled training detail was not extracted cleanly: the two-column layout broke the text, so how data are pooled across contracts is [unverified] for this paper.

### E1-ML-13. Wood, Kessler, Roberts, Zohren (2024), X-Trend few-shot trend following
- Citation: Kieran Wood, Samuel Kessler, Stephen J. Roberts, Stefan Zohren, "Few-Shot Learning Patterns in Financial Time-Series for Trend-Following Strategies", arXiv:2310.10500 v2 (Mar 2024). https://arxiv.org/abs/2310.10500
- Retrieved: full text, https://arxiv.org/pdf/2310.10500.
- Claim: a cross-attention model trained episodically over contexts from other assets adapts faster after regime changes and can trade unseen assets zero-shot.
- Quotes: "[quote removed: 27 words]" / "[quote removed: 27 words]" / "[quote removed: 46 words]" / on correlation: "[quote removed: 33 words]" / on excluded assets: "we chose to not include any fixed income contract" ... "more correlated than the other futures contracts" (the two fragments are joined by table text in the extraction; order uncertain, so this is [partial]).
- Market: 50 Pinnacle futures, 1990 to 2023. Horizon: daily. Costs: C is in the portfolio return formula; no net-cost figures were extracted. OOS: expanding window, 5-year blocks, with a zero-shot split where the test assets are left out of training.
- Quality: Oxford-Man. The reported gains are relative ("18.9%", "10-fold"), measured over a turbulent sub-window.

### E1-ML-14. Wood, Roberts, Zohren (2026), DeePM
- Citation: Kieran Wood, Stephen J. Roberts, Stefan Zohren, "DeePM: Regime-Robust Deep Learning for Systematic Macro Portfolio Management", arXiv:2601.05975 (Jan 2026). https://arxiv.org/abs/2601.05975
- Retrieved: full text, https://arxiv.org/pdf/2601.05975.
- Claim: a pooled model with shared weights across 50 futures, a lagged cross-asset attention, a macro-graph prior and a worst-window objective roughly doubles classical trend following net of cost from 2010 to 2025. It also names asynchronous closes as a look-ahead source in cross-asset models.
- Quotes: "[quote removed: 49 words]" / on cross-asset leakage: "[quote removed: 37 words]" / on cross-asset dependence: "[quote removed: 18 words]" / shared weights: "[quote removed: 26 words]" / effective sample size: "[quote removed: 22 words]" and "pooling increases the effective sample size, reducing gradient noise and stabilizing optimization." / OOS: "[quote removed: 35 words]" / costs: "We implement a Structural Minimum Cost Model that synthesizes the “Tick Size Constraint" theory (Harris, 2003) with market impact estimates."
- Market: 50 futures and FX. Horizon: daily. Costs: a tick-size-based per-asset cost model with liquidity scalars (table tiers from 0.25 bp for "Ultra-Liquid (S&P 500, US Treasuries)" to 15 bp). OOS: 5-year expanding blocks.
- Quality: Oxford-Man, not peer reviewed. The same group wrote the benchmark architecture (the Momentum Transformer), and its ablations are internal. The N_eff ≈ B × L statement concerns the pooled Sharpe loss over B windows of length L, not over assets, and is hedged "up to dependence adjustments".

### E1-ML-15. Sirignano and Cont (2018/2019), universal features of price formation
- Citation: Justin Sirignano, Rama Cont, "Universal features of price formation in financial markets: perspectives from Deep Learning", arXiv:1803.06917 (Mar 2018) (journal version not verified from the fetched text).
- Retrieved: full text, https://arxiv.org/pdf/1803.06917.
- Claim: a single deep model trained on pooled data from about 500 stocks beats models trained per stock, including on stocks it never saw. Standard normalisations did not help.
- Quotes: [quote removed: 90 words] / Data: [quote removed: 23 words] ... "January 1, 2014 and March 31, 2017." (a stray page or footnote digit between the two fragments omitted) / Transfer: "Universal model trained during time period January 2014-May 2015." with out-of-sample accuracy on about 500 unseen stocks reported for June to August 2015 and January to March 2017.
- Market: NASDAQ equities. Horizon: the next mid-price move (tick level). Costs: none (direction accuracy). OOS: later time periods and stocks held out of training.
- Quality: established authors, billions of observations. Tick horizon. It is evidence for pooling at microstructure scale, not at the program's horizon.

### E1-ML-16. Poh, Roberts, Zohren (2023), transfer ranking under data scarcity
- Citation: Daniel Poh, Stephen Roberts, Stefan Zohren, "Transfer Ranking in Finance: Applications to Cross-Sectional Momentum with Data Scarcity", arXiv:2208.09968 v3 (Feb 2023). https://arxiv.org/abs/2208.09968
- Retrieved: full text, https://arxiv.org/pdf/2208.09968.
- Claim: neural ranking models overfit on instruments with short histories. Sharing parameters with a model trained on a larger source dataset improves the target (the top 10 cryptocurrencies), including after 26 bp costs.
- Quotes: "[quote removed: 74 words]" / "[quote removed: 21 words]" / "[quote removed: 24 words]".
- Market: the target is crypto (top 10 by market capitalisation); source datasets not extracted. Horizon: not extracted. Costs: bp sweep with breakeven about 29 bp. OOS: not extracted.
- Quality: Oxford-Man. The target universe is crypto spot, and the evidence is used only for the claim that pooling or transfer helps when samples are scarce.

### E1-ML-17. Bailey and López de Prado (2014), The Deflated Sharpe Ratio
- Citation: David H. Bailey, Marcos López [quote removed: 18 words] (forthcoming 2014 per the PDF), SSRN 2460551. https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
- Retrieved: full text from the author's site (not a fallback).
- Claim: the expected maximum Sharpe ratio grows with the number of trials. A reported Sharpe has to be tested against that rising threshold, adjusted for non-normality. Correlated trials require an effective N.
- Quotes: [quote removed: 96 words]" (symbol lost in extraction) / "Appendix 3 shows how N can be determined when the trials are not independent." / from Appendix 3: [quote removed: 16 words] / "backtest overfitting in the presence of memory effects leads to negative performance out-of-sample."
- Market, horizon, costs: methodological, none. OOS: not applicable.
- Quality: peer reviewed (JPM). The formulas themselves did not survive text extraction. Anyone implementing DSR should take the equations from the PDF, not from this log.

### E1-ML-18. Bailey, Borwein, López de Prado, Zhu (2015/2017), The Probability of Backtest Overfitting
- Citation: David H. Bailey, Jonathan M. Borwein, Marcos López de Prado, Qiji Jim Zhu, "The Probability of Backtest Overfitting" (revised Feb 2015; published in Journal of Computational Finance per background knowledge, not verified from the fetched text). https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
- Retrieved: full text from the author's site.
- Claim: PBO is the probability that the configuration chosen in sample falls below the median out of sample. CSCV estimates it from the matrix of all trials' returns. It needs the full trial set and has trouble with autocorrelated performance.
- Quotes: [quote removed: 162 words]
- Quality: peer reviewed (the PDF thanks "the Editor and three anonymous referees who peer-reviewed this article").

### E1-ML-19. Bailey, Borwein, López de Prado, Zhu (2014), Pseudo-Mathematics and Financial Charlatanism (MinBTL)
- Citation: Notices of the AMS 61(5), 458-471, May 2014, doi:10.1090/noti1105. https://www.ams.org/notices/201405/rnoti-p458.pdf
- Retrieved: full text from ams.org.
- Claim: for a given number of independent trials there is a minimum backtest length. With 5 years of data, about 45 independent configurations are enough to expect an in-sample Sharpe of 1 from noise.
- Quotes: "[quote removed: 44 words] / "[quote removed: 26 words]" / "[quote removed: 44 words]" / "[quote removed: 27 words]" (typography damaged; the bound reads 2 ln[N] / E[max_N]^2).
- Quality: peer-reviewed expository article. The 45-for-5-years figure assumes independent trials and a target in-sample SR of 1.

### E1-ML-20. Gençay (2026), leakage-safe, search-aware evaluation of LLM strategy discovery
- Citation: Eray Gençay, "What survives honest evaluation? Leakage-safe, search-aware assessment of LLM-driven trading strategy discovery", arXiv:2608.27734 (Aug 2026). https://arxiv.org/abs/2608.27734
- Retrieved: full text, https://arxiv.org/pdf/2608.27734.
- Claim: in an automated discovery system that deflates every result by its own trial ledger, no LLM-discovered strategy certifies. DSR and PBO do not catch look-ahead leakage; only construction (a validated feature registry) does.
- Quotes: "[quote removed: 17 words]" / "[quote removed: 41 words]" / "[quote removed: 29 words]" / "[quote removed: 22 words]" / "[quote removed: 32 words]"
- Market: 453 US stocks (point in time) and 39 multi-asset ETFs, no futures. Horizon: not extracted. Costs: "realistic transaction, impact, and borrow costs". OOS: design window for selection, then a held-out evaluation window.
- Quality: single independent author, not peer reviewed, very recent. Methodologically it is the closest item in this log to an automated discovery program.

### E1-ML-21. Nicolini et al. (2024), Hopfield networks with CPCV (applied CPCV description)
- Citation: Carlo Nicolini et al. (Ipazia SpA, Univ. Trento, FBK), "Hopfield Networks for Asset Allocation", arXiv:2407.17645 (Jul 2024). https://arxiv.org/abs/2407.17645
- Retrieved: full text, https://arxiv.org/pdf/2407.17645.
- Claim: a secondary, applied description of combinatorial purged CV with purge and embargo settings. Used here only because López de Prado's primary text could not be retrieved (R04).
- Quotes: "[quote removed: 88 words]" / "[quote removed: 18 words]" / "We have used the skfolio1 implementation of combinatorial purged cross-validation."
- Market: ETFs, Fama-French portfolios, 66 stocks, 19 commodities; daily data. Quality: applied paper by a practitioner firm. Its CPCV description is secondary to López de Prado (2018). The fold wording ("10 training folds and 8 test folds") is the paper's own; 45 = C(10,8) and 36 = 45 × 8/10 fit N = 10 groups with k = 8 test groups (my arithmetic).

### E1-ML-22. Harvey, Liu, Zhu (2014/2016), "...and the Cross-Section of Expected Returns"
- Citation: Campbell R. Harvey, Yan Liu, Heqing Zhu, NBER Working Paper 20592 (Oct 2014) (published RFS 2016 per background knowledge, not verified from the fetched text). https://www.nber.org/system/files/working_papers/w20592/w20592.pdf
- Retrieved: full text from NBER.
- Claim: given the amount of factor mining, a new factor needs a t-ratio above about 3.0.
- Quotes: "[quote removed: 31 words]" / "[quote removed: 46 words]"
- Quality: peer reviewed (RFS). The t > 3.0 figure is calibrated to the history of cross-sectional equity factor publications, not to any one search.

### E1-ML-23. Sokolovsky, Arnaboldi, Bacardit, Gross (2022), VCRB on ES and B6 with SHAP interaction check
- Citation: Artur Sokolovsky, Luca Arnaboldi, Jaume Bacardit, Thomas Gross, "Volume-Centred Range Bars: Novel Interpretable Representation of Financial Markets Designed for Machine Learning Applications", arXiv:2103.12419 v4 (May 2022; "Preprint submitted to Elsevier"). https://arxiv.org/abs/2103.12419
- Retrieved: full text, https://arxiv.org/pdf/2103.12419.
- Claim: on CME ES and B6 futures, CatBoost feature interactions read directly off the trees' decision paths closely match SHAP interaction values, so the authors call SHAP interactions reliable in this setting. The test is agreement between two explanation methods, not an out-of-sample test of a distilled rule.
- Quotes: "[quote removed: 24 words]" / "[quote removed: 28 words]" / "[quote removed: 28 words]" / OOS: "[quote removed: 49 words]" / "[quote removed: 34 words]"
- Market: ES and B6 futures (volume-based bars). Horizon: pattern-level classification (not extracted in time units). Costs: none found (no "transaction" or "commission" strings). OOS: sliding 3-month batches.
- Quality: university group, preprint. Only some configurations beat the no-information model. Of the Q4 sources, this is the only futures-specific item that checks explanation reliability.

### E1-ML-24. Naviglio and Lillo (2026), from a DNN to a SHAP-inspired parametric model
- Citation: Manuel Naviglio, Fabrizio Lillo, "Explainable Deep Learning for Price–Trade Dynamics: From Black-Box Forecasts to Effective Parametric Models", arXiv:2609.06085 (Sep 2026). https://arxiv.org/abs/2609.06085
- Retrieved: full text, https://arxiv.org/pdf/2609.06085.
- Claim: Shapley analysis of a DNN on high-frequency returns and signed volume suggested a small nonlinear parametric model. On held-out data it beats the linear VAR and comes close to the DNN.
- Quotes: "[quote removed: 31 words]" / "[quote removed: 40 words]" / "[quote removed: 24 words]" / "[quote removed: 22 words]"
- Market: 10 NASDAQ stocks (LOBSTER), trade-by-trade. Horizon: next trade/event. Data: one month. Costs: none (R² only). OOS: one 50/50 chronological split.
- Quality: Scuola Normale Superiore (Lillo is an established microstructure author), preprint. One month of data. The distilled model was tested out of sample, but only on the same month and stocks, and only on R².

### E1-ML-25. Friedman and Popescu (2008), RuleFit
- Citation: Jerome H. Friedman, Bogdan E. Popescu, "Predictive Learning via Rule Ensembles", Annals of Applied Statistics 2(3), 916-954, 2008, doi:10.1214/07-AOAS148; arXiv:0811.1679.
- Retrieved: full text, https://arxiv.org/pdf/0811.1679.
- Claim (general ML): sparse linear combinations of short conjunctive rules, taken from tree ensembles and fitted with a lasso, reach accuracy comparable to the best methods and come with interaction diagnostics.
- Quotes: "[quote removed: 41 words]" / "[quote removed: 36 words]" / "[quote removed: 44 words]" / "[quote removed: 22 words]" [continues "used in training" per the sentence; cut at the page break, so partial].
- Quality: peer reviewed (AOAS), foundational. No financial data.

### E1-ML-26. Bastani, Kim, Bastani (2017/2019), model extraction into decision trees
- Citation: Osbert Bastani, Carolyn Kim, Hamsa Bastani, "Interpreting Blackbox Models via Model Extraction", arXiv:1705.08504 v6 (Jan 2019). https://arxiv.org/abs/1705.08504
- Retrieved: full text, https://arxiv.org/pdf/1705.08504.
- Claim (general ML): a surrogate tree fitted to the black box's labels overfits unless new inputs are actively sampled and labelled by the black box. Fidelity is measured on held-out points as agreement with the black box, not with the truth.
- Quotes: "[quote removed: 19 words]" / "[quote removed: 17 words]" / "[quote removed: 37 words]".
- Quality: peer reviewed at a workshop or conference per background knowledge (not verified). Medical and control benchmarks, no finance.

### E1-ML-27. Lundberg et al. (2019), TreeExplainer and SHAP interaction values
- Citation: Scott M. Lundberg et al., "Explainable AI for Trees: From Local Explanations to Global Understanding", arXiv:1905.04610 (May 2019). https://arxiv.org/abs/1905.04610
- Retrieved: full text, https://arxiv.org/pdf/1905.04610.
- Claim (general ML): exact polynomial-time Shapley values for tree ensembles; SHAP interaction values split out pairwise effects. The older path-based (Saabas) attributions are inconsistent.
- Quotes: "[quote removed: 35 words]" / "[quote removed: 32 words]" / "[quote removed: 25 words]" (for model-agnostic methods, not TreeExplainer) / "[quote removed: 24 words]".
- Quality: widely used method paper (published in Nature Machine Intelligence 2020 per background knowledge, not verified). Medical data. It proves nothing about out-of-sample validity of rules.

### E1-ML-28. Molnar et al. (2020/2021), pitfalls of model-agnostic interpretation
- Citation: Christoph Molnar et al., "General Pitfalls of Model-Agnostic Interpretation Methods for Machine Learning Models", arXiv:2007.04131 v2 (Aug 2021). https://arxiv.org/abs/2007.04131
- Retrieved: full text, https://arxiv.org/pdf/2007.04131.
- Claim (general ML): PDP, permutation importance and SHAP mislead when the model does not generalise, when features are dependent (they extrapolate), and when estimation and model-refit variance are ignored.
- Quotes: "[quote removed: 30 words]" / "[quote removed: 46 words]" / "Accumulated local effect plots (ALE) [2] can be applied when features are d[ependent]" (cut in the extraction) / "[quote removed: 37 words]" / "[quote removed: 22 words]" (cut).
- Quality: LMU Munich group, published in a Springer xxAI volume per background knowledge (not verified). No finance.

### E1-ML-29. Lu and Lee (2025), Knowledge Distillation Decision Tree
- Citation: Xuetao Lu, J. Jack Lee, "Knowledge Distillation Decision Tree for Unravelling Black-box Machine Learning Models", arXiv:2206.04661 v4 (Apr 2025). https://arxiv.org/abs/2206.04661
- Retrieved: full text, https://arxiv.org/pdf/2206.04661.
- Claim (general ML): a tree distilled from a black box using pseudo-data sampled from the teacher can be made structurally stable under the randomness of the training data. The authors report the distilled tree predicts about as well as the teacher.
- Quotes: "[quote removed: 36 words]" / "[quote removed: 21 words]" / "[quote removed: 17 words]" / "[quote removed: 20 words]"
- Quality: MD Anderson biostatistics, preprint. Simulations and one real (non-financial) dataset.

## Per-question synthesis (evidence only)

### Q1. Model families with OOS, net-of-cost predictability at 15 min to 1 day in liquid futures, and data sizes
- Direct evidence on CME futures at intraday horizons is thin. The only futures-intraday ML comparison in the log, E1-ML-01 (MNQ, 944 days of 5-minute bars, 10:30 to close), finds no OOS skill for gradient boosting or an LSTM (best permutation p = 0.135) and reports unstable feature importance across folds. It is single-author, unreviewed and cost-free.
- The only net-of-cost positive result at the program's 15-minute horizon is E1-ML-07. It covers the US equity market traded through SPY (not futures), uses a 1996 to 2020 sample and predictors built from 272 equity factor portfolios. Net Sharpe is 1.37 with a half-spread cost rule. PLS, FNN and GBRT all exceed a 1.20 Sharpe, the equal-weight ensemble is best, and the best OOS R² is 0.212%. It does not rank trees against networks.
- At daily horizons on liquid futures, deep sequence models trained on pooled cross-asset data report net-of-cost gains over TSMOM baselines: E1-ML-10 (88 futures, edge up to about 2 to 3 bp), E1-ML-11 (50 futures), E1-ML-12 (50 futures, cost term in the reward), E1-ML-14 (50 futures, 2010 to 2025, about 2x classical trend net). All come from one group (Oxford-Man) and compare against rule baselines, not against tree models. E1-ML-05 (16 CME futures, daily) is more mixed: learned policies lead in some sleeves, and the pooled transformer "matches, rather than significantly beats, 1/N".
- Trees versus deep networks: no source compares them on futures at 15 min to 1 day. E1-ML-08 (daily S&P 500 stocks, net of 5 bp per half-turn) ranks RF > GBT > DNN with an untuned DNN. E1-ML-06 (SPY, 1-minute) finds the LSTM helps and RF does not. E1-ML-09 (general tabular ML) finds trees best at about 10k samples, with the gap shrinking at 50k. The sources disagree by setting, and none settles the question for the program's setting.
- Order-book deep learning at longer horizons: DeepLOB (E1-ML-02) tests only up to 100 events (about 20 s from its 0.192 s mean spacing) with costless mid-price fills. Lucchese et al. (E1-ML-04) find predictability lasts about 50 to 300 updates, "a few milliseconds to nearly half a second". Briola et al. (E1-ML-03) find the signal's usefulness depends on low-latency infrastructure. No source shows LOB deep-learning predictability at minutes to hours. Kolm et al. (R01, "multiple horizons") could not be retrieved and is [unverified].
- Data-size statements: E1-ML-01's authors argue that transformer-scale models need "orders of magnitude" more than four years of one-instrument intraday data. E1-ML-05 reports that engineered features "added little" OOS. No source gives a quantitative sample-size threshold for futures intraday ML.

### Q2. Pooled cross-asset models: effective sample size and handling of cross-asset correlation
- Pooling is the default in the Oxford-Man futures work. E1-ML-10 trains on "all M possible prediction and target tuples across all N assets". Per-asset normalisation is by volatility scaling of targets and positions (E1-ML-10, E1-ML-12, E1-ML-13), and E1-ML-11 and E1-ML-14 add a learned per-asset embedding inside shared weights.
- Evidence that pooling beats per-asset models comes mostly from tick-level equities: Sirignano and Cont (E1-ML-15, about 1000 NASDAQ stocks) find a universal model beats asset-specific models, generalises to unseen stocks, and gains nothing from volatility/price/spread normalisation. Lucchese et al. (E1-ML-04) report, as preliminary, that pooled models may learn different patterns. At daily futures horizons, X-Trend (E1-ML-13) reports zero-shot transfer to held-out assets, and Poh et al. (E1-ML-16) report that parameter sharing or transfer reduces overfitting on short-history targets (crypto).
- Effective sample size: no source quantifies the effective-sample-size gain from pooling across correlated assets. The only explicit statement, in E1-ML-14, is N_eff ≈ B × L "up to dependence adjustments", and it concerns pooling time windows in the Sharpe loss, not assets.
- Correlation handling, as reported: X-Trend assumes a diagonal covariance (E1-ML-13), which the authors call reasonable "outside of the tail", and leaves out fixed-income contracts because they are more correlated. DeePM (E1-ML-14) regularises cross-asset dependence with a macro-graph prior and applies a strict lag to cross-asset attention because asynchronous closes create look-ahead. E1-ML-05 measures mean pairwise daily correlation of 0.67 within an asset class and 0.05 across classes on 16 CME futures. It uses Bonferroni across universes but makes no correlation adjustment to sample size. No source adjusts significance tests for cross-asset correlation within a pooled model.
- Disagreement: E1-ML-15 finds that standard normalisations do not help at tick level, while the futures papers treat volatility scaling as central (E1-ML-10 credits it among the key drivers). The settings differ (tick direction versus daily sizing).

### Q3. Leakage, purged/embargoed CV, CPCV, and how many configurations a search can try
- DSR (E1-ML-17): the expected maximum Sharpe grows with the number of independent trials. Reported Sharpes should be deflated by the trial count and its dispersion, with an effective N for correlated trials (Appendix 3). The authors call a backtest without search accounting "worthless".
- MinBTL (E1-ML-19): with 5 years of data, "no more than forty-five independent model configurations should be tried" before an in-sample SR of 1 is expected from noise. For 2 years the figure is 7. These counts assume independent trials, and the authors suggest PCA to estimate the effective N for dependent trials.
- PBO/CSCV (E1-ML-18): the selected configuration's out-of-sample rank against the median across all combinatorial splits. It needs every trial ("Hiding trials will lead to an underestimation"), and the authors say it may mislead when performance series are strongly autocorrelated and S is large. They call hold-out unreliable, especially for small samples.
- Search-count hurdles (E1-ML-22): the t-ratio hurdle for new factors rises from 2.0 to above 3.0 given the history of factor mining.
- Automated discovery (E1-ML-20): deflating by the agent's own trial ledger rejected every LLM-found strategy (up to 100 candidates). A leaky oracle with Sharpe 35 passed DSR and PBO, so these statistics do not detect look-ahead. The paper also reports that SR 0.6 needs about 11 years OOS to reach t ≈ 2, and that a low PBO did not stop an OOS collapse.
- Purging and embargo: no primary López de Prado text was retrieved (R04, blocked). The only full-text source is E1-ML-21, an applied use of CPCV with 21-day purge and embargo, N = 10 groups and k = 8 test groups (45 splits, 36 paths). The comparison of CPCV against walk-forward and K-fold (Arian et al., R03) is [unverified]. Its snippet claims CPCV had lower PBO and higher DSR.
- Cross-asset leakage: E1-ML-14 identifies same-day cross-asset mixing under asynchronous closes as a look-ahead that "disappears in live trading".

### Q4. Turning a fitted model into plain rules: what survives and how it is tested OOS
- General ML (labelled): RuleFit (E1-ML-25) fits lasso-selected short conjunctive rules drawn from tree ensembles and reports accuracy "comparable to the best methods", with interaction statistics built on partial dependence. Model-extraction trees (E1-ML-26) overfit unless new inputs are actively sampled and labelled by the black box. Fidelity is measured on held-out points as agreement with the black box, not with the true outcome. KDDT (E1-ML-29) targets structural stability of the distilled tree under data randomness and reports train and test accuracy close to the teacher (non-financial data).
- Explanation reliability (general ML): TreeSHAP (E1-ML-27) gives exact Shapley and interaction values for trees and shows path-based attributions are inconsistent. Molnar et al. (E1-ML-28) warn that PDP, PFI and SHAP mislead when the model overfits, when features are dependent (they extrapolate, and ALE is suggested instead), and when model-refit variance is ignored: an apparent effect "could cancel out once averaged over multiple model fits".
- Finance: on ES and B6 futures, E1-ML-23 checks that SHAP interactions agree with interactions read from CatBoost decision paths. That is an explanation-consistency test, not an out-of-sample test of a rule, and the underlying models beat no-information only in some configurations. E1-ML-24 (NASDAQ trade-level, one month) distils a DNN via Shapley analysis into a parametric model. On a 50/50 chronological split, the distilled model beats a linear VAR and comes "comparable" to the DNN in R². There is no trading test and no cost treatment.
- No source in the log takes a model trained on futures at 15 min to 1 day, distils it into rules, and tests the rules out of sample net of cost. For this program's setting: no source found.
- What the sources say survives distillation: short rules or low-order structure (RuleFit's claim; E1-ML-24's recent-lag nonlinear terms). What they say does not reliably survive: feature rankings under noise (E1-ML-01's fold-to-fold instability) and effects estimated on extrapolated or dependent feature regions (E1-ML-28).

## Could not finish or verify
- Not retrieved (so every claim from them is [unverified]): Kolm, Turiel, Westray 2023 (R01), Liu and Stentoft (R02), Arian, Norouzi, Seco 2024 (R03), López de Prado 2018 JPM paper and AFML chapter 7 (R04). The primary definitions of purged and embargoed k-fold and CPCV are therefore not quoted from their author.
- DSR, PBO and MinBTL equations did not survive pdftotext. Take them from the PDFs, not from this log.
- Journal venues marked "per background knowledge" (DeepLOB, PBO in J. Comp. Finance, HLZ in RFS, TreeSHAP in Nat. Mach. Intell., Molnar in xxAI, Bastani) were not verified from the fetched text.
- E1-ML-12 (DRL) and E1-ML-13 (X-Trend): two-column extraction damaged some passages. How DRL pools across contracts is [unverified], and one X-Trend fixed-income exclusion quote is marked [partial].
- Budget-limited leads, not read: Frosst and Hinton soft decision tree, born-again tree ensembles, Ghosh et al. LSTM/RF intraday, López de Prado 1408.1159, 2412.12516 (Enhanced Momentum Transformers), 2303.16532 (futures GNN), and the Poh et al. learning-to-rank papers.
- Firecrawl credits were exhausted at about 17:47. No WebSearch budget notice was seen.
