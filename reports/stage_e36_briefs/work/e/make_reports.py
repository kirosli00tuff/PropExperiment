"""Stage E.36: compose reports/stage_e36_selection.md and reports/stage_e36_null_report.md.
Tables come from W/d/D_stats.md, W/d/selection_table_200.md, W/d/VECM_report.md and W/e/rule_counts.json, located by
heading, so a D5 fix made there flows through on a re-run. The prose is the lead's. Lead script, session 14."""
import hashlib, json, re
from pathlib import Path
W = Path("reports/stage_e36_briefs/work")
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
ds_path, sel_path, vecm_path, rc_path = W/"d/D_stats.md", W/"d/selection_table_200.md", W/"d/VECM_report.md", W/"e/rule_counts.json"
ds = ds_path.read_text().splitlines()
J = json.loads((W/"d/D_stats.json").read_text())
P8 = json.loads((W/"select/P8_select36.json").read_text())
RC = json.loads(rc_path.read_text())

def part(lines, start, stop=None, keep_heading=False, demote=0):
    """[quote removed: 19 words]"""
    i = next(k for k, x in enumerate(lines) if x.strip() == start)
    lev = len(start) - len(start.lstrip("#"))
    out = []
    for x in lines[i + 1:]:
        if stop is not None and x.strip() == stop:
            break
        if stop is None and x.startswith("#") and len(x) - len(x.lstrip("#")) <= lev:
            break
        out.append("#" * demote + x if x.startswith("#") else x)
    if keep_heading:
        out.insert(0, start)
    return "\n".join(out).strip()

# prose numbers, asserted against the sources so that the text cannot drift from the tables
t = J["thresholds"]; f = J["funnel"]; d = J["real_distribution"]; m = J["multiple_comparisons"]; pb = J["pbo"]
assert t["n"] == 1038 and round(t["sr0_disc"], 4) == 0.1158 and round(t["g3"], 4) == 0.1746 and round(t["binding"], 4) == 0.2028
assert f["alone"]["G1"] == 78 and f["alone"]["G2"] == 6 and f["alone"]["G3"] == 0 and f["alone"]["G4"] == 0 and f["alone"]["G5"] == 0
assert f["in_order"]["G1"] == 78 and f["in_order"]["G1..G2"] == 0
assert P8["tier_a"] == [] and P8["best_config"] == "E36-CT15G2200" and round(P8["best_sharpe"], 4) == 0.0516 and P8["n_trials"] == 1038
assert round(d["real_max"], 4) == 0.0516 and round(d["null_max_of_400"], 4) == 0.0682 and d["n_above_zero"] == 10
assert d["seed_maxima_at_or_above_real_max"] == 4 and d["seed_maxima_n"] == 20 and d["n_above_null_max_of_400"] == 0
assert m["bh_q010_rejections"] == 0 and m["holm_a005_rejections"] == 0 and round(m["min_p"], 4) == 0.0728
assert round(pb["pbo"], 4) == 0.5286 and J["counts"]["n_never_trade"] == 15
g1 = J["counts"]["g1_passers"]; g2 = J["counts"]["g2_passers"]; best = J["top10"]["E36-CT15G2200"]
assert round(g1["max_mean_net"], 3) == -1.015 and g1["n"] == 78
assert min(x["trade_count"] for x in g2.values()) == 1 and max(x["trade_count"] for x in g2.values()) == 90 and len(g2) == 6
assert round(best["t"], 3) == 1.455 and best["trade_count"] == 4
_m = J["mde"]["measured"]
assert min(_m[k]["discovery"]["g1"]["min"] for k in _m if _m[k]["n_g1"]) == _m["T30"]["discovery"]["g1"]["min"] and round(_m["T30"]["discovery"]["g1"]["min"], 2) == 2.77
assert min(_m[k]["test"]["g1"]["min"] for k in _m if _m[k]["n_g1"]) == _m["T30"]["test"]["g1"]["min"] and round(_m["T30"]["test"]["g1"]["min"], 2) == 2.33
_dc = json.loads((W/"e/date_coverage.json").read_text())
assert len(_dc["zero_dates"]) == 131 and len(_dc["tot"]) == 796
R = RC["per"]
for k in R:
    assert R[k]["grid"] - R[k]["rows_kept"] == sum(R[k]["first_rule"].values()), k
