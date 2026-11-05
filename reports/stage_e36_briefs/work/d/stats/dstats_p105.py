"""[quote removed: 16 words]"""
from __future__ import annotations

import statistics
from typing import Callable

import numpy as np

import dstats_io as IO
import dstats_lib as L

BOOT_B, BOOT_SEED_BASE = 10_000, 20260923      # NULL_CRITERIA_E section 3
NO_STATEMENT = "no statement"


# ---------------------------------------------------------------- (e) minimum detectable edge
def _q(vals: list, keys: tuple = (0.0, 0.25, 0.5)) -> dict:
    return L.quantiles(vals, keys) if vals else {}


def mde_block(per: dict, p7: dict) -> dict:
    """[quote removed: 20 words]"""
    sr80 = {"test": p7["sr80_test"], "discovery": p7["sr80_disc"]}
    formula = {"fh_caps": [], "h30_rows": []}
    for h, cap in L.FH_GRID_CAPS.items():
        formula["fh_caps"].append({"h": h, "sigma_h": L.SIGMA_H[h], "n_per_date": cap,
                                   "e80_test": L.e80_formula(sr80["test"], L.SIGMA_H[h], cap),
                                   "e80_discovery": L.e80_formula(sr80["discovery"], L.SIGMA_H[h], cap)})
    for n in (1, 2, 4):
        formula["h30_rows"].append({"h": 30, "sigma_h": L.SIGMA_H[30], "n_per_date": n,
                                    "e80_test": L.e80_formula(sr80["test"], L.SIGMA_H[30], n),
                                    "e80_discovery": L.e80_formula(sr80["discovery"], L.SIGMA_H[30], n)})
    measured = {}
    for lab in L.LABEL_KEY:
        cids = [c for c in per if per[c]["label"] == lab]
        traded = [c for c in cids if per[c]["trade_count"] > 0]
        g1 = [c for c in traded if per[c]["gates"]["G1"]]
        row = {"h": L.LABEL_KEY[lab][0], "n_configs": len(cids), "n_with_trades": len(traded), "n_g1": len(g1),
               "formula_applies": lab.startswith("F")}
        for name, sr in sr80.items():
            e = {c: L.e80_measured(sr, per[c]["moments"]["sd"], per[c]["trades_per_date"]) for c in traded}
            row[name] = {"with_trades": _q(list(e.values())),
                         "g1": ({"min": min(e[c] for c in g1), "median": statistics.median(e[c] for c in g1)}
                                if g1 else None),
                         "n_mean_net_at_or_above": sum(1 for c in traded if per[c]["mean_net_per_trade"] >= e[c])}
        row["trades_per_date_with_trades"] = _q([per[c]["trades_per_date"] for c in traded], (0.0, 0.5, 1.0))
        measured[lab] = row
    return {"sr80_test": sr80["test"], "sr80_discovery": sr80["discovery"], "formula": formula, "measured": measured,
            "source": "SR80 from reports/stage_e36_briefs/work/c1/p7_2_at_N.json; sigma_h and caps from protocol 0.5",
            "note": ("The formula assumes independent trades with sigma_h and does not apply to TB labels (P7.2). "
                     "[quote removed: 19 words]")}


# ---------------------------------------------------------------- per-set results
def set_rows(per: dict, rank_key: Callable) -> dict:
    out = {}
    for st, name in L.SET_NAME.items():
        cids = [c for c in per if per[c]["set"] == st]
        traded = [c for c in cids if per[c]["trade_count"] > 0]
        best = min(traded, key=lambda c: rank_key(c, per[c]["sharpe"], per[c]["trade_count"])) if traded else None
        out[name] = {"set": st, "n_configs": len(cids), "n_with_trades": len(traded),
                     "n_never_trade": len(cids) - len(traded), "n_G1": sum(per[c]["gates"]["G1"] for c in cids),
                     "n_G2": sum(per[c]["gates"]["G2"] for c in cids),
                     "n_sharpe_gt_0": sum(per[c]["sharpe"] > 0 for c in cids), "best_with_trades": best,
                     "best_sharpe": per[best]["sharpe"] if best else None,
                     "best_t": per[best]["t"] if best else None,
                     "best_trade_count": per[best]["trade_count"] if best else None,
                     "best_mean_net": per[best]["mean_net_per_trade"] if best else None,
                     "median_sharpe_with_trades": statistics.median(per[c]["sharpe"] for c in traded) if traded else None}
    return out


