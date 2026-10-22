| # | Claim | Source | Verbatim quote | Saved file |
|---|---|---|---|---|
| 1 | DSR deflates by the number of independent trials and the variance of trial results | Bailey and López de Prado 2014 | "the number of independent trials carried out (N); ii) the variance of the backtest results" | `bailey_lopezdeprado_2014_dsr.txt` |
| 2 | DSR's N means independent trials, not raw trials | Bailey and López de Prado 2014 | "It is critical to understand that the N used to compute" | `bailey_lopezdeprado_2014_dsr.txt` |
| 3 | DSR paper links its correction to shrinkage and regression to the mean | Bailey and López de Prado 2014 | "regression to the mean" | `bailey_lopezdeprado_2014_dsr.txt` |
| 4 | Program's DSR uses the population variance of trial Sharpe ratios | repo code | "the Sharpe variance over ``variance_over`` (population variance)" | `screening/stage_e_verdict.py` |
| 5 | Top S&P eigenvalue far above the MP edge | Laloux et al. 1999 | "25 times larger than the predicted" | `laloux_1999_noise_dressing.txt` |
| 6 | MP fits most of the S&P spectrum; top 6% exceed the edge | Laloux et al. 1999 | [quote removed: 19 words] | `laloux_1999_noise_dressing.txt` |
| 7 | Most US stock correlation eigenvalues lie in the RMT band | Plerou et al. 2002 | "a majority of the eigenvalues of C fall within the RMT bounds" | `plerou_2002_rmt.txt` |
| 8 | Cleaning lowers out-of-sample risk on stock panels | Bun, Bouchaud and Potters 2017 | "it is always better to use a cleaned correlation matrix" | `bun_bouchaud_potters_2017_cleaning.txt` |
| 9 | Effective q differs from N/T in financial data | Bun, Bouchaud and Potters 2017 | "one often observes empirically, especially with financial data, that the value of q = N/T" | `bun_bouchaud_potters_2017_cleaning.txt` |
| 10 | RIE best in all but one case; LW linear wins once | Bun, Bouchaud and Potters 2017 | [quote removed: 16 words] | `bun_bouchaud_potters_2017_cleaning.txt` |
| 11 | Negative: no estimator beats sample covariance long-only with T > N | Pantaleo et al. 2011 | [quote removed: 25 words] | `pantaleo_2011_covariance.txt` |
| 12 | Sample covariance should not be used for optimization | Ledoit and Wolf 2004 (JPM) | "nobody should be using the sample covariance matrix for the purpose of portfolio optimization" | `ledoit_wolf_2004_honey.txt` |
| 13 | Shrinkage cuts tracking error, raises information ratio | Ledoit and Wolf 2004 (JPM) | [quote removed: 21 words] | `ledoit_wolf_2004_honey.txt` |
| 14 | Optimal shrinkage intensity derivation (first-order condition) | Ledoit and Wolf 2004 (JMVA) | "The first order condition is" | `ledoit_wolf_2004_jmva.txt` |
| 15 | Nonlinear shrinkage dominates linear in stock backtests | Ledoit and Wolf 2017 | [quote removed: 20 words] | `ledoit_wolf_2017_goldilocks.txt` |
| 16 | Analytical NLS is fast and scales to p = 10,000 | Ledoit and Wolf 2020 | [quote removed: 18 words] | `ledoit_wolf_analytical_nls.txt` |
| 17 | Oracle nonlinear formula is due to Ledoit and Péché | Ledoit and Wolf 2020 | "was first discovered by Ledoit and Péché (2011, Theorem 3)" | `ledoit_wolf_analytical_nls.txt` |
| 18 | Largest estimates overstate their means (selection bias) | Efron 2011 | [quote removed: 28 words] | `efron_2011_tweedie.txt` |
| 19 | Normal prior gives Tweedie posterior mean (1 - 1/V) z | Efron 2011 | "Tweedie’s formula becomes E{µ/z} = (1 − 1/V )z." | `efron_2011_tweedie.txt` |
| 20 | James-Stein replaces 1/V by an unbiased estimate | Efron 2011 | "substitutes the unbiased estimator" | `efron_2011_tweedie.txt` |
| 21 | EB bias correction worked in Efron's examples | Efron 2011 | "the empirical Bayes bias correction lˆi0 was quite effective in both groups" | `efron_2011_tweedie.txt` |
| 22 | Shrinkage toward the prior is what removes false discoveries | Jensen, Kelly and Pedersen 2021 (WP) | "Reduction of false discoveries is achieved first by shrinking estimates toward the prior." | `jensen_kelly_pedersen_2021_replication.txt` |
| 23 | Hierarchical model shrinks toward cluster means | Jensen, Kelly and Pedersen 2021 (WP) | [quote removed: 22 words] | `jensen_kelly_pedersen_2021_replication.txt` |
| 24 | Joint estimation increases discoveries | Jensen, Kelly and Pedersen 2021 (WP) | [quote removed: 18 words] | `jensen_kelly_pedersen_2021_replication.txt` |
| 25 | Factors replicate out-of-sample internationally | Jensen, Kelly and Pedersen 2021 (WP) | "covering 93 countries" | `jensen_kelly_pedersen_2021_replication.txt` |
| 26 | Naive inference on the selected best is biased | Andrews, Kitagawa and McCloskey 2018 (WP) | "conventional estimates are biased and conventional confidence intervals are unreliable" | `andrews_kitagawa_mccloskey_2018_winners.txt` |
| 27 | Winners problem covers the best backtested strategy | Andrews, Kitagawa and McCloskey 2018 (WP) | "the best-performing investment strategy based on historical data" | `andrews_kitagawa_mccloskey_2018_winners.txt` |
| 28 | EB shrinkage of published anomalies is only 10-15% | Chen and Zimmermann (arXiv 2209.13623) | "the average correction (shrinkage) accounts for only 10 to 15 percent of in-sample mean returns" | `chen_zimmermann_pubbias_eb.txt` |
| 29 | EB-selected data-mined strategies earn out of sample (gross) | Chen and Dim (arXiv 2311.10685v3) | "earns out-of-sample returns of 5.7% per year over the 1983-2020 sample" | `chen_dim_high_throughput.txt` |
| 30 | Negative: EB accuracy worse post-2004 | Chen and Dim (arXiv 2311.10685v3) | "Post-2004, EB has more difficulty with accuracy" | `chen_dim_high_throughput.txt` |
| 31 | Popular multiple-testing methods miss OOS performers | Chen and Dim (arXiv 2311.10685v3) | "Multiple testing methods popular in finance fail to identify most out-of-sample performers" | `chen_dim_high_throughput.txt` |
| 32 | EB and FDR are strongly identified from published data | Chen (arXiv 2204.10275) | "empirical Bayes shrinkage and the FDR) can be strongly identified" | `chen_tstat_hurdles.txt` |
| 33 | Multiple-testing haircut is nonlinear | Harvey and Liu 2015 | [quote removed: 22 words] | `harvey_liu_2015_backtesting.txt` |
| 34 | BMA improves out-of-sample prediction (non-finance) | Hoeting et al. 1999 | "In these examples, BMA provides improved out-ofsample predictive performance." | `hoeting_1999_bma.txt` |
| 35 | BMA beats model selection for stock-return predictability | Avramov 2002 (2001 draft) | "the out-of-sample performance of the Bayesian approach is superior to that of model selection criteria" | `avramov_2002_bma_draft.txt` |
| 36 | Shannon's uniqueness theorem for H | Shannon 1948 | "three above assumptions is of the form" | `shannon_1948.txt` |
| 37 | Stock price changes near maximal entropy | Fiedor 2014 | [quote removed: 24 words] | `fiedor_2014_frequency_predictability.txt` |
| 38 | Predictability is not profitability | Fiedor 2014 | "We propose that predictability is a prerequisite for profitability" | `fiedor_2014_frequency_predictability.txt` |
| 39 | LZ and CTW estimates agree | Fiedor 2014 | "both used algorithms are indeed highly correlated" | `fiedor_2014_frequency_predictability.txt` |
| 40 | LZ estimator definition | Fiedor 2014 | [quote removed: 21 words] | `fiedor_2014_frequency_predictability.txt` |
| 41 | ApEn needs about 1000 points | Pincus 1991 (abstract only) | "can classify complex systems, given at least 1000 data values" | `pincus_1991_apen_pmc.html.txt` |
| 42 | ApEn is biased | Delgado-Bonal and Marshak 2019 | "Due to its theoretical definition, ApEn is a biased statistic" | `delgado_bonal_2019_apen_sampen.txt` |
| 43 | SampEn excludes self-matches | Delgado-Bonal and Marshak 2019 | "SampEn does not allow self-counting while ApEn does" | `delgado_bonal_2019_apen_sampen.txt` |
| 44 | ApEn/SampEn rankings flip with tolerance r | Delgado-Bonal and Marshak 2019 | [quote removed: 19 words] | `delgado_bonal_2019_apen_sampen.txt` |
| 45 | KSG MI estimator is data efficient and low bias | Kraskov, Stögbauer and Grassberger 2004 | "adaptive (the resolution is higher where data are more numerous), and have minimal bias" | `kraskov_2004_mi.txt` |
| 46 | MI has no direction | Schreiber 2000 | [quote removed: 16 words] | `schreiber_2000_transfer_entropy.txt` |
| 47 | TE is directional | Schreiber 2000 | [quote removed: 19 words] | `schreiber_2000_transfer_entropy.txt` |
| 48 | Gaussian TE equals Granger causality up to factor 2 | Barnett, Barrett and Seth 2009 | "Granger causality and transfer entropy are equivalent up to a factor of 2" | `barnett_2009_granger_te.txt` |
| 49 | Markov bootstrap null for TE | Dimpfl and Peter 2012 (WP) | [quote removed: 18 words] | `dimpfl_peter_2012_te.txt` |
| 50 | TE p-values give the lead-lag timescale | Bongiorno and Challet 2022 (arXiv 2206.10173) | "allows to measure the timescale at which information transfer is maximal and vanishes" | `te_leadlag_pvalues_2022.txt` |
| 51 | Lead-lag predicts 60% of lagger moves | Huth and Abergel 2014 | [quote removed: 22 words] | `huth_abergel_2014_leadlag.txt` |
| 52 | Negative: lead-lag does not pay the spread with market orders | Huth and Abergel 2014 | [quote removed: 19 words] | `huth_abergel_2014_leadlag.txt` |
| 53 | Lead-lag may still help market making | Huth and Abergel 2014 | "it could be used for other trading purposes such as market-making or best execution" | `huth_abergel_2014_leadlag.txt` |
| 54 | Stock response to index-future move about 1 s | Huth and Abergel 2014 | [quote removed: 21 words] | `huth_abergel_2014_leadlag.txt` |
| 55 | Cloud GPU price: RTX 4090 | RunPod pricing page (fetched 2026-10-21) | "RTX 4090 24 GB VRAM 41 GB RAM 6 vCPUs $ 0.89 /hr" | `runpod_pricing.html.txt` |
| 56 | Cloud GPU price: A100 PCIe 80 GB | RunPod pricing page (fetched 2026-10-21) | "A100 PCIe 80 GB VRAM 117 GB RAM 8 vCPUs $ 1.79 /hr" | `runpod_pricing.html.txt` |
| 57 | Cloud GPU price: H100 PCIe | RunPod pricing page (fetched 2026-10-21) | "H100 PCIe 80 GB VRAM 188 GB RAM 16 vCPUs $ 2.89 /hr" | `runpod_pricing.html.txt` |
| 58 | Cloud GPU price: A100 PCIe 40 GB per GPU-hour | Lambda pricing page (fetched 2026-10-21) | "NVIDIA A100 PCIe 40 GB 120 900 GiB 1 TiB SSD $1.99" | `lambda_pricing.html.txt` |