assert RC["per"]["F15"]["first_rule"]["r5_limit"] == 35900 and RC["whole_counts"]["F15"] == 81 and RC["band_note"]["of_them_whole_date"] == 74
assert RC["limit_changes_same_front"] == 155 and RC["limit_changes_same_front_weekday"] == {"0": 133, "1": 22}

sources = [ds_path, W/"d/D_stats.json", sel_path, vecm_path, W/"select/P8_select36.json", W/"c1/p7_2_at_N.json", rc_path, W/"d/D4_verify.md"]
src_table = "| file | sha256 |\n|---|---|\n" + "\n".join(f"| {p} | {sha(p)} |" for p in sources)
HEAD = ("W = reports/stage_e36_briefs/work. Paths starting derived/e36 are under /mnt/large-storage/market_data/PropExperiment/. "
        "[quote removed: 29 words]")

# ------------------------------------------------------------------ like for like ----
LF = json.loads((W/"e/null_like_for_like.json").read_text())
_f = lambda v: "-" if v is None else f"{v:.3f}"
_rows = ["[quote removed: 38 words]", "|---|---|---|---|---|---|---|---|---|"]
for x in LF["rows"]:
    _rows.append(f"[quote removed: 19 words]")
_S = LF["summary"]
_t30 = [x for x in LF["rows"] if x["label"] == "T30"]; _f15 = [x for x in LF["rows"] if x["label"] == "F15"]
assert _S["T30"]["real_above_null_mean"] == 9 and _S["T30"]["real_better_net"] == 9 and all(x["real_net_per_trade"] < 0 for x in _t30)
assert sum(x["real_sr"] < x["null_sr_mean"] for x in _f15) == 8 and sum(x["real_sr"] == x["null_sr_mean"] for x in _f15) == 1 and _S["F15"]["real_better_net"] == 4
assert sum(x["real_net_per_trade"] is not None for x in _f15) == 9
_gaps = [x["real_net_per_trade"] - x["null_net_per_trade"] for x in _t30 if x["real_net_per_trade"] > x["null_net_per_trade"]]
_gap_lo, _gap_hi = min(_gaps), max(_gaps)
assert len(_gaps) == 9
LFL = "\n".join(_rows) + f"""

Same statistic (moments() on X_D), same 796 dates, the 20 null seeds as run. Lead's check: W/e/null_like_for_like.py, W/e/null_like_for_like.json.

- **T30.** The real series lose less than their null at 9 of 10 grid points (mean SR_d {_S['T30']['real_mean_sr']:.4f} against {_S['T30']['null_mean_sr']:.4f}), and real net per trade is higher at the same 9. All 10 stay negative. At E36-LT30G2200 and E36-LT30G3200 no null seed reaches the real SR_d, and those two trade about half as often as their null.
- **F15.** The real series lose more at 8 of 10, 1 ties at no trades, and 1 loses less (mean SR_d {_S['F15']['real_mean_sr']:.4f} against {_S['F15']['null_mean_sr']:.4f}). Real net per trade is higher at 4 of the 9 that trade.
- **How to read the T30 gap.** Real net a trade is higher by {_gap_lo:.2f} to {_gap_hi:.2f} ticks at those 9 points. The null's mids, touch prices and labels are generated to match the data facts' rates, not the real market, so a difference in costs or fills could produce gaps of this size, and fewer trades also pull a cost-dominated SR_d toward 0. Direction information too small to cover costs could produce them too. The gap was not decomposed, so this report cannot say which. All 10 points stay negative, so it is no evidence of a net edge. Nothing here selects and no gate depends on it."""

# ------------------------------------------------------------------ rule table ----
rows = ["[quote removed: 43 words]", "|---|---|---|---|---|---|---|---|---|---|"]
for k, p in R.items():
    fr = p["first_rule"]
    rows.append(f"[quote removed: 21 words]")
rule_table = "\n".join(rows)
from datetime import date as _date
_wd = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri"}
_wc = {}
for _d in RC["whole_F15"]:
    _k = _date.fromisoformat(_d).weekday(); _wc[_k] = _wc.get(_k, 0) + 1
