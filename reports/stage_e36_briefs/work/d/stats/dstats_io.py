"""Stage E.36 Part D: input loading and integrity checks (read only).

Adapted from reports/stage_e33c_briefs/work/stats/dstats_io.py (sha256 in SOURCES.sha256); every path is E.36's.
Reads the search root (INTERFACE36 3.3), the feature store's _day files (sigma_zl), the null proof seeds, the selection
JSON written by the frozen select36.py, W/c1/p7_2_at_N.json and the LT11 files. Refuses on a protocol or selection hash
mismatch and on any date outside the discovery window (no test-window date, nothing dated 2024-03-01 or later).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[5]
DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
SEARCH = DERIVED / "search"
FEAT_SHA, LABEL_SHA = "bf1ff5ecb006", "04a866e75225"
FEAT_DAY = DERIVED / "features" / FEAT_SHA / "_day"
PROOFS = DERIVED / "proofs"
STATS_D = DERIVED / "stats_d"
WORK = REPO / "reports" / "stage_e36_briefs" / "work"
OUT = WORK / "d"
PROTOCOL = REPO / "reports" / "stage_e34_zl_protocol_v1.1.md"
PROTOCOL_SHA_FILE = REPO / "reports" / "stage_e36_zl_protocol_v1.1.sha256"
READINGS = REPO / "reports" / "stage_e36_protocol_readings.md"
READINGS_SHA_PREFIX = "3f80092a"
SELECT_JSON = WORK / "select" / "P8_select36.json"
SELECT_SHA_FILE = WORK / "select" / "P8_select36.json.sha256"
P7_JSON = WORK / "c1" / "p7_2_at_N.json"
B5_MD = WORK / "B5_proofs.md"
LT11_FILES = {"A": WORK / "b4_runs" / "LT11_A_r5.json", "B": WORK / "b4_runs" / "LT11_B_r5.json"}
NULL_CRITERIA = REPO / "docs" / "NULL_CRITERIA_E.md"
K6_LIST = REPO / "reports" / "stage_e22_k6_confirmation_list.json"
DISC_FIRST, DISC_LAST = "2020-12-01", "2024-02-29"
TEST_FIRST, TEST_LAST = "2017-05-01", "2020-11-30"
NULL_SEEDS = tuple(range(1, 21))


def rel(path: Path) -> str:
    """A path under the repo as repo-relative text; anything else as given."""
    try:
        return str(Path(path).relative_to(REPO))
    except ValueError:
        return str(path)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _first_hash_for(sha_file: Path, name: str) -> str:
    for ln in sha_file.read_text().splitlines():
        parts = ln.split()
        if len(parts) == 2 and parts[1].endswith(name):
            return parts[0]
    raise SystemExit(f"REFUSE: {name} is not listed in {sha_file}")


def check_hashes() -> dict:
    """The binding files, each against the sha256 the brief names; refuse on any difference."""
    p, want = sha256(PROTOCOL), _first_hash_for(PROTOCOL_SHA_FILE, PROTOCOL.name)
    if p != want:
        raise SystemExit(f"REFUSE: protocol sha256 {p} != {want}")
    s, want_s = sha256(SELECT_JSON), _first_hash_for(SELECT_SHA_FILE, SELECT_JSON.name)
    if s != want_s:
        raise SystemExit(f"REFUSE: selection JSON sha256 {s} != {want_s}")
    r = sha256(READINGS)
    if not r.startswith(READINGS_SHA_PREFIX):
        raise SystemExit(f"REFUSE: readings sha256 {r} does not start {READINGS_SHA_PREFIX}")
    return {"protocol_sha256": p, "select_json_sha256": s, "readings_sha256": r, "p7_json_sha256": sha256(P7_JSON),
            "b5_md_sha256": sha256(B5_MD), "null_criteria_sha256": sha256(NULL_CRITERIA),
            "k6_list_sha256": sha256(K6_LIST)}


def check_dates(dates: list) -> None:
    """[quote removed: 16 words]"""
    bad = [d for d in dates if not (DISC_FIRST <= d <= DISC_LAST) or (TEST_FIRST <= d <= TEST_LAST)]
    if bad:
        raise SystemExit(f"REFUSE: {len(bad)} dates outside the discovery window, first {bad[0]}")


def load_p7() -> dict:
    return json.loads(P7_JSON.read_text())


def load_selection() -> dict:
    """The fields D1 needs from the selection JSON (never printed whole)."""
    d = json.loads(SELECT_JSON.read_text())
    keep = ("config", "constant", "dates_with_trade", "defined", "dsr", "failed", "gates", "mean_net_per_trade",
            "passes_all", "se", "share_dates_with_trade", "sharpe", "sr_lower", "t", "total_net", "trade_count",
            "trades_per_date", "moments")
    configs = {}
    for c in d["configs"]:
        row = {k: c.get(k) for k in keep}
        g5 = c.get("g5") or {}
        row["g5"] = {k: g5.get(k) for k in ("a", "quarters_positive", "n_quarters", "quarter_means", "b", "total",
                                             "max_month_sum", "max_month_share", "c", "min_lomo_t",
                                             "lomo_undefined", "d", "tercile_means")}
        configs[c["config"]] = row
    tb = d["tier_b_detail"].get(d["tier_b_reading"], {})
    return {"n_trials": d["n_trials"], "b_test": d["b_test"], "t_disc": d["t_disc"], "funnel": d["funnel"],
            "ranking_all": d["ranking_all"], "ranking_pass": d["ranking_pass"], "tier_a": d["tier_a"],
            "tier_a_log": d["tier_a_log"], "tier_b": d["tier_b"], "tier_b_reading": d["tier_b_reading"],
            "tier_b_log": tb.get("log"), "tier_b_filled": tb.get("filled"), "best_config": d["best_config"],
            "best_sharpe": d["best_sharpe"], "pbo": d["reports"]["pbo"], "bh_q010": d["reports"]["bh_q010"],
            "bh_holm": d["reports"]["bh_holm"], "reference_thresholds": d["reports"]["reference_thresholds"],
            "configs": configs}


def load_config(base: Path) -> dict:
    """One configuration's stats.json, daily series and trade rows (INTERFACE36 3.3)."""
    if not (base / "DONE").exists():
        raise SystemExit(f"REFUSE: no DONE marker in {base}")
    stats = json.loads((base / "stats.json").read_text())
    daily = pd.read_parquet(base / "daily.parquet")
    trades = pd.read_parquet(base / "trades.parquet", columns=["date", "net"])
    dates = [str(v) for v in daily["date"]]
    tdates = [str(v) for v in trades["date"]]
    return {"stats": stats, "dates": dates, "x": daily["X_D"].to_numpy(dtype=np.float64).tolist(),
            "nt": daily["n_trades"].to_numpy(dtype=np.int64).tolist(),
            "trade_net": trades["net"].to_numpy(dtype=np.float64), "trade_dates": tdates,
            "daily_sha256": sha256(base / "daily.parquet"), "trades_sha256": sha256(base / "trades.parquet")}


