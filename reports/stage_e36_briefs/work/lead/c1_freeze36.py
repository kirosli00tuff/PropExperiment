"""E.36 C1: write the freeze file of the 200 registered configurations (protocol v1.1 P7.1).

Adapted from E.33's reports/stage_e33_briefs/work/lead/c1_freeze.py with the P0.4 substitutions. The freeze file holds,
per registry ID, the set, its features, the label, h, the model and its hyperparameters (P5 unchanged from E.32), the
pipeline sha256 and the protocol v1.1 sha256 (the prompt's C1 fields; the registry line carries none), and once for
the file the sha256 of reports/stage_e36_protocol_readings.md, the P1.5 rule-10 disclosure pointer and the hash lists.
Configurations are listed in the P7.1 run order (sets L, C, B, P; labels F15, F30, F60, T15, T30; the P5 grid order).
The registration itself is the separate trial_registry.register call, run by the lead.

Usage: uv run python reports/stage_e36_briefs/work/lead/c1_freeze36.py --pipeline-freeze <freeze list> [--out <file>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
PROTOCOL = REPO / "reports/stage_e34_zl_protocol_v1.1.md"
PROTOCOL_SHA = "4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c"
PROTOCOL_V10_SHA = "46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b"
READINGS = REPO / "reports/stage_e36_protocol_readings.md"
EXPOSURE = REPO / "reports/stage_e34_exposure.md"
OUT = REPO / "reports/stage_e36_c1_freeze.json"

C_IDS = [f"C_{k}" for k in range(1, 14)] + ["C_15"]  # C.14 does not exist (protocol P4 C)
FAMILY = {"L1": 8, "L2": 9, "F10": 12}  # F09c, F09p, F10
FEATS = {fam: [f"{fam}_{k}" for k in range(1, n + 1)] for fam, n in FAMILY.items()}
SETS = {  # P2, in the P7.1 run order: S_pool, S_crush, S_book, S_prop
    "L": C_IDS + FEATS["L1"] + FEATS["L2"] + FEATS["F10"],
    "C": C_IDS + FEATS["L1"],
    "B": C_IDS + FEATS["F10"],
    "P": C_IDS + FEATS["L2"],
}
SET_NAME = {"C": "S_crush", "P": "S_prop", "B": "S_book", "L": "S_pool"}
LABELS = {  # P3.1, P7.1 label codes in run order: type and horizon (minutes; the vertical barrier for TB)
    "F15": ("FH", 15), "F30": ("FH", 30), "F60": ("FH", 60), "T15": ("TB", 15), "T30": ("TB", 30),
}
LOGIT_COMMON = {"solver": "saga", "max_iter": 2000, "tol": 1e-4, "loss": "multinomial",
                "random_state": 20261027, "sample_weight": "P3.7 u_i", "standardise": "P4 G5",
                "intercept_penalised": False}
LGBM_COMMON = {"objective": "multiclass", "num_class": 3, "boosting": "gbdt", "learning_rate": 0.05,
               "num_iterations_max": 500, "early_stopping_rounds": 50,
               "early_stopping_metric": "weighted multi_logloss, inner validation block",
               "inner_validation": "latest 15% of the fold's training dates, rounded up",
               "feature_fraction": 0.8, "bagging_fraction": 0.8, "bagging_freq": 1, "lambda_l2": 1.0,
               "min_gain_to_split": 0, "max_bin": 255, "seed": 20261027, "deterministic": True,
               "force_row_wise": True, "monotone_constraints": None,
               "calibration": "multinomial LR C 1e4 lbfgs max_iter 1000 tol 1e-6 on 3 raw scores, inner block"}


def grid(h: int) -> list[tuple[str, str, dict]]:
    """P5 grids in the P7.1 order: 6 LOGIT then 4 LGBM points (unchanged from E.33)."""
    pts = []
    for code, c in (("L001", 0.01), ("L010", 0.1), ("L100", 1.0)):
        for suffix, rho in (("A", 0.0), ("E", 0.5)):
            pts.append((code + suffix, "LOGIT", {**LOGIT_COMMON, "C": c, "rho": rho}))
    for depth in (2, 3):
        for mult, tag in ((50, "050"), (200, "200")):
            pts.append((f"G{depth}{tag}", "LGBM", {**LGBM_COMMON, "max_depth": depth,
                                                    "num_leaves": 2 ** depth,
                                                    "min_data_in_leaf": mult * h}))
    return pts


def configurations(pipeline_sha: str) -> list[dict]:
    rows = []
    for set_id, feats in SETS.items():
        for label, (kind, h) in LABELS.items():
            for code, model, hp in grid(h):
                rows.append({"id": f"E36-{set_id}{label}{code}", "set": set_id, "set_name": SET_NAME[set_id],
                             "features": feats, "label": label, "label_type": kind, "h_min": h, "model": model,
                             "hyperparameters": hp, "pipeline_sha256": pipeline_sha,
                             "protocol_sha256": PROTOCOL_SHA})
    return rows


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline-freeze", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    if sha256(PROTOCOL) != PROTOCOL_SHA:
        raise SystemExit("protocol v1.1 sha256 differs from the hashed v1.1: refusing")
    rows = configurations(sha256(args.pipeline_freeze))
    ids = [r["id"] for r in rows]
    assert len(rows) == 200 and len(set(ids)) == 200
    assert {k: len(v) for k, v in SETS.items()} == {"L": 43, "C": 22, "B": 26, "P": 23}
    assert sum(r["model"] == "LOGIT" for r in rows) == 120 and sum(r["model"] == "LGBM" for r in rows) == 80
    assert all(sum(r["set"] == s for r in rows) == 50 for s in SETS)
    assert all(sum(r["label"] == lab for r in rows) == 40 for lab in LABELS)
    doc = {"stage": "E.36", "test": "E36",
           "protocol": str(PROTOCOL.relative_to(REPO)), "protocol_sha256": PROTOCOL_SHA,
           "protocol_hash_file": "reports/stage_e36_zl_protocol_v1.1.sha256",
           "protocol_v1.0_sha256": PROTOCOL_V10_SHA, "protocol_p10_4_list": "reports/stage_e34_zl_protocol.sha256",
           "pipeline_freeze": str(args.pipeline_freeze.resolve().relative_to(REPO)),
           "pipeline_sha256": sha256(args.pipeline_freeze),
           "protocol_readings": str(READINGS.relative_to(REPO)), "protocol_readings_sha256": sha256(READINGS),
           "exposure_disclosure": {"file": str(EXPOSURE.relative_to(REPO)), "sha256": sha256(EXPOSURE),
                                   "section": "1 (inventory of earlier reads of ZL data on the discovery dates)",
                                   "statement": "E.34 computed nothing on ZL: no feature value, label, return, "
                                                "markout or outcome (protocol header; P1.5 rule 10)."},
           "n_configurations": len(rows), "run_order": "sets L, C, B, P; labels F15, F30, F60, T15, T30; P5 grid",
           "configurations": rows}
    args.out.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"wrote {args.out} sha256 {sha256(args.out)}")
    print("first ids:", " ".join(ids[:3]), "... last:", ids[-1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
