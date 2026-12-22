"""K03: the two noise-band files (NQ and MNQ), on bars built inside this file (no market data, no ledger).

The entry bar and side, the exit flags, the warm-up and the no-second-entry rule; for both files the SPEC
shape, the lint, the signals up to bar i unchanged when the bars after i are cut, and the two files differing
only in SPEC root and hypothesis_id. A third check: each S1 / K03 hypothesis file pins the strategy file
beside it.
"""

from __future__ import annotations

import hashlib
import runpy
import tomllib
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest

from pfb.engine.strategy import load_strategy

REPO = Path(__file__).resolve().parents[1]
STRATEGIES = REPO / "strategies"
NS_PER_MIN = 60_000_000_000
CST = 360  # UTC minus CT in winter, in minutes
DAY_BASE = 20_000  # first trade_day value; its UTC midnight in epoch days
Bars = dict[str, np.ndarray]
ROOTS = {"k03_mnq_noise": "MNQ", "k03_nq_noise": "NQ"}
ALL_STEMS = sorted(ROOTS)
PINNED = ("k03_mnq_noise", "k03_nq_noise", "s1_nq_noise_vwap")


class Module:
    """One strategy file executed with runpy; run(bars) calls generate at the SPEC defaults."""

    def __init__(self, stem: str) -> None:
        ns = runpy.run_path(str(STRATEGIES / f"{stem}.py"))
        self.spec = ns["SPEC"]
        self.params = {k: v["default"] for k, v in self.spec["params"].items()}
        self._generate = ns["generate"]

    def run(self, bars: Bars, **override: int) -> Bars:
        return self._generate(bars, {**self.params, **override})


# ------------------------------------------------------------------ bar builder ----
def build_bars(
    n_days: int,
    close_fn: Callable[[int, int], int],
    *,
    utc_offset: int = CST,
    drop: Callable[[int, int], bool] | None = None,
) -> Bars:
    """One 1-minute bar per session minute 0..1379 of each trade date (minus the dropped ones).

    close_fn(day, sm) is the close; the open is the previous bar's close (a date's first bar: its close).
    Session minute 0 is 17:00 CT, which is 23:00 UTC in winter (utc_offset 360) and 22:00 UTC in summer (300).
    """
    cols: dict[str, list[int]] = {k: [] for k in ("ts_event", "close", "open", "trade_day", "ct_minute")}
    sm0_utc = (1020 + utc_offset) % 1440
    for day in range(n_days):
        prev: int | None = None
        for sm in range(1380):
            close = close_fn(day, sm)
            if drop is None or not drop(day, sm):
                cols["ts_event"].append(((DAY_BASE + day) * 1440 + sm0_utc + sm) * NS_PER_MIN)
                cols["close"].append(close)
                cols["open"].append(close if prev is None else prev)
                cols["trade_day"].append(DAY_BASE + day)
                cols["ct_minute"].append((sm + 1020) % 1440)
            prev = close
    close_a = np.array(cols["close"], dtype=np.int64)
    return {
        "ts_event": np.array(cols["ts_event"], dtype=np.int64),
        "open": np.array(cols["open"], dtype=np.int64),
        "high": close_a + 1,
        "low": close_a - 1,
        "close": close_a,
        "volume": np.ones(len(close_a), dtype=np.int64),
        "trade_day": np.array(cols["trade_day"], dtype=np.int32),
        "ct_minute": np.array(cols["ct_minute"], dtype=np.int16),
    }


def day_start(bars: Bars, day: int) -> int:
    return int(np.flatnonzero(bars["trade_day"] == DAY_BASE + day)[0])


def day_slice(bars: Bars, day: int) -> slice:
    idx = np.flatnonzero(bars["trade_day"] == DAY_BASE + day)
    return slice(int(idx[0]), int(idx[-1]) + 1)

def entries(sig: Bars, key: str) -> list[int]:
    return np.flatnonzero(sig[key]).tolist()


def first_exit(bars: Bars, sig: Bars, day: int) -> int:
    return int(np.flatnonzero(sig["exit"][day_slice(bars, day)])[0])