# ---------------------------------------------------------------- (f) LT11
def lt11_block(sets: dict) -> dict:
    files = IO.load_lt11()
    a, b = files["A"], files["B"]
    fields = ("oof_dates", "rows", "violations", "flag0_rows", "flag0_dates", "shares")
    agree = {k: a[k] == b[k] for k in fields}
    fams = {}
    for fam, st_name in (("F09c", "S_crush"), ("F09p", "S_prop")):
        causes = a["flag0_rows"][fam]
        named = causes["l13_null"] + causes["multi_id_window"] + causes["stale"]
        fams[fam] = {"A": a["shares"][fam], "B": b["shares"][fam], "flag0_dates": a["flag0_dates"][fam],
                     "flag0_rows_by_first_cause": causes, "rows_flag0_total": sum(causes.values()),
                     "share_rows_named_causes": named / a["rows"], "share_rows_other": causes["other"] / a["rows"],
                     "own_set": st_name, "own_set_results": sets[st_name], "pooled_set_results": sets["S_pool"]}
    return {"oof_dates": a["oof_dates"], "rows": a["rows"], "violations": {"A": a["violations"], "B": b["violations"]},
            "agree_fields": agree, "agree_all": all(agree.values()), "families": fams,
            "source": {"A": IO.rel(IO.LT11_FILES["A"]), "B": IO.rel(IO.LT11_FILES["B"])},
            "cause_note": ("First cause per lt11_fronts36.py: l13_null (segment start or too few fit dates), "
                           "[quote removed: 16 words]"
                           "[quote removed: 19 words]")}


# ---------------------------------------------------------------- (g) NULL_CRITERIA_E
QUOTES = {
    "per_cluster": ("1", "The statement is made per cluster, never for"),
    "window": ("1", "tested on the pre-registered confirmation windows (trade dates S_X to 2024-02-29 for each exposure X"),
    "members": ("1", "Members and their definitions: {reports/stage_e1_confirmation_list_K#.md, sha256}"),
    "engine": ("1", "the members executed through the engine with market orders at the per-product modelled retail cost"),
    "any_inconclusive": ("1", "A cluster with any inconclusive member gets no statement"),
    "eps": ("2", "Operative eps_X = min(eps_X^tr, eps_X^funnel), fixed in the hashed confirmation list"),
    "null_test": ("3", "[quote removed: 19 words]"
                       "power Phi(eps_X / SE_boot - 1.645) >= 0.80."),
    "ml_route": ("3", "Rules found by the Stage E ML route are pre-registered and tested as ordinary members"),
    "zero_trips": ("6", "[quote removed: 17 words]"),
    "inactivity": ("6", "[quote removed: 18 words]"
                        'marked "null by inactivity"'),
    "out_of_scope": ("6", "signals needing order-book data; constructions not on the frozen lists"),
}
FAMILY_HEADINGS = {"S_crush": "### F09c ", "S_prop": "### F09p ", "S_book": "### F10 "}
ENGINE_TOKENS = ("sim.engine", "from sim ", "import sim", "screening.runner", "sim.fill_model")


def criteria_text() -> str:
    """The file's text, blockquote prefixes removed, whitespace normalised, for a verbatim substring check."""
    lines = [ln[2:] if ln.startswith("> ") else ln for ln in IO.NULL_CRITERIA.read_text().splitlines()]
    return " ".join(" ".join(lines).split())


def family_names() -> dict:
    """Each set's P2 idea family, read from the protocol's own headings."""
    lines = IO.PROTOCOL.read_text().splitlines()
    i0 = lines.index("## P2. Idea families")
    out = {}
    for name, head in FAMILY_HEADINGS.items():
        out[name] = next(ln for ln in lines[i0:] if ln.startswith(head))[4:] + " (+ C)"
    out["S_pool"] = "pooled F09c, F09p, F10 (+ C)"
    return out


def bootstrap_reference(per: dict, real: dict, eps: float, resampled_means: Callable, summarize_means: Callable,
                        null_power: Callable) -> dict:
    """UCB95, SE_boot and null power of every traded configuration with the program's functions, at eps of the K6 ZL
    list. Reference only: no E.36 configuration is a member. Seed base + the P7.1 run-order position (1-based), since
    no hashed list gives these configurations an ordinal."""
    out = {}
    for pos, cid in enumerate(L.all_ids(), 1):
        if per[cid]["constant"]:
            continue
        x = np.asarray(real[cid]["x"], dtype=float)
        b = summarize_means(x, resampled_means(x, BOOT_B, BOOT_SEED_BASE + pos))
        out[cid] = {"theta_hat": b.theta_hat, "ucb95": b.ucb95, "se_boot": b.se_boot,
                    "power_at_eps": null_power(b.se_boot, eps)}
    return out


def _pipeline_uses_engine() -> dict:
    """Engine or runner imports in the pipeline's own modules (W/pipeline/*.py, tests excluded)."""
    hits = {}
    for path in sorted((IO.WORK / "pipeline").glob("*.py")):
        text = path.read_text()
        hits[path.name] = [t for t in ENGINE_TOKENS if t in text]
    return hits