def load_real(cids: list) -> tuple:
    configs, dates = {}, None
    for cid in cids:
        c = load_config(SEARCH / cid)
        if dates is None:
            dates = c["dates"]
        elif c["dates"] != dates:
            raise SystemExit(f"REFUSE: {cid} daily dates differ")
        configs[cid] = c
    check_dates(dates)
    for c in configs.values():
        check_dates(sorted(set(c["trade_dates"])))
    return dates, configs


def load_sigma(dates: list) -> list:
    out = []
    for d in dates:
        v = json.loads((FEAT_DAY / f"{d}.json").read_text()).get("sigma_zl")
        if v is None or not math.isfinite(float(v)) or float(v) <= 0:
            raise SystemExit(f"REFUSE: sigma_zl {v!r} on {d}")
        out.append(float(v))
    return out


def load_null(dates: list) -> dict:
    """The 20 null seeds x 20 configurations of B5 (derived/e36/proofs/seed<s>/search/<cid>/)."""
    out = {}
    for s in NULL_SEEDS:
        root = PROOFS / f"seed{s}"
        ids = [ln.strip() for ln in (root / "ids.txt").read_text().splitlines() if ln.strip()]
        if len(ids) != 20:
            raise SystemExit(f"REFUSE: seed {s} has {len(ids)} ids")
        seed = {}
        for cid in ids:
            c = load_config(root / "search" / cid)
            if c["dates"] != dates:
                raise SystemExit(f"REFUSE: null seed {s} {cid} dates differ from the real OOF dates")
            seed[cid] = c
        out[s] = seed
    return out


B5_ROW = re.compile(r"^\| (\d+) \| [^|]* \| failed fits: (\d+) \| (\S+) \| (-?\d+\.\d+) \|")
B5_SD = re.compile(r"(\d\.\d+) \(df-corrected (\d\.\d+)\) over (\d+)")


def b5_null() -> dict:
    """[quote removed: 17 words]"""
    rows, spreads, in_null = {}, [], False
    for ln in B5_MD.read_text().splitlines():
        if ln.startswith("## Null seeds"):
            in_null = True
        elif ln.startswith("## Planted seeds"):
            break
        elif in_null:
            m = B5_ROW.match(ln)
            if m:
                rows[int(m.group(1))] = (m.group(3), float(m.group(4)), int(m.group(2)))
            if ln.startswith("- SD of the null daily Sharpes"):
                spreads = [(float(a), float(b), int(n)) for a, b, n in B5_SD.findall(ln)]
    return {"rows": rows, "spreads": spreads}


def k6_zl() -> dict:
    """[quote removed: 18 words]"""
    d = json.loads(K6_LIST.read_text())
    zl = [{"member": t["member"], "eps_ticks": t["eps_ticks"], "eps_usd_per_day_at_q": t["eps_usd_per_day_at_q"]}
          for t in d["trials"] if t["vehicle"] == "ZL"]
    return {"path": rel(K6_LIST), "sha256": sha256(K6_LIST), "cluster": d["cluster"],
            "zl_window": d["confirmation_window"]["ZL"], "n_members": len(d["trials"]),
            "all_member_names": [t["member"] for t in d["trials"]], "zl_members": zl}


def load_lt11() -> dict:
    return {k: json.loads(p.read_text()) for k, p in LT11_FILES.items()}