# ------------------------------------------------------------------ noise band ----
HIST = 20  # history dates in the scenarios: they satisfy vol_days 20 and band_days 14
MARK_BARS = [959 + 30 * i for i in range(11)]  # decision bars of the marks 09:00 .. 14:00 (sm(T) - 1)
FORCE_BAR = 1317  # decision bar at 14:58
OPEN_PX = 10_000


def noise_close(overrides: dict[int, int], scenario_day: int) -> Callable[[int, int], int]:
    """History dates: 9500 up to 08:19, 10000 until the 08:30 bar (sm 930 opens at 10000), 10010 from 931 on,
    so every mark has |close - open| = 10 (m_t = 0.001) and the 15:00 close is 10010. The scenario date takes
    `overrides` {session minute: close} on top."""

    def fn(day: int, sm: int) -> int:
        if day == scenario_day and sm in overrides:
            return overrides[sm]
        if sm < 500:
            return 9_500
        return OPEN_PX if sm < 931 else 10_010

    return fn


def run_noise(overrides: dict[int, int], hist: int = HIST, **param: int) -> tuple[Bars, Bars]:
    bars = build_bars(hist + 1, noise_close(overrides, scenario_day=hist))
    return bars, Module("k03_mnq_noise").run(bars, **param)


def test_upper_band_edge_is_exact_and_the_first_mark_outside_is_the_long_entry() -> None:
    # UB = max(10000, 10010) x 1.001 = 10020.01: 10020 inside, 10021 outside. LB = 10000 x 0.999 = 9990:
    # 9990 is inside. Marks 09:00 (10020), 09:30 (9990): nothing; 10:00 (10021): long entry on bar 1019.
    bars, sig = run_noise({959: 10_020, 989: 9_990, 1019: 10_021, 1049: 10_030, 1079: 10_020})
    assert entries(sig, "entry_long") == [day_start(bars, HIST) + 1019]
    assert not sig["entry_short"].any()
    # exit flag from the first later mark back inside (11:00, bar 1079: 10020 <= UB), not from 10:30 (outside)
    assert first_exit(bars, sig, HIST) == 1079
    # V = |10010 - 10000| = 10: stop = max(4, 30) = 30 on every bar of the date
    assert set(sig["stop_ticks"][day_slice(bars, HIST)].tolist()) == {30}


def test_a_close_inside_both_bands_makes_no_entry() -> None:
    _, sig = run_noise({959: 10_020, 989: 9_990})
    assert not sig["entry_long"].any() and not sig["entry_short"].any()


def test_short_entry_below_the_lower_band_and_exit_back_at_the_band() -> None:
    bars, sig = run_noise({959: 9_989, 989: 9_990})
    assert entries(sig, "entry_short") == [day_start(bars, HIST) + 959]
    assert not sig["entry_long"].any()
    assert first_exit(bars, sig, HIST) == 989  # 09:30: close 9990 >= LB, back inside


def test_no_second_entry_and_an_exit_when_the_close_crosses_to_the_other_side() -> None:
    bars, sig = run_noise({959: 10_030, 989: 9_000})
    assert entries(sig, "entry_long") == [day_start(bars, HIST) + 959]
    assert not sig["entry_short"].any()
    assert first_exit(bars, sig, HIST) == 989  # 9000 <= UB: back inside on the entry side


def test_a_close_that_stays_outside_exits_only_from_the_14_58_decision_bar() -> None:
    bars, sig = run_noise({bar: 10_030 for bar in MARK_BARS})
    assert entries(sig, "entry_long") == [day_start(bars, HIST) + 959]
    assert first_exit(bars, sig, HIST) == FORCE_BAR
    assert sig["exit"][day_slice(bars, HIST)][FORCE_BAR:].all()


def test_open_is_the_morning_bar_not_the_evening_open() -> None:
    # with the evening at 9500 a bare ct_minute >= 510 rule would take 9500 as open_px and see no entry
    bars, sig = run_noise({959: 10_021})
    assert entries(sig, "entry_long") == [day_start(bars, HIST) + 959]


def test_warmup_of_the_stop_and_of_the_band() -> None:
    over = {959: 10_021}
    _, few = run_noise(over, hist=19)  # 19 prior dates: no stop value yet
    assert not few["entry_long"].any() and not few["stop_ticks"].any()
    _, ok = run_noise(over, hist=14, vol_days=3)  # 14 prior dates satisfy band_days 14
    assert ok["entry_long"].sum() == 1
    _, short_band = run_noise(over, hist=13, vol_days=3)  # 13 prior dates: no band, no entry
    assert not short_band["entry_long"].any()