def families_block(per: dict, sets: dict, sel: dict, dates: list, boot: dict) -> dict:
    """Each criterion quoted verbatim and checked by script; the per-family outcome."""
    text = criteria_text()
    k6 = IO.k6_zl()
    eps_values = sorted({m["eps_ticks"] for m in k6["zl_members"]})
    if len(eps_values) != 1:
        raise SystemExit(f"REFUSE: K6 ZL members carry several eps values {eps_values}")
    eps = eps_values[0]
    members_hit = sorted(set(per) & set(k6["all_member_names"]))
    protocol = IO.PROTOCOL.read_text()
    book_columns = {"C.3": "C.3 min(s_ZL(t), 5) ticks" in protocol, "C.4": "log(1 + qb_1 + qa_1) of ZL" in protocol,
                    "F10": "### F10 ZL order flow and book state on MBP-1" in protocol}
    engine_hits = _pipeline_uses_engine()
    checks = {
        "per_cluster": {"result": "not met", "detail": (
            f"E.36's sets {list(L.SET_NAME.values())} are not clusters; ZL sits in cluster {k6['cluster']} with "
            f"{k6['n_members']} members, of which {len(k6['zl_members'])} are on ZL")},
        "window": {"result": "not met" if dates[0] > k6["zl_window"][0] else "met", "detail": (
            f"K6 ZL window {k6['zl_window'][0]}..{k6['zl_window'][1]}; the E.36 OOF series runs {dates[0]}..{dates[-1]} "
            "and is a discovery search, not a confirmation read")},
        "members": {"result": "not met" if not members_hit else "met", "detail": (
            f"{len(members_hit)} of the 200 E.36 ids are K6 members; ZL members are "
            f"{[m['member'] for m in k6['zl_members']]}")},
        "engine": {"result": "not met" if not any(engine_hits.values()) else "check by hand", "detail": (
            f"{len(engine_hits)} modules of W/pipeline scanned for {list(ENGINE_TOKENS)}: "
            f"[quote removed: 17 words]"
            "book-touch fills (INTERFACE36 3.2)")},
        "any_inconclusive": {"result": "not met", "detail": {
            k: f"{v['n_never_trade']} configurations with zero trades" for k, v in sets.items()}},
        "eps": {"result": "reference", "detail": (
            f"K6 list: eps {eps} ZL ticks per contract per day, USD "
            f"{sorted({m['eps_usd_per_day_at_q'] for m in k6['zl_members']})} a day at the list's size")},
        "null_test": {"result": "not applicable (no member)", "detail": (
            "[quote removed: 16 words]")},
        "ml_route": {"result": "not met", "detail": (
            f"[quote removed: 16 words]")},
        "zero_trips": {"result": "reference", "detail": {
            k: f"{v['n_never_trade']} zero-trade configurations would be inconclusive" for k, v in sets.items()}},
        "inactivity": {"result": "reference", "detail": {
            name: sum(1 for c in per if per[c]["set_name"] == name and 0 < per[c]["trade_count"] < 30)
            for name in L.SET_NAME.values()}},
        "out_of_scope": {"result": "not met" if all(book_columns.values()) else "check by hand", "detail": (
            f"[quote removed: 18 words]"
            "F10 on MBP-1")},
    }
    quotes = [{"key": k, "section": s, "text": q, "found_verbatim": " ".join(q.split()) in text, **checks[k]}
              for k, (s, q) in QUOTES.items()]
    if not all(q["found_verbatim"] for q in quotes):
        raise SystemExit("REFUSE: a quoted criterion is not verbatim in the file: "
                         + str([q["key"] for q in quotes if not q["found_verbatim"]]))
    names = family_names()
    fam_rows = {}
    for name, row in sets.items():
        b = {c: v for c, v in boot.items() if per[c]["set_name"] == name}
        fam_rows[name] = {
            "idea_family": names[name], **row,
            "reference_boot": {"n": len(b), "n_ucb95_below_eps": sum(v["ucb95"] < eps for v in b.values()),
                               "n_power_at_least_0.80": sum(v["power_at_eps"] >= 0.80 for v in b.values()),
                               "max_ucb95": max(v["ucb95"] for v in b.values()),
                               "min_power": min(v["power_at_eps"] for v in b.values())},
            "statement": NO_STATEMENT}
    return {"criteria_file": IO.rel(IO.NULL_CRITERIA), "criteria_sha256": IO.sha256(IO.NULL_CRITERIA),
            "quotes": quotes, "k6": {k: v for k, v in k6.items() if k != "all_member_names"},
            "any_e36_config_is_member": bool(members_hit), "eps_ticks": eps,
            "boot_reference_method": (
                f"screening.stage_e_verdict resampled_means, summarize_means and null_power on X_D, B {BOOT_B}, seed "
                f"{BOOT_SEED_BASE} + the configuration's 1-based P7.1 run-order position (no hashed list gives an "
                "ordinal), eps of the K6 ZL list. Reference only."),
            "families": fam_rows}
