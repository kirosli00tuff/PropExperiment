"""The [confirmation] table and the schema-3 [book.correlation] key, parsed."""

from __future__ import annotations

import tomllib

import pytest

from pfb.registry.bookfile import BookCorrelation, correlation_source_ok
from pfb.registry.confirmdecl import BettingDecl, ConfirmationDecl, StudyDecl, parse_confirmation
from pfb.registry.errors import BookInvalid, ConfirmationInvalid, LossBoundInvalid
from pfb.registry.hypfile import parse_hypothesis

T_TABLE = """
[confirmation]
form = "t"
window = { first = 2027-03-09, last = 2027-09-06 }
studies = [{ source = "docs/x.md", sample_last = 2026-06-30 }]
studies_none_reason = ""
conditions = []
"""
BETTING = """
[confirmation.betting]
l_cents = 60000
l_note = "max trades x (stop + stressed cost) + gap"
stop_loss_cents = 10000
max_trades_per_day = 4
gap_allowance_cents = 10000
stressed_cost_cents = 500
s_runs = ["trial-1"]
s_reason = ""
"""
E_TABLE = T_TABLE.replace('"t"', '"e"')


def _raw(text: str) -> object:
    return tomllib.loads(text)["confirmation"]


def test_a_form_t_table_parses_with_its_window_and_studies() -> None:
    decl = parse_confirmation(_raw(T_TABLE), "f.toml")
    assert decl == ConfirmationDecl(
        form="t", first="2027-03-09", last="2027-09-06",
        studies=(StudyDecl(source="docs/x.md", sample_last="2026-06-30"),), studies_none_reason="",
        conditions=(), betting=None,
    )  # fmt: skip


def test_a_form_e_table_parses_its_betting_inputs() -> None:
    decl = parse_confirmation(_raw(T_TABLE.replace('"t"', '"e"') + BETTING), "f.toml")
    assert decl.betting == BettingDecl(
        l_cents=60000, l_note="max trades x (stop + stressed cost) + gap", stop_loss_cents=10000,
        max_trades_per_day=4, gap_allowance_cents=10000, stressed_cost_cents=500, s_runs=("trial-1",),
        s_reason="",
    )  # fmt: skip


@pytest.mark.parametrize(
    ("text", "refusal"),
    [
        (T_TABLE.replace('"t"', '"x"'), ConfirmationInvalid),
        (T_TABLE + BETTING, ConfirmationInvalid),  # betting for form t
        (T_TABLE.replace('"t"', '"e"'), ConfirmationInvalid),  # form e without betting
        (E_TABLE + BETTING.replace("stressed_cost_cents = 500\n", ""), LossBoundInvalid),
        (T_TABLE.replace('[{ source = "docs/x.md", sample_last = 2026-06-30 }]', "[]"), ConfirmationInvalid),
        (T_TABLE.replace('studies_none_reason = ""', 'studies_none_reason = "x"'), ConfirmationInvalid),
        (T_TABLE.replace('"t"', '"e"') + BETTING.replace('["trial-1"]', "[]"), ConfirmationInvalid),
        (T_TABLE.replace("conditions = []", 'conditions = ["x"]'), ConfirmationInvalid),
        (T_TABLE + "extra = 1\n", ConfirmationInvalid),
        (T_TABLE.replace("last = 2027-09-06", "last = 2027-03-08"), ConfirmationInvalid),
        (E_TABLE + BETTING.replace("l_cents = 60000", "l_cents = 0"), ConfirmationInvalid),
    ],
    ids=["form", "betting-t", "no-betting-e", "partial-components", "studies-none-no-reason",
         "studies-and-reason", "s-runs-no-reason", "conditions", "extra-key", "window-reversed", "l-zero"],
)  # fmt: skip
def test_a_malformed_table_is_refused_by_its_named_class(text: str, refusal: type) -> None:
    with pytest.raises(refusal):
        parse_confirmation(_raw(text), "f.toml")


def _schema2(extra: str = "") -> bytes:
    return (
        'schema = "pfb.hypothesis/2"\nid = "C1"\npurpose = "research"\nstatement = "s"\n'
        f'strategy = "strategies/s.py"\nstrategy_sha256 = "{"a" * 64}"\nroots = ["MNQ"]\nbar_minutes = 1\n'
        'session = "globex"\nbudget = 1\nno_signal_reason = ""\n'
        "[[window]]\nfirst = 2027-03-09\nlast = 2027-09-06\n[grid]\na = [1]\n"
        '[cost]\nmodel = "book"\nfees = "topstep"\nevent_costs = "off"\nevent_stance = "s"\n'
        "[power]\ntrades_per_year = 5000.0\ntrade_sd_cents = 1000\ntrade_skew = 0.0\ntrade_kurtosis = 3.0\n"
        'sd_source = "stated"\ntarget_edge_cents = 1000\n'
        "[suite]\ncost_stress_ticks = [1, 2]\nbaseline_draws = 200\nbaseline_seed = 7\n"
        "walk_forward_folds = 5\n"
        'neighbourhood = false\nsizing_plan = ""\n'
        "[secondary]\nprop_plans = []\nprop_mc = 20000\nprop_seed = 20261116\n" + extra
    ).encode()


def test_a_schema2_file_carries_its_confirmation_or_none() -> None:
    assert parse_hypothesis(_schema2(), "h.toml").confirmation is None
    hyp = parse_hypothesis(_schema2(T_TABLE), "h.toml")
    assert hyp.confirmation is not None and hyp.confirmation.form == "t"


def test_a_bad_confirmation_table_refuses_the_whole_file() -> None:
    with pytest.raises(ConfirmationInvalid):
        parse_hypothesis(_schema2(T_TABLE.replace('"t"', '"x"')), "h.toml")


def test_the_book_correlation_source_shape() -> None:
    assert correlation_source_ok({"runs": ["r1"], "measured": 0.2})
    assert not correlation_source_ok({"runs": [], "measured": 0.2})
    assert not correlation_source_ok({"runs": ["r1", "r1"], "measured": 0.2})
    assert not correlation_source_ok({"runs": ["r1"], "measured": 1.5})
    assert not correlation_source_ok({"runs": ["r1"], "measured": 0.2, "x": 1})
    assert BookCorrelation(runs=("r1",), measured=0.25).to_json() == {"runs": ["r1"], "measured": 0.25}


def test_a_book_file_with_a_bad_correlation_table_is_refused() -> None:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trials"))
    from book_support import book_text  # pyright: ignore[reportMissingImports]

    text = book_text("a" * 64).replace('statistic = "daily_net"\n', 'statistic = "daily_net"\n', 1)
    good = text.replace(
        "[[book.member]]", '[book.correlation]\nruns = ["r1"]\nmeasured = 0.1\n[[book.member]]', 1
    )
    bad = good.replace("measured = 0.1", "measured = 2.0")
    parsed = parse_hypothesis(good.encode(), "b.toml")
    assert parsed.correlation == BookCorrelation(runs=("r1",), measured=0.1)  # type: ignore[union-attr]
    with pytest.raises(BookInvalid):
        parse_hypothesis(bad.encode(), "b.toml")