def test_date_without_a_previous_15_00_decision_bar_has_no_entry() -> None:
    bars = build_bars(
        HIST + 1, noise_close({959: 10_021}, HIST), drop=lambda d, sm: d == HIST - 1 and sm >= 1319
    )
    sig = Module("k03_mnq_noise").run(bars)
    assert not sig["entry_long"].any()


# ------------------------------------------------------------------ both files ----
@pytest.mark.parametrize("stem", ALL_STEMS)
def test_spec_shape_and_lint(stem: str) -> None:
    spec = load_strategy(STRATEGIES / f"{stem}.py").spec  # lints, executes SPEC, validates its shape
    assert (spec.hypothesis_id, spec.root, spec.bar_minutes, spec.session, spec.contracts) == (
        stem, ROOTS[stem], 1, "globex", 1,
    )  # fmt: skip
    for name, param in spec.params.items():
        assert isinstance(param.default, int) and not isinstance(param.default, bool), name
        assert list(param.grid) == [param.default], name
    for name, value in (("stop_mult_x10", 30), ("vol_days", 20), ("min_stop_ticks", 4)):
        assert spec.params[name].default == value
    assert spec.params["band_days"].default == 14


def random_bars(seed: int, n_days: int = 45) -> Bars:
    rng = np.random.default_rng(seed)
    walk = [10_000 + np.cumsum(rng.integers(-6, 7, 1380)) + int(rng.integers(-40, 41)) for _ in range(n_days)]
    missing = rng.random((n_days, 1380)) < 0.01
    return build_bars(n_days, lambda d, sm: int(walk[d][sm]), drop=lambda d, sm: bool(missing[d, sm]))


@pytest.mark.parametrize("stem", ALL_STEMS)
def test_signals_up_to_bar_i_do_not_change_when_later_bars_are_cut(stem: str) -> None:
    module = Module(stem)
    bars = random_bars(7)
    n = len(bars["ts_event"])
    full = module.run(bars)
    flagged = np.flatnonzero(full["entry_long"] | full["entry_short"])
    assert len(flagged) > 0, "no entry on the random bars: the cut test would be empty"
    exits = np.flatnonzero(full["exit"])
    cuts = {int(c) for c in np.random.default_rng(3).integers(1, n, 6)}
    cuts |= {int(flagged[0]), int(flagged[0]) + 1, int(flagged[-1]), int(flagged[-1]) + 1, int(exits[0]) + 1}
    for k in sorted(cuts):
        part = module.run({key: v[:k] for key, v in bars.items()})
        for key in full:
            assert np.array_equal(part[key], full[key][:k]), (stem, key, k)


def test_the_two_files_differ_only_in_root_and_hypothesis_id() -> None:
    texts = []
    for stem, root in ROOTS.items():
        text = (STRATEGIES / f"{stem}.py").read_text()
        texts.append(text.replace(f'"hypothesis_id": "{stem}"', "ID").replace(f'"root": "{root}"', "ROOT"))
    assert texts[0] == texts[1]


@pytest.mark.parametrize("stem", PINNED)
def test_each_hypothesis_file_pins_the_strategy_file_beside_it(stem: str) -> None:
    table = tomllib.loads((REPO / "hypotheses" / f"{stem}.toml").read_text())
    assert table["strategy"] == f"strategies/{stem}.py"
    assert table["strategy_sha256"] == hashlib.sha256((REPO / table["strategy"]).read_bytes()).hexdigest()


def test_every_file_returns_empty_signal_arrays_on_empty_bars() -> None:
    empty: Bars = {
        **{k: np.zeros(0, dtype=np.int64) for k in ("ts_event", "open", "high", "low", "close", "volume")},
        "trade_day": np.zeros(0, dtype=np.int32),
        "ct_minute": np.zeros(0, dtype=np.int16),
    }
    for stem in ALL_STEMS:
        sig = Module(stem).run(empty)
        assert sorted(sig) == ["entry_long", "entry_short", "exit", "stop_ticks", "target_ticks"]
        assert all(len(v) == 0 for v in sig.values())
