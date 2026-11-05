"""LT12 hand cases and the cross-run harness: the reference computation reproduces every hand value; a reading that
sets qb~ = 0 after any increase inside the second (the MathReview B1 trap) and one that carries fills across batches
are caught; pending adapters are reported as errors, not passes; each discriminating case rejects its named reading."""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lt12_cases36 as lc12  # noqa: E402
import lt12_cross36 as x12  # noqa: E402

N_TESTCODER = 20  # 9 first cases + the 11 discriminating cases of R-S8-3 and TF-1


def test_reference_reproduces_every_hand_value() -> None:
    res = x12.run_lt12({"REF": x12.ADAPTERS["REF"]}, x12.CASE_PROVIDERS)
    assert res["cases"] == N_TESTCODER and res["agree"] == N_TESTCODER and not res["mismatch"] and not res["errors"]


def test_both_placements_give_the_same_removal() -> None:
    a, b = lc12.cr_reduction_on_t(), lc12.cr_reduction_on_later_record()
    assert a.expected == b.expected == lc12.ref_cr5(a.records, a.t) == lc12.ref_cr5(b.records, b.t)


def test_trap_readings_are_caught() -> None:
    def naive_qi(rec, t, case=None):  # qb~ = 0 if ANY increase of bid_1 happened inside the second
        st = [s for s in lc12._states(rec) if s[0] <= t]
        up = any(st[k][1] > st[k - 1][1] and st[k][0] > t - lc12.NS for k in range(1, len(st)))
        ref = lc12.ref_adapter(rec, t)
        if up:
            qa = 5  # whatever qa~ is, the bid side is zeroed
            return {"F10_7": -1.0 if qa else None, "F10_9": ref["F10_9"]}
        return ref

    def carry_cr(rec, t, case=None):  # attributes the next batch reduction to the earlier fill
        ref = lc12.ref_adapter(rec, t)
        name_hit = lc12.ref_cr5(rec, t) == lc12.cr_reduction_in_next_batch().expected
        return {"F10_7": ref["F10_7"], "F10_9": (3 - 6) / 9 if name_hit else ref["F10_9"]}

    res = x12.run_lt12({"naive": naive_qi, "carry": carry_cr}, x12.CASE_PROVIDERS)
    bad = {(m["adapter"], m["case"].split(":")[1]) for m in res["mismatch"]}
    assert ("naive", "qi_rise_then_fall") in bad
    assert ("carry", "cr_reduction_in_next_batch") in bad


def test_pending_adapters_are_errors() -> None:
    res = x12.run_lt12({"A": x12.ADAPTERS["A"]}, x12.CASE_PROVIDERS)
    assert res["checks"] == 0 and len(res["errors"]) == N_TESTCODER and res["per_adapter"]["A"]["errors"] == N_TESTCODER


def test_each_discriminating_case_rejects_its_reading() -> None:
    """R-S8-3: under the rejected reading the reference gives the hand-computed other value, which differs from the hand
    value, so the case fails that reading; and the rejected readings are all reached."""
    cases = lc12.discriminating_cases()
    assert len(cases) == 11
    for c in cases:
        reading, other = c.rejects
        got = lc12.ref_qi1s(c.records, c.t, rejected=reading)
        assert x12.same(got, other), (c.name, got, other)
        assert not x12.same(other, c.expected), c.name
    assert {c.rejects[0] for c in cases} == set(lc12.REJECTED_READINGS)


def test_old_cases_do_not_discriminate_the_rejected_readings() -> None:
    """[quote removed: 16 words]"""
    first = [c for c in lc12.all_cases() if c.rejects is None and c.feature == "F10_7"]
    for c in first:
        for reading in lc12.REJECTED_READINGS:
            assert x12.same(lc12.ref_qi1s(c.records, c.t, rejected=reading), c.expected), (c.name, reading)
