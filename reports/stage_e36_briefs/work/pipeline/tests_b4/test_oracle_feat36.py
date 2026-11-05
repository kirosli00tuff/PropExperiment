"""oracle_feat36's F10.10 / F10.11 count times follow R-S5-A3 (R-S8-2), on hand streams; the oracle imports no feature
builder. Written before the oracle change, with the hand counts below. Synthetic data only."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import oracle_feat36 as of  # noqa: E402
from hb36 import IID, Tape, at  # noqa: E402

MS = 1_000_000
BUILDERS = {"feat36", "bookB36", "dayB36", "featB36", "barsB36", "build_features36", "build_featB36"}
T0 = at(11, 4, 59)  # the sweep's batch end
CLOSE = at(11, 5, 1)  # its closing record, 2 s later
E = T0 - 1000  # the set's ts_event


def _sweep(tp: Tape) -> Tape:
    tp.rec(at(10, 50), 1000, 1002, bsz=10, asz=4)
    # one T of 4 takes the whole ask at 1002: the set's test point is this F_LAST record, ask_1 rises
    tp.rec(T0, 1000, 1003, te=E, action="T", side="B", price=1002, size=4, bsz=10, asz=7)
    return tp


def _closed() -> of.Book:
    tp = _sweep(Tape())
    tp.rec(CLOSE, 1000, 1003, bsz=9, asz=7, action="C", side="B")  # first record with another ts_event
    return of.Book(tp.build(), IID)


def test_set_enters_at_its_closing_record_not_its_batch_end() -> None:
    bk = _closed()
    assert of.sweeps_refills(bk, at(11, 5)) == (0, 0, 0, 0)  # batch end <= t < c_S: not yet counted
    assert of.sweeps_refills(bk, CLOSE) == (1, 0, 0, 0)  # c_S = t: counted


def test_set_leaves_the_window_by_its_count_time() -> None:
    bk = _closed()
    assert of.sweeps_refills(bk, at(11, 20)) == (1, 0, 0, 0)  # lo = 11:05:00 < c_S; the batch end is already out
    assert of.sweeps_refills(bk, at(11, 20, 1)) == (0, 0, 0, 0)  # lo = c_S: (lo, t] excludes it


def test_set_with_no_closing_record_is_never_counted() -> None:
    bk = of.Book(_sweep(Tape()).build(), IID)
    assert of.sweeps_refills(bk, at(11, 5)) == (0, 0, 0, 0)
    assert of.sweeps_refills(bk, at(11, 15)) == (0, 0, 0, 0)


def test_refill_enters_at_the_count_time_of_the_set_it_depends_on() -> None:
    tp = _sweep(Tape())
    # the refill shares the set's ts_event, so it does not close the set; its own batch end is T0 + 50 ms
    tp.rec(T0 + 50 * MS, 1000, 1002, te=E, action="A", side="A", price=1002, size=3, bsz=10, asz=3)
    tp.rec(CLOSE, 1000, 1002, bsz=9, asz=3, action="C", side="B")
    bk = of.Book(tp.build(), IID)
    assert of.sweeps_refills(bk, at(11, 5)) == (0, 0, 0, 0)
    assert of.sweeps_refills(bk, CLOSE) == (1, 0, 0, 1)  # sw_b 1, rf_a 1, both at c_S


def test_refill_depending_on_an_unclosed_set_is_never_counted() -> None:
    tp = _sweep(Tape())
    tp.rec(T0 + 50 * MS, 1000, 1002, te=E, action="A", side="A", price=1002, size=3, bsz=10, asz=3)
    bk = of.Book(tp.build(), IID)  # no record after the set's ts_event run: R-S5-A3 (v), R-S7-1
    assert of.sweeps_refills(bk, at(11, 15)) == (0, 0, 0, 0)


def test_oracle_imports_no_builder() -> None:
    tree = ast.parse((HERE / "oracle_feat36.py").read_text())
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    assert not names & BUILDERS, names & BUILDERS
