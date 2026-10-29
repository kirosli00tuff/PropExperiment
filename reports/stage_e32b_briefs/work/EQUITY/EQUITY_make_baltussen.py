"""EQUITY helper: build reports/stage_e32b_briefs/F2_shared_baltussen.json from facts read by grep/line ranges
of reports/stage_e13_briefs/pages/InfoSource/baltussen_etal_2021_jfe.md (Stage E.32b, EquityReader-OpusHigh).
Values below were transcribed from the saved full text; line numbers are given in each item's detail."""
import json
import subprocess

SRC = "reports/stage_e13_briefs/pages/InfoSource/baltussen_etal_2021_jfe.md"
OUT = "reports/stage_e32b_briefs/F2_shared_baltussen.json"
SOURCE = {
    "file": SRC,
    "field": None,
    "url": "https://pure.eur.nl/files/58145484/1_s2.0_S0304405X21001598_main.pdf (doi 10.1016/j.jfineco.2021.04.029)",
    "fetched_utc": "2026-10-03T22:07:21Z (Stage E.13, firecrawl; reports/stage_e13_briefs/pages/InfoSource/fetch_log.md row I-37b)",
    "sha256": "18cb436e9d18cb3eff3565cddfe85b35fa1c5d5d8bf2afb85df42b6ab49e0465",
}
DESIGN = ("[quote removed: 20 words]"
          "[quote removed: 17 words]"
          "futures (09:30-16:00 ET for US index futures), volume-spike times for others. In-sample pooled/individual "
          "OLS plus a recursive expanding-window out-of-sample R2 (min 500 obs) with a Clark-West test; trading "
          "results NOT net of costs. Data: Tick Data LLC one-minute bars.")
COSTS_Q = [quote removed: 36 words]

items = []


def add(codes, field, value, scope, window, detail, quote, negative=False):
    items.append({
        "id": f"SB-{len(items) + 1}", "codes": codes, "topic": "T6", "field": field, "value": value,
        "scope": scope, "window": window, "detail": detail, "quote": quote, "source": SOURCE,
        "verified": "full_text", "pointer": False, "negative": negative,
    })


# ---- asset-class items (Table 2 pooled, Table 5 subsamples, Table 6 strategy) ----
CLASS = [
    ("equity", ["M2K", "RTY", "MYM", "YM", "MNQ", "NQ"], "17 developed-market equity index futures",
     "[quote removed: 18 words]"
     "[quote removed: 18 words]"
     "[quote removed: 16 words]",
     "| βROD |  |  | 4.18*** (7.29) |  |  | 1.90*** (5.97) |"),
    ("bonds", ["ZT", "ZF", "ZN", "ZB", "2YY", "5YY", "10Y", "30Y"], "16 developed-market government bond futures",
     "[quote removed: 18 words]"
     "[quote removed: 18 words]"
     "in the sample; listed only because they share the asset class.",
     "[quote removed: 24 words]"),
    ("commodities", ["MCL", "QM", "CL", "MNG", "QG", "NG", "MGC", "GC", "SIL", "SI", "MHG", "HG", "MZC", "MZS",
                     "MZW", "MZL", "MZM", "XC", "XK", "XW", "ZC", "ZS", "ZW", "ZL", "ZM"],
     "21 commodity futures (5 metals, 4 energies, 12 softs incl. grains and livestock)",
     "[quote removed: 18 words]"
     "[quote removed: 17 words]"
     "[quote removed: 17 words]",
     "[quote removed: 24 words]"),
    ("currencies", ["M6E", "6E", "M6A", "6A"], "8 US-listed currency futures",
     "[quote removed: 19 words]"
     "[quote removed: 17 words]"
     "[quote removed: 18 words]",
     "[quote removed: 24 words]"),
]
for cls, codes, scope_txt, detail, quote in CLASS:
    add(codes, "directional_study", f"market intraday momentum, {cls}: positive, significant (pooled, full sample)",
        "asset_class", "1974-12 to 2020-05 (class-specific starts; Tables A1-A4)",
        f"Baltussen, Da, Lammers, Martens (2021) JFE 142(1), peer-reviewed. {scope_txt}. {DESIGN} {detail}", quote)

add(["M6E", "6E", "M6A", "6A"], "directional_study",
    "currency intraday momentum NOT significant in 2000-2020 subsample", "asset_class", "2000-2020",
    "Table 5 Panel B (post-2000 subsample), pooled currency futures: beta_ONFH 0.38 (t 1.29), beta_ROD 0.33 "
    "[quote removed: 18 words]",
    "[quote removed: 24 words]",
    negative=True)