assert _wc == {1: 5, 2: 18, 3: 24, 4: 34}
_wk_line = ", ".join(f"{_wd[k]} {_wc[k]}" for k in sorted(_wc))
_yr_line = ", ".join(f"{k} {v}" for k, v in sorted(RC["whole_by_year"].items()))
ex = RC["excl_counts"]; ex_line = ", ".join(f"{k} {v}" for k, v in ex.items() if k != "excluded_dates")
bn = RC["band_note"]
assert ex["excluded_dates"] == 50
RULE5 = f"""P3.6's last line asks how many rows and minutes each rule removes. Each removed minute counts under its first failing rule, in the code's order. The other rules (r1_open, r2_close, r5_book_at_t, p37_mid_t, tb_m0, r5_locked_span) removed nothing. Source: derived/e36/labels/04a866e75225/<label>/_excl/<date>.json.

{rule_table}

P1.4 excludes {ex['excluded_dates']} of the 796 OOF dates, counted by reason ({ex_line}; a date counts under each of its reasons). That leaves 746 dates that can trade.

**Rule 5 removes a large share of the search.** It removes {R['F15']['first_rule']['r5_limit']:,} of {R['F15']['grid']:,} F15 minutes ({R['F15']['first_rule']['r5_limit']/R['F15']['grid']:.1%}), and every minute of {RC['whole_counts']['F15']} whole dates ({RC['whole_counts']['F60']} at F60). By year: {_yr_line}. With the 50 P1.4 dates, this is why every configuration's trades lie inside the same 665 dates, and why 131 of the 796 daily values are 0 in all 200.

- **The cause is the input, not the code.** Rule 5 reads HL and LL from the front's last definition record at or before 08:30 CT. Those fields do not move daily: they changed {RC['limit_changes_same_front']} times without a front change, {RC['limit_changes_same_front_weekday']['0']} on a Monday and {RC['limit_changes_same_front_weekday']['1']} on a Tuesday. None of the {RC['whole_counts']['F15']} is a Monday ({_wk_line}), so whole dates are lost more often as the week goes on. A 1-minute ZL close lies beyond a stored limit on {bn['dates_with_close_beyond_a_limit']} dates, {bn['of_them_whole_date']} of them among the {RC['whole_counts']['F15']}. A live limit would not allow that, so on those dates the stored band is stale: the rule measures distance to an old limit, not the day's. On the other {RC['whole_counts']['F15'] - bn['of_them_whole_date']} whole dates no close lies beyond a stored limit, and this report does not say whether those bands are stale.
- **This is the rule as written, and it was decided.** The same finding on ZM is reading E33:L21, and the user's decision V52 item 2 (docs/DECISIONS.md) reads: "price-limit rule 5 is kept for discovery as written." The protocol carries the rule to ZL at P3.6 rule 5. Coder-A and Coder-B both implement it literally, and their labels and _excl counts agree on all 796 dates (r5labfull, R-S11-6: 0 of 3,980 tables disagree). So this is no pipeline defect and no amendment was made. D5 reached the same ruling independently from the label store and the definitions (W/d/review_vecm/scan_dates.json).
- **What the protocol did not foresee.** Neither protocol v1.1 nor reports/stage_e34_data_facts.md records the stale limit fields for ZL. LabelCoder saw one such whole date among the 20 B3 dates (2022-10-21; STATE line 108), but the count over the 796 dates was first computed after the search, so the size of the effect played no part in any declared choice.
- **What it means for the result.** The search says nothing about those {RC['whole_counts']['F15']} dates: they are not traded, not trained on and enter the series as 0. Median absolute move within the session is {bn['median_abs_session_move_ticks_whole']:.0f} ticks on them against {bn['median_abs_session_move_ticks_other']:.0f} on the other 665, so they are not unusually large days within the session; they are days when price sat near or beyond a stored band. What they would have given was not measured.
- **Why the V52 question does not arise now.** V52 left open whether the test stage would use daily limits from another source. With Tier A empty there is no test stage.

Script and counts: W/e/rule_counts.py, W/e/rule_counts.json. Reports only; nothing here selects."""

