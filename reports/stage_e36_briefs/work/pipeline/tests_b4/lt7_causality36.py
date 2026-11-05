"""E.36 B4 LT7 simulator causality (protocol v1.1 P4.1 "LT1-LT7: as E.32 P4.1 ... with 0.4's substitutions"; E.32
P4.1 LT7, lines 486-503). Written now, run by the lead once the proof run's seed-1 fold models and LT1's rebuilt rows
exist.

At each of the 200 LT1 decision times (D, i, t) (draws36, seed 20261027) and each of the 20 seed-1 null proof
configurations (S_pool x {F15, T30} x the 10 P7.1 grid points: E36-LF15<g>, E36-LT30<g>) with i in G_h(D):
- the fold model is the one whose OOF block holds D (search36.make_folds on the 796 OOF dates), read with
  search36.load_fold_model from <proofs-dir>/seed<s>/search/<cid>/fold<k>.model.json;
- production decision: entry_ok of the production label table at (D, i), and search36.decide on the EVs of
  search36.predict_proba of the PRODUCTION feature row; recomputed decision: entry_ok from lab36's entry rules on a book
  replayed from D's records truncated at ts_recv <= t, and decide on the row rebuilt from all streams truncated at t
  (LT1's rebuilt rows of pipeline A). Equal side or no trade, or a mismatch;
- entry fills, for the decided side and separately for both sides: production = lab36.entry_fill on D's book (records
  with ts_recv < 13:20:00 CT); recomputed = lab36.entry_fill on the book replayed from records truncated at the
  production fill time (t + L, or the fallback update; t's planned exit - 1 ns when not made); made, fill time,
  price and flags equal; the production fill time equals the label table's <side>_entry_ns on entry minutes.

RULES36 rule 4: reads only entry_ok and <side>_entry_ns of the label tables; fill prices enter only the equality
test; output is counts and mismatch locations. Every (draw, configuration) pair is counted once under REASONS.

Usage (repo root; nice 10):
  uv run python .../tests_b4/lt7_causality36.py --features DIR --labels DIR --lt1-rows PARQUET --out JSON \
      [--proofs-dir DIR] [--seed 1] [--draw work/LT1_draw.json] [--configs C1,C2]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
WORK = PIPE.parent
for _p in (str(HERE), str(PIPE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36 as g  # noqa: E402  (blocks any later `import databento`)
import lab36  # noqa: E402
import search36 as s  # noqa: E402

PROOFS_DIR = g.DERIVED / "proofs"
GRID = ("L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200")
CONFIGS = tuple(f"E36-L{lab}{gp}" for lab in ("F15", "T30") for gp in GRID)
REASONS = ("usable", "usable_on_excluded_date", "not_in_grid", "no_production_features", "no_lt1_rebuild",
           "no_label_row")
SIDES = ((lab36.LONG, "long"), (lab36.SHORT, "short"))


def label_of(cid: str) -> str:
    """E36-<set><label><grid>: the label is the 3 characters after the set letter."""
    if not cid.startswith("E36-") or len(cid) != 4 + 1 + 3 + 5:
        raise ValueError(f"not an E36 configuration id: {cid}")
    return cid[5:8]


@dataclass
class Sources:
    """Everything LT7 reads, as callables (the real ones wire guard36/data36/cal36; tests pass synthetic ones).
    day(D) -> (kept records in ts_recv order, front id, tick, lab36.DayInputs); prod_features(D) -> DataFrame
    indexed by i or None; lt1_row(draw) -> one-row DataFrame indexed by i or None; label_table(label, D) ->
    DataFrame indexed by i with entry_ok, long_entry_ns, short_entry_ns, or None; model(cid, k) -> fold model dict;
    fold(D) -> k."""

    day: Callable[[str], tuple[np.ndarray, int, int, Any]]
    prod_features: Callable[[str], pd.DataFrame | None]
    lt1_row: Callable[[int], pd.DataFrame | None]
    label_table: Callable[[str, str], pd.DataFrame | None]
    model: Callable[[str, int], dict]
    fold: Callable[[str], int]


def entry_ok_at(kept: np.ndarray, front: int, tick: int, day: Any, label: str, t: int) -> bool:
    """entry_ok recomputed from records truncated at ts_recv <= t: lab36's entry rules (P3.6 first paragraph,
    R-B3-D2) on that book; on an excluded date False (rule 4)."""
    if day.excluded:
        return False
    _kind, h = lab36.LABELS[label]
    hist_t = lab36.replay_mbp1(kept, front, tick, end_ns=t)
    return not any(lab36.entry_rule_fails(hist_t, day, h, t).values())


def fill_tuple(ef: Any) -> tuple:
    return (bool(ef.made), int(ef.fill_ns), int(ef.price), int(ef.flags))


def new_counts(configs: tuple[str, ...]) -> dict:
    return {"draws": 0, "checks": 0, "decision_equal": 0, "decision_mismatch": [], "decided_trades": 0,
            "fill_checks": 0, "fill_equal": 0, "fill_mismatch": [], "both_side_fill_checks": 0,
            "both_side_fill_equal": 0, "both_side_fill_mismatch": [], "fill_vs_table_checks": 0,
            "fill_vs_table_mismatch": [], "entry_ok_checks": 0, "entry_ok_equal": 0, "entry_ok_mismatch": [],
            "missing_inputs": [], "per_config": {c: dict.fromkeys(REASONS, 0) for c in configs}}


def ev_decision(model: dict, row: pd.DataFrame, i: int, ok: bool) -> int:
    cols = list(model["columns"])
    p = s.predict_proba(model, row.loc[[i], cols].to_numpy(dtype=np.float64))
    el, es = s.expected_values(p, np.asarray(model["mu_long"], dtype=np.float64),
                               np.asarray(model["mu_short"], dtype=np.float64))
    return s.decide(float(el[0]), float(es[0])) if ok else 0


def date_checks(d: str, items: list[dict], src: Sources, configs: tuple[str, ...]) -> dict:
    """LT7 on one date's draws. Counts and locations only."""
    cnt = new_counts(configs)
    pc = cnt["per_config"]
    labels = sorted({label_of(c) for c in configs})
    prod = src.prod_features(d)
    if prod is None:
        for x in items:
            cnt["missing_inputs"].append(f"{d} i={x['i']}: no production feature table")
            for cid in configs:
                pc[cid]["no_production_features"] += 1
        return cnt
    kept, front, tick, day = src.day(d)
    hist_full = lab36.replay_mbp1(kept, front, tick, end_ns=day.session_end_ns - 1)
    tables = {lab: src.label_table(lab, d) for lab in labels}
    for x in items:
        i, t = int(x["i"]), int(x["t_ns"])
        rebuilt = src.lt1_row(int(x["draw"]))
        if rebuilt is None:
            cnt["missing_inputs"].append(f"{d} i={i}: no LT1 rebuild")
            for cid in configs:
                pc[cid]["no_lt1_rebuild"] += 1
            continue
        cnt["draws"] += 1
        per_label: dict[str, tuple[bool, bool, dict[int, bool]]] = {}
        for lab in labels:
            kind, h = lab36.LABELS[lab]
            tab = tables[lab]
            if i > 277 - h or tab is None or i not in tab.index:
                continue
            ok_prod = bool(tab.loc[i, "entry_ok"])
            ok_tr = entry_ok_at(kept, front, tick, day, lab, t)
            cnt["entry_ok_checks"] += 1
            cnt["entry_ok_equal"] += int(ok_prod == ok_tr)
            if ok_prod != ok_tr:
                cnt["entry_ok_mismatch"].append(f"{d} i={i} {lab}")
            same_fill: dict[int, bool] = {}
            for side, name in SIDES:
                ef = lab36.entry_fill(hist_full, kind, h, t, side)
                cut = ef.fill_ns if ef.made else lab36.planned_exit_ns(kind, h, t) - 1
                rf = lab36.entry_fill(lab36.replay_mbp1(kept, front, tick, end_ns=cut), kind, h, t, side)
                same = fill_tuple(ef) == fill_tuple(rf)
                cnt["both_side_fill_checks"] += 1
                cnt["both_side_fill_equal"] += int(same)
                if not same:
                    cnt["both_side_fill_mismatch"].append(f"{d} i={i} {lab} {name}")
                if ok_prod:
                    cnt["fill_vs_table_checks"] += 1
                    if int(tab.loc[i, f"{name}_entry_ns"]) != (int(ef.fill_ns) if ef.made else -1):
                        cnt["fill_vs_table_mismatch"].append(f"{d} i={i} {lab} {name}")
                same_fill[side] = same
            per_label[lab] = (ok_prod, ok_tr, same_fill)
        for cid in configs:
            lab = label_of(cid)
            if i > 277 - lab36.LABELS[lab][1]:
                pc[cid]["not_in_grid"] += 1
                continue
            if lab not in per_label:
                pc[cid]["no_label_row"] += 1
                cnt["missing_inputs"].append(f"{d} i={i} {lab}: no production label row")
                continue
            pc[cid]["usable_on_excluded_date" if day.excluded else "usable"] += 1
            ok_prod, ok_tr, same_fill = per_label[lab]
            model = src.model(cid, src.fold(d))
            dec_prod = ev_decision(model, prod, i, ok_prod)
            dec_tr = ev_decision(model, rebuilt, i, ok_tr)
            cnt["checks"] += 1
            cnt["decision_equal"] += int(dec_prod == dec_tr)
            if dec_prod != dec_tr:
                cnt["decision_mismatch"].append(f"{cid} {d} i={i}")
            if dec_prod != 0:
                cnt["decided_trades"] += 1
                cnt["fill_checks"] += 1
                ok = same_fill[lab36.LONG if dec_prod > 0 else lab36.SHORT]
                cnt["fill_equal"] += int(ok)
                if not ok:
                    cnt["fill_mismatch"].append(f"{cid} {d} i={i}")
    return cnt


