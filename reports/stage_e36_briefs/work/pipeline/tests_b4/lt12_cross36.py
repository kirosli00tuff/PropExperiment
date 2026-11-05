"""E.36 B4 LT12 cross-run (protocol v1.1 P4.1 LT12; brief: "both implementations on the LT12 hand-built streams from
the coders' tests, against the hand values"). Every case (TestCoder's lt12_cases36 and the hand streams
of FeatureCoder's and FeatureCoder2's tests) runs through every adapter; each value must equal the hand value
(|a - b| <= 1e-12, or both invalid). An adapter maps (records, t) -> {"F10_7": value or None, "F10_9": value or None},
None meaning invalid at t (G3).

Adapters and the coders' case providers: lt12_adapters36.py (written once the lead declared both feature codes final).
The reference adapter (lt12_cases36.ref_adapter) checks the harness and the hand arithmetic.

Usage (repo root): uv run python .../tests_b4/lt12_cross36.py --out JSON [--adapters REF,A,B]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lt12_cases36 as lc12  # noqa: E402

Adapter = Callable[..., dict]


def _pending(name: str) -> Adapter:
    def adapter(rec, t, case=None):  # noqa: ANN001, ANN202
        raise NotImplementedError(f"adapter {name}: pending until the feature code is frozen")

    return adapter


ADAPTERS: dict[str, Adapter] = {"REF": lambda rec, t, case=None: lc12.ref_adapter(rec, t), "A": _pending("A"),
                                "B": _pending("B")}  # main() takes the real A and B from lt12_adapters36
CASE_PROVIDERS: dict[str, Callable[[], list]] = {"TestCoder": lc12.all_cases}  # FeatureCoder, FeatureCoder2: pending


def same(a: float | None, b: float | None) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return math.isfinite(a) and abs(a - b) <= 1e-12


def run_lt12(adapters: dict[str, Adapter], providers: dict[str, Callable[[], list]]) -> dict:
    res: dict = {"cases": 0, "checks": 0, "agree": 0, "mismatch": [], "errors": [], "per_adapter": {}}
    for prov, make in providers.items():
        for case in make():
            res["cases"] += 1
            for name, fn in adapters.items():
                pa = res["per_adapter"].setdefault(name, {"checks": 0, "agree": 0, "errors": 0})
                try:
                    got = fn(case.records, case.t, case)[case.feature]
                except Exception as exc:  # noqa: BLE001  counted and listed, never hidden
                    pa["errors"] += 1
                    res["errors"].append(f"{name} {prov}:{case.name}: {exc!r}")
                    continue
                res["checks"] += 1
                pa["checks"] += 1
                if same(got, case.expected):
                    res["agree"] += 1
                    pa["agree"] += 1
                else:
                    res["mismatch"].append({"adapter": name, "case": f"{prov}:{case.name}", "feature": case.feature,
                                            "hand": case.expected, "got": got})
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--adapters", default="REF,A,B")
    args = ap.parse_args(argv)
    import lt12_adapters36 as la  # noqa: PLC0415  (imports both feature codes)

    use = {k: la.ADAPTERS[k] for k in args.adapters.split(",") if k}
    res = run_lt12(use, la.PROVIDERS)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(f"LT12 cases {res['cases']} checks {res['checks']} agree {res['agree']} mismatch {len(res['mismatch'])} "
          f"errors {len(res['errors'])} per_adapter {res['per_adapter']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