# ------------------------------------------------------------------ selection report ----
sel = f"""# Stage E.36 selection report (protocol v1.1 P8, P6.3; prompt Part D)

Lead's report, composed by W/e/make_reports.py from the files listed in section 6. {HEAD}

**Result.** No configuration of the 200 passes the gates. Tier A is empty, so K1 applies: no test list, no finalists file, no purchase request. K2 applies to Tier A and was not run. Details and the stop: reports/stage_e36_null_report.md.

N 838 -> 1038 (r010-E36). 200 of 200 ran, none cut and none failed, on the 796 OOF dates 2020-12-30..2024-02-29. Selection ran once, by the frozen select36.py at N 1038. D4's independent re-simulation of all 200 agrees on every gate, rank, tier and the decision (W/d/D4_verify.md).

## 1. The gates and the funnel

G1 at least 1.0 trade per OOF date on average and a trade on at least 50% of dates. G2 mean net per trade >= 0.50 tick. G3 DSR at N 1038. G4 SR_d - se >= b_test. G5 stability (quarters, months, leave-one-month-out t >= 2.5, sigma_ZL terciles). Thresholds: SR0 {t['sr0_disc']:.4f}, G3 {t['g3']:.4f}, b_test {t['b_test']:.6f}, G4 = binding {t['binding']:.4f}.

{part(ds, '### 1.1 The funnel, as select36 wrote it and as recomputed')}

{part(ds, '### 1.2 Agreement of the recomputation with select36 and with the search output')}

## 2. Trades, net and DSR

{part(ds, '### 1.3 Mean net per trade, trade counts, DSR')}

## 3. Reports that are never gates

### BH and Holm

{part(ds, '### 1.4 BH and Holm (reports, never gates; P6, E.32 P8 line 744)')}

### Discovery PBO

{part(ds, '### 1.5 Discovery PBO (P6.3; screening.stage_e_verdict.pbo; a report, not a gate)')}

### G5's parts

{part(ds, "### 1.6 G5's parts and the largest month's share")}

### Tier A and Tier B

{part(ds, '### 1.7 Tier A and Tier B, as select36 wrote them')}

### Other counts

{part(ds, '## 4. Other counts')}

## 4. The distribution of the 200 daily Sharpes (D3)

{part(ds, "## 2. D3: the 200 real SR_d beside B5's null", stop='### 2.1 The null, verified from B5_proofs.md and the files')}

### The null, verified

{part(ds, '### 2.1 The null, verified from B5_proofs.md and the files')}

### Expected null maximum (a report, not a gate)

{part(ds, '### 2.2 Expected null maximum (a report, not a gate)')}

## 5. The selection table: all 200 in P8's total order

{chr(10).join(sel_path.read_text().splitlines()[4:])}

## 6. Sources

{src_table}

Figure: W/d/stats/fig/D3_sharpe_hist.png.
"""
Path("reports/stage_e36_selection.md").write_text(sel)