def merge(a: dict, b: dict) -> None:
    for k, v in b.items():
        if k == "per_config":
            for c, rs in v.items():
                for r, n in rs.items():
                    a[k][c][r] += n
        elif isinstance(v, list):
            a[k].extend(v)
        elif isinstance(v, int):
            a[k] += v


def run_lt7(draw: list[dict], src: Sources, configs: tuple[str, ...] = CONFIGS) -> dict:
    cnt = new_counts(configs)
    by_date: dict[str, list[dict]] = {}
    for x in draw:
        by_date.setdefault(x["date"], []).append(x)
    for d, items in sorted(by_date.items()):
        merge(cnt, date_checks(d, items, src, configs))
    for k in ("decision_mismatch", "fill_mismatch", "fill_vs_table_mismatch", "both_side_fill_mismatch",
              "entry_ok_mismatch", "missing_inputs"):
        cnt[k] = sorted(cnt[k])
    cnt["draws_total"] = len(draw)
    cnt["failures"] = sum(len(cnt[k]) for k in ("decision_mismatch", "fill_mismatch", "fill_vs_table_mismatch",
                                                 "both_side_fill_mismatch", "entry_ok_mismatch"))
    return cnt


# ---------------------------------------------------------------- real sources --
def model_path(pdir: Path, seed: int, cid: str, k: int) -> Path:
    return s.fold_paths(pdir / f"seed{seed}", cid, k)["model"]