add(["all"], "directional_study", "[quote removed: 18 words]",
    "futures_broad", "1974-2020",
    "[quote removed: 16 words]"
    "claim is a sentence only. ES is not a candidate in E.32b.",
    COSTS_Q + "[quote removed: 39 words]

add(["all"], "directional_study", "effect reverts over the next days; present in both subsamples", "futures_broad",
    "1974-2020", "Conclusion (l.3191-3197). Sharpe 0.87 to 1.73 across classes (gross).",
    [quote removed: 24 words]

# ---- product-level rows (Appendix B Panel B individual regressions, Newey-West t) ----
HDR = ("Columns: beta_ONFH, R2, R2_OOS | beta_ONFH, beta_M, beta_SLH, R2, R2_OOS | beta_ROD, R2, R2_OOS "
       "(Newey-West t in parentheses; R2 and slopes x100).")
PROD = [
    # codes, paper symbol, name, window, table row (verbatim), finding, negative
    (["MYM", "YM"], "YM", "Dow Jones futures (standard before mini)", "1997-10-08 to 2020-05-01, 5639 obs",
     "[quote removed: 30 words]",
     "beta_ROD 5.02*** (t 4.12), R2_OOS 2.18%***", False),
    (["MNQ", "NQ"], "NQ", "NASDAQ 100 futures (standard before mini)", "1996-04-12 to 2020-05-01, 6017 obs",
     "[quote removed: 30 words]",
     "beta_ROD 6.36*** (t 7.97), R2_OOS 3.76%***", False),
    (["M2K", "RTY"], "ER", "Russell 2000 ICE/CME futures (standard before mini; ICE then CME)", "1993-02-08 to 2020-05-01, 6746 obs",
     "[quote removed: 30 words]",
     "beta_ROD 6.00*** (t 5.86), R2_OOS 3.15%***", False),
    (["ES"], "ES", "S&P 500 futures (not an E.32b candidate; context)", "1982-04-23 to 2020-05-01, 9535 obs",
     "[quote removed: 30 words]",
     "beta_ROD 6.18*** (t 4.97), R2_OOS 2.29%***", False),
    (["ZT"], "TU", "US 2-year T-note futures", "1991-01-04 to 2020-05-01, 7153 obs",
     "[quote removed: 30 words]",
     "beta_ROD 2.07*** (t 4.45), R2_OOS 0.70%***", False),
    (["ZF"], "FV", "US 5-year T-note futures", "1988-07-06 to 2020-05-01, 7907 obs",
     "[quote removed: 30 words]",
     "beta_ROD 2.33*** (t 6.25), R2_OOS 0.93%***", False),
    (["ZN"], "TY", "US 10-year T-note futures", "1983-01-05 to 2020-05-01, 9296 obs",
     "[quote removed: 30 words]",
     "beta_ROD 2.53*** (t 6.96), R2_OOS 0.86%***", False),
    (["ZB"], "US", "US 30-year T-bond futures", "1982-10-05 to 2020-05-01, 9366 obs",
     "[quote removed: 30 words]",
     "beta_ROD 2.11*** (t 3.85), R2_OOS 0.22%***", False),
    (["UB"], "UB", "Ultra T-bond futures (not an E.32b candidate; context)", "2010-02-03 to 2020-05-01, 2564 obs",
     "[quote removed: 30 words]",
     "beta_ROD 3.39*** (t 4.36) in sample, but R2_OOS -3.40%* (negative out of sample)", True),
    (["MGC", "GC"], "GC", "Gold futures COMEX", "1984-01-05 to 2020-05-01, 9044 obs; hours 08:20-13:30",
     "[quote removed: 25 words]",
     "beta_ROD 1.09*** (t 2.95), R2_OOS 0.08%**", False),
    (["MHG", "HG"], "HG", "Copper high grade futures COMEX", "1989-12-05 to 2020-05-01, 7608 obs; hours 08:10-13:00",
     "[quote removed: 25 words]",
     "beta_ROD 0.52 (t 1.34) not significant, R2_OOS -0.25%", True),
    (["SIL", "SI"], "SV", "Silver futures COMEX", "1983-12-05 to 2020-05-01, 9064 obs; hours 08:25-13:25",
     "[quote removed: 25 words]",
     "beta_ROD 2.93*** (t 5.44), R2_OOS 1.01%***", False),
    (["MCL", "QM", "CL"], "CL", "Light crude oil futures NYMEX", "1987-01-06 to 2020-05-01, 8336 obs; hours 09:00-14:30",
     "[quote removed: 25 words]",
     "beta_ROD 0.67 (t 0.25) not significant, R2_OOS -1.04%", True),
    (["MNG", "QG", "NG"], "NG", "Natural gas futures NYMEX", "1993-01-06 to 2020-05-01, 6824 obs; hours 09:00-14:30",
     "[quote removed: 25 words]",
     "beta_ROD 3.02*** (t 6.15), R2_OOS 0.92%***", False),
    (["MZL", "ZL"], "BO", "Soybean oil futures", "1982-07-06 to 2020-05-01, 9458 obs; hours 08:30-13:20",
     "[quote removed: 25 words]",
     "beta_ROD 0.03 (t 0.08) not significant, R2_OOS -0.06%", True),
    (["MZC", "XC", "ZC"], "CN", "Corn futures", "1982-07-06 to 2020-05-01, 9462 obs; hours 08:30-13:20",
     "[quote removed: 25 words]",
     "beta_ROD 0.82** (t 2.09) in sample, R2_OOS -0.01% (no out-of-sample gain)", True),
    (["MZM", "ZM"], "SM", "Soybean meal futures", "1982-07-06 to 2020-05-01, 9458 obs; hours 08:30-13:20",
     "[quote removed: 25 words]",
     "beta_ROD 0.18 (t 0.42) not significant, R2_OOS -0.07%", True),
    (["MZS", "XK", "ZS"], "SY", "Soybean futures", "1982-07-06 to 2020-05-01, 9462 obs; hours 08:30-13:20",
     "[quote removed: 25 words]",
     "beta_ROD -0.05 (t -0.13) not significant, R2_OOS -0.07%; beta_ONFH negative -1.17** (t -2.17)", True),
    (["MZW", "XW", "ZW"], "WC", "Wheat futures CBOT", "1982-07-06 to 2020-05-01, 9462 obs; hours 08:30-13:20",
     "[quote removed: 25 words]",
     "beta_ROD 0.32 (t 0.67) not significant, R2_OOS -0.07%", True),
    (["M6A", "6A"], "AD", "Australian dollar futures", "1987-01-15 to 2020-04-13, 8139 obs; hours 07:20-14:00",
     "[quote removed: 30 words]",
     "beta_ROD 0.89*** (t 3.25), R2_OOS 0.17%*** (full sample; no per-product post-2000 split given)", False),
    (["M6E", "6E"], "EC", "Euro FX futures", "1999-01-06 to 2020-05-01, 5284 obs; hours 07:20-14:00",
     "[quote removed: 30 words]",
     "beta_ROD -0.04 (t -0.17) not significant, R2_OOS -0.07%", True),
]
for codes, sym, name, window, row, finding, neg in PROD:
    add(codes, "directional_study", finding, "underlying", window,
        f"Baltussen et al. (2021) JFE, Appendix B individual regression, Tick Data symbol {sym} = {name}. "
        f"Horizon 30 min (last half hour before the class close), signal from previous close. {HDR} "
        "[quote removed: 17 words]",
        row, negative=neg)

# ---- cash-index rows (Appendix C, Table C2 Panel B) ----
CASH = [
    (["MYM", "YM"], "DJ", "Dow Jones Industrial Average cash index", "1993-04-05 to 2020-05-01",
     "[quote removed: 30 words]",
     "beta_ROD 4.63*** (t 4.16), R2_OOS 1.69%***"),
    (["MNQ", "NQ"], "ND", "NASDAQ 100 cash index", "1997-01-06 to 2020-05-01",
     "[quote removed: 30 words]",
     "beta_ROD 6.69*** (t 8.96), R2_OOS 4.39%***"),
]
for codes, sym, name, window, row, finding in CASH:
    add(codes, "directional_study", finding + " (cash index, other venue)", "other_venue", window,
        f"[quote removed: 17 words]"
        "costs; cash indices are not tradable. No Russell 2000 cash index in Table C1.", row)

doc = {
    "family": "shared_baltussen",
    "worker": "EquityReader-OpusHigh",
    "codes": sorted({c for it in items for c in it["codes"] if c != "all"}),
    "started_pdt": "2026-10-28 22:48",
    "finished_pdt": None,
    "websearch_calls": 0,
    "fulltext_reads_t6": 1,
    "notices": [],
    "citation": [quote removed: 21 words] doi 10.1016/j.jfineco.2021.04.029"),
    "citation_note": ("[quote removed: 16 words]"
                      "the authors Baltussen, Da, Lammers and Martens (file l.27-28, l.55). Same paper, title and DOI."),
    "study_summary": {
        "horizons": "30 min target (last half hour before the close); predictors r_ONFH (prev close to open+30), "
                    "r_M, r_SLH, r_ROD (prev close to close-30)",
        "sample": "[quote removed: 19 words]",
        "in_or_out_of_sample": "in-sample regressions plus recursive expanding-window OOS R2 (min 500 obs, "
                               "Clark-West test); subsamples 1974-1999 and 2000-2020",
        "net_of_costs": "no (Section 3.5: 'we do not consider transaction costs'); one sentence claims a positive "
                        "net Sharpe for S&P 500 futures at one tick",
        "venue": "peer-reviewed journal (JFE)",
        "not_in_sample": ["bitcoin", "ether", "micro contracts", "E-mini Dow/Nasdaq/Russell micros (M2K, MYM, MNQ)",
                          "yield futures (2YY 5YY 10Y 30Y)", "mini grains (XC XK XW)"],
    },
    "items": items,
    "searched_not_found": [
        {"codes": ["MET", "ETH", "MBT", "BTC"], "topic": "T6",
         "queries": ["grep -i 'bitcoin|crypto|ether' in the saved full text"],
         "note": "No cryptocurrency futures in the sample (Tables 1, A1-A4); no crypto rows exist."},
    ],
    "per_code": {},
    "gaps": ["Per-product post-2000 splits are not given (only pooled class splits in Table 5).",
             "No cost-adjusted results table; only the one-sentence S&P 500 claim."],
}
with open(OUT, "w") as f:
    json.dump(doc, f, indent=1, ensure_ascii=False)
print(OUT, len(items), "items")
print(subprocess.run(["sha256sum", SRC], capture_output=True, text=True).stdout.split()[0] == SOURCE["sha256"])