# ------------------------------------------------------------------ null report ----
vp = vecm_path.read_text().splitlines()
vecm_plain = part(vp, "## 1. What the numbers say")
null = f"""# Stage E.36 null report (protocol v1.1 P10.5; E.32 P10; prompt Part E, K1)

Lead's report, composed by W/e/make_reports.py from the files listed in section 12. {HEAD}

## 1. Result

**No configuration of the 200 passes the gates, and the top of the distribution does not separate from the synthetic null.** Tier A is empty, K1 applies, and per E.32b section 6 the directional program stops (section 11).

- **The search.** 200 of 200 configurations ran on the 796 OOF dates, none cut and none failed, at registered N 1038 (838 before).
- **The funnel.** 78 configurations pass G1 (activity) and 6 pass G2 (edge), and none passes both. Every G1 passer has a negative mean net; the best is -1.015 ticks a trade. The 6 G2 passers trade 1 to 90 times over 796 dates. None passes G3, G4 or G5.
- **The best series.** E36-CT15G2200 has daily Sharpe (SR_d) 0.0516 and t 1.455, on 4 trades. A record of 4 trades supports no estimate of an edge. SR0 at N 1038 is {t['sr0_disc']:.4f} and the binding threshold is {t['binding']:.4f}; no configuration reaches either.
- **Beside the null.** The real maximum is below the largest of the 400 synthetic series (0.0682). The best configuration of 20 in 4 of the 20 null seeds reached it. Those maxima are over 20 configurations, not 200, and the null grid is S_pool x {{F15, T30}} only. Below the top, the two differ at the grid points in both directions: real T30 series lose less than their null and real F15 series lose more. Section 4 shows it and why it is no evidence of a net edge.
- **Multiple comparisons.** BH at q = 0.10 rejects 0 of 200, smallest one-sided p 0.0728. Holm rejects 0. PBO is 0.5286, inside the band of about 0.13-0.83 the protocol quotes for a null search.

**What this does not show.** It does not show that ZL has no intraday edge. It shows that these 200 configurations, on these dates under these rules, show no edge of the size the gates need. Section 6 gives the sizes the search could not resolve, section 10 the dates it never looked at, and section 8 explains why no null statement is supportable for any family.

## 2. (a) The gate funnel

{part(ds, '### 1.1 The funnel, as select36 wrote it and as recomputed')}

G1 passers and G2 passers:

{part(ds, '### 1.3 Mean net per trade, trade counts, DSR')}

## 3. (b) The 10 best by SR_d, with every P6.2 statistic

{part(ds, '### (b) The 10 best by SR_d, with every P6.2 statistic', demote=0)}

## 4. (c) The 200 OOF daily Sharpes beside the synthetic null and SR0

{part(ds, "## 2. D3: the 200 real SR_d beside B5's null", stop='### 2.1 The null, verified from B5_proofs.md and the files')}

### Grid point by grid point: the null's own 20 configurations

{LFL}

### The null, verified

{part(ds, '### 2.1 The null, verified from B5_proofs.md and the files')}

### Expected null maximum (a report, not a gate)

{part(ds, '### 2.2 Expected null maximum (a report, not a gate)')}

## 5. (d) The discovery PBO, with BH and Holm

{part(ds, '### 1.5 Discovery PBO (P6.3; screening.stage_e_verdict.pbo; a report, not a gate)')}

{part(ds, '### 1.4 BH and Holm (reports, never gates; P6, E.32 P8 line 744)')}

## 6. (e) Minimum detectable net edge per trade at 80% power

{part(ds, '### (e) Minimum detectable net edge per trade at 80% power')}

**Reading.** Among the 78 configurations active enough to pass G1, the smallest measured e80 is 2.77 ticks a trade at discovery's SR80 and 2.33 at the test's (both T30). On a read of about this length, a true edge smaller than that would not reliably reach the threshold. The G1 passers' best mean net is -1.015 ticks, well short of it, but the search does not exclude an edge smaller than its e80.

## 7. (f) F09 flags invalid by construction (LT11)

{part(ds, '### (f) F09 flags by construction (LT11), beside the F09 sets')}

## 8. (g) Per family: results and the null statement

{part(ds, '### (g) Per family: results and the null statement')}

## 9. The VECM report (P6.5): the plain result

Protocol P6.5 runs this report "whether or not anything passes"; the prompt's D2 places it after the test list is hashed; prompt line 41 says the protocol wins. So it ran under K1, after P8's result was written and hashed. It selects nothing. P6.4's execution variants, the Topstep 50K simulation and P6.5's other diagnostics need a test list and did not run. Full report: W/d/VECM_report.md.

{vecm_plain}

## 10. Rows and minutes each rule removes, and the dates the search never traded

{RULE5}

## 11. What follows

**K1.** Tier A is empty. There is no test list, no finalists file and no purchase request. K2 applies to Tier A and was not run. Tier B (E36-CT15G2200, E36-PF15L010E) exists to supply the program verdict's variance and PBO on the test window, so it is moot.

**The directional program stops.** E.32b section 6 (reports/stage_e32b_recommendations.md:1014-1022) makes this the last registered build: "If it fails its discovery gate or its sealed test, the directional program stops." and "[quote removed: 39 words]" Protocol P10.2 repeats this. The ZL program failed its discovery gate.

**N.** N rises by 200 whatever the outcome: 838 -> 1038 (r010-E36). Every configuration stays in N.

## 12. Sources and limits

{src_table}

D5's adversarial review, by StatsReviewer on Fable: reports/stage_e36_briefs/review/StatsReview_d.md, 0 BLOCKING, 4 SHOULD FIX, 17 NOTE. D4 compared an earlier D_stats.json (8e617016); its own script, re-run on the final file (W/e/d4_recompare/), checks 12,990 items and finds the same two kinds of difference (g5.max_month tie labels, per-label trade stats population).

**The lead's disclosure (prompt scope line 301).** While looking for a report format at 05:08 MST, after the freeze, registration, C3 and P8, the lead opened E.33 result tables on ZM (reports/stage_e33c_briefs/work/D_stats.md lines 225-333 and reports/stage_e33_STATE.md lines 366-393). No pipeline, trial or selection choice could depend on them, and no number from them enters an E.36 figure.

**The StatsCoder's list of what was not done, and limits** (W/d/D_stats.md section 5):

{part(ds, '## 5. Not done, and limits')}

## 13. Closing

No candidate; the test window stays sealed; no test data purchase.
"""
Path("reports/stage_e36_null_report.md").write_text(null)
print("selection lines", sel.count("\n"), "null lines", null.count("\n"))