def models_ready(pdir: Path, seed: int, configs: tuple[str, ...]) -> tuple[int, int]:
    have = sum(model_path(pdir, seed, c, k).exists() for c in configs for k in range(1, 7))
    return have, len(configs) * 6


def real_sources(features: Path, labels: Path, lt1_rows: Path, pdir: Path, seed: int) -> Sources:
    import cal36  # noqa: PLC0415
    import data36  # noqa: PLC0415

    oof = [x.isoformat() for x in cal36.oof_dates()]
    fold_map = {d: f.k for f in s.make_folds(oof) for d in f.eval_dates}
    rows = pd.read_parquet(g.check_path(lt1_rows))
    by_draw = {int(k): grp.drop(columns=["draw"]).set_index("i") for k, grp in rows.groupby("draw")}
    models: dict[tuple[str, int], dict] = {}

    def day(d: str):
        excl, _ = cal36.excluded(d)
        di = lab36.DayInputs(date=d, t0_ns=cal36.ct_ns(d, "08:35:00"), close_ns=cal36.ct_ns(d, "13:13:00"),
                             session_end_ns=cal36.ct_ns(d, "13:20:00"),
                             releases=tuple(int(r) for r in cal36.releases(d)), limits=cal36.limits(d),
                             tick=int(cal36.tick("ZL")), excluded=bool(excl), sigma_zl=None)
        kept, _ = data36.load_zl(d, cutoff_ns=di.session_end_ns - 1)
        return kept, int(cal36.zl_front(d)), int(cal36.tick("ZL")), di

    def prod_features(d: str):
        p = features / f"{d}.parquet"
        return pd.read_parquet(g.check_path(p)).set_index("i") if p.exists() else None

    def label_table(lab: str, d: str):
        p = labels / lab / f"{d}.parquet"
        if not p.exists():
            return None
        return pd.read_parquet(g.check_path(p), columns=["i", "entry_ok", "long_entry_ns",
                                                          "short_entry_ns"]).set_index("i")

    def model(cid: str, k: int) -> dict:
        if (cid, k) not in models:
            models[(cid, k)] = s.load_fold_model(g.check_path(model_path(pdir, seed, cid, k)))
        return models[(cid, k)]

    return Sources(day=day, prod_features=prod_features, lt1_row=lambda k: by_draw.get(k),
                   label_table=label_table, model=model, fold=lambda d: fold_map[d])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--features", required=True, help="pipeline A's production features <sha12> folder")
    ap.add_argument("--labels", required=True, help="pipeline A's production labels <sha12> folder (F15, T30)")
    ap.add_argument("--lt1-rows", required=True, help="LT1 rebuilt rows of pipeline A (draw, date, i, t_ns, 43)")
    ap.add_argument("--proofs-dir", default=str(PROOFS_DIR))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--draw", default=str(WORK / "LT1_draw.json"))
    ap.add_argument("--configs", default=None)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        os.nice(10)
    except OSError:
        pass
    t0 = time.time()
    configs = tuple(args.configs.split(",")) if args.configs else CONFIGS
    pdir = Path(args.proofs_dir)
    have, need = models_ready(pdir, args.seed, configs)
    if have < need:
        res: dict = {"status": "pending", "models_found": have, "models_needed": need}
    else:
        draw = json.loads(Path(args.draw).read_text())["times"]
        src = real_sources(Path(args.features), Path(args.labels), Path(args.lt1_rows), pdir, args.seed)
        res = run_lt7(draw, src, configs)
        res["status"] = "ran"
    res["seconds"] = round(time.time() - t0, 1)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in res.items() if k != "per_config"}),
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
