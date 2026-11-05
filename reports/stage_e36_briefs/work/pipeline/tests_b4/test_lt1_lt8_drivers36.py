"""LT1 and LT8 cross-run drivers on a stand-in builder (fake_builder36.py): a causal builder passes, a builder that
reads 30 s past t or the bar stamped t fails, and a non-bar column that reads bars fails LT8 run 2. The stand-in reads
one real ZS bar file through data36 (allowed input, features only); everything else is synthetic."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import fake_builder36 as fb  # noqa: E402
import lt1_truncation36 as lt1  # noqa: E402
import lt8_bars36 as lt8  # noqa: E402
import lt_patch36  # noqa: E402

D = "2023-03-15"
FAKE = str(HERE / "fake_builder36.py")
MIN = fb.MIN


def lt1_template(mode: str) -> str:
    return f"{sys.executable} {FAKE} --dates {{date}} --out {{out}} --cutoff-ns {{cutoff_ns}} --mode {mode}"


def lt8_template(mode: str) -> str:
    return f"{FAKE} --dates {{date}} --out {{out}} --mode {mode}"


@pytest.fixture(scope="module")
def draws() -> list[dict]:
    """Two grid minutes whose ZS closes differ between the bars stamped t - 2, t - 1 and t (so deleting a bar is
    visible), picked from the bar file itself."""
    import data36

    bars = data36.load_bars_raw("ZS", D)
    close = dict(zip(bars["ts_event"].astype(np.int64).tolist(), bars["close"].tolist()))
    t0 = fb.t0_of(D)
    picks = []
    for i in range(5, 250):
        t = t0 + i * MIN
        c2, c1, c0 = close.get(t - 2 * MIN), close.get(t - MIN), close.get(t)
        if None not in (c2, c1, c0) and c2 != c1 and c1 != c0:
            picks.append(i)
        if len(picks) == 2:
            break
    assert len(picks) == 2
    return [{"draw": k, "date": D, "i": i, "t_ns": t0 + i * MIN} for k, i in enumerate(picks)]


@pytest.fixture(scope="module")
def prod(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    out = {}
    for mode in ("causal", "leak", "nonbar_dep"):
        p = tmp_path_factory.mktemp(f"prod_{mode}")
        assert fb.main(["--dates", D, "--out", str(p), "--mode", mode]) == 0
        out[mode] = p
    return out


@pytest.fixture(autouse=True)
def _no_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lt1.lc, "READ_GUARD", lambda p: Path(p))


def test_lt1_causal_passes_and_leak_fails(tmp_path: Path, draws: list[dict], prod: dict[str, Path]) -> None:
    impls = {"A": (lt1_template("causal"), prod["causal"]), "B": (lt1_template("leak"), prod["leak"])}
    summ = lt1.run_lt1(draws, impls, tmp_path)
    a, b = summ["impls"]["A"], summ["impls"]["B"]
    assert a["status"] == {"pass": 2} and not a["columns_outside_g7"] and a["rows_after_t_draws"] == 2
    assert b["status"] == {"fail": 2} and b["columns_outside_g7"] == {"F10_1": 2, "L1_1": 2}  # both leaks
    rows = __import__("pandas").read_parquet(tmp_path / "A_rows.parquet")
    assert len(rows) == 2 and list(rows.columns[:4]) == ["draw", "date", "i", "t_ns"]
    again = lt1.run_lt1(draws, impls, tmp_path)  # resumable: results are read back, nothing rebuilt
    assert again["impls"]["A"]["status"] == {"pass": 2}


def test_lt1_build_failure_is_reported(tmp_path: Path, draws: list[dict], prod: dict[str, Path]) -> None:
    summ = lt1.run_lt1(draws[:1], {"A": (f"{sys.executable} -c 'raise SystemExit(3)'", prod["causal"])}, tmp_path)
    assert summ["impls"]["A"]["status"] == {"build_failed": 1}


def test_lt8_recompute_judges_runs(tmp_path: Path, draws: list[dict], prod: dict[str, Path]) -> None:
    impls = {"A": (lt8_template("causal"), prod["causal"])}
    s = lt8.run_recompute(draws, impls, tmp_path / "c")["impls"]["A"]
    assert s["status"] == {"pass": 2} and s["run2_bar_columns_changed"] == {"L1_1": 2}
    r = json.loads((tmp_path / "c" / "A" / "000" / "result.json").read_text())
    assert r["run1"]["patch_calls"] >= 1 and r["run1"]["deleted"]["ZS"] > 0
    assert r["run2"]["deleted"]["ZS"] == r["run1"]["deleted"]["ZS"] + 1  # the rule-B bar
    leak = lt8.run_recompute(draws, {"A": (lt8_template("leak"), prod["leak"])}, tmp_path / "l")["impls"]["A"]
    assert leak["status"] == {"fail": 2}
    nb = lt8.run_recompute(draws, {"A": (lt8_template("nonbar_dep"), prod["nonbar_dep"])},
                           tmp_path / "n")["impls"]["A"]
    assert nb["status"] == {"fail": 2}
    r = json.loads((tmp_path / "n" / "A" / "001" / "result.json").read_text())
    assert not r["run1_mismatch"] and [m["column"] for m in r["run2_nonbar_mismatch"]] == ["F10_2"]


def test_lt8_not_exercised_when_bars_are_read_elsewhere(tmp_path: Path, draws: list[dict],
                                                        prod: dict[str, Path]) -> None:
    script = tmp_path / "no_bars.py"
    script.write_text("import sys\nsys.exit(0)\n")
    s = lt8.run_recompute(draws[:1], {"A": (f"{script} {{date}} {{out}}", prod["causal"])}, tmp_path / "x")
    assert s["impls"]["A"]["status"] == {"run1_not_exercised": 1}


def test_patch_reaches_late_bindings(monkeypatch: pytest.MonkeyPatch) -> None:
    import data36

    dt = np.dtype([("ts_event", "<i8"), ("close", "<i8")])
    fake = lambda root, d, cutoff_ns=None: np.array([(1, 5), (2, 6), (3, 7)], dtype=dt)  # noqa: E731
    monkeypatch.setattr(data36, "load_bars_raw", fake)
    hits = {"calls": 0, "deleted": {}}
    lt_patch36.install(3, hits)
    from data36 import load_bars_raw  # a builder binding the name after the patch

    assert load_bars_raw("ZS", D)["ts_event"].tolist() == [1, 2]
    assert hits == {"calls": 1, "deleted": {"ZS": 1}}


def test_count_minutes_by_event_and_recv() -> None:
    t = np.array([10 * MIN, 11 * MIN], dtype=np.int64)
    # bar for t = 10 min is [9 min, 10 min) by ts_event; last T at 9:59.5 arrives at 10:00.2 (after t)
    te = np.array([9 * MIN + 10 * 10**9, 10 * MIN - 5 * 10**8, 10 * MIN - 5 * 10**8, 10 * MIN + 30 * 10**9])
    tr = np.array([9 * MIN + 11 * 10**9, 10 * MIN - 10**8, 10 * MIN + 2 * 10**8, 10 * MIN + 31 * 10**9])
    c = lt8.count_minutes(te, tr, t)
    assert c["event_bar_minutes"] == 2 and c["event_last_after_t"] == 1  # the tie takes the largest ts_recv
    assert c["recv_bar_minutes"] == 2 and c["recv_last_after_t"] == 0
    assert lt8.count_minutes(np.array([]), np.array([]), t)["event_bar_minutes"] == 0
