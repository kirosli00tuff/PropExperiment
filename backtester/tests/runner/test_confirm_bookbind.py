"""Runner side: registering a confirmation book through pfb.runner.confirm resolves
its cap (10 x eval.max_contracts_minis of [book].account in force on the registration date) into the book
member's cap_units, and checks the stated member_correlation against the rho recomputed from the
[book.correlation] runs (hash-checked folders): a declared "measured" off by more than 1e-6, or a stated rho
below the one-sided 90 % upper bound, is refused (CorrelationSourceInvalid) with nothing appended, by the
registration and by its dry run. Tmp ledger, synthetic run folders and fake deps only."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
for sub in ("registry", "trials", "book"):
    if str(TESTS / sub) not in sys.path:
        sys.path.insert(0, str(TESTS / sub))

from book_env import T, small_cap_firms, weekdays, write_run  # noqa: E402  # pyright: ignore[reportMissingImports]
from book_support import book_text, member_toml  # noqa: E402  # pyright: ignore[reportMissingImports]
from confirm_env import W_FIRST, W_LAST, Clock, confirmation_toml  # noqa: E402  # pyright: ignore
from registry_env import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    SHA_A,
    SHA_B,
    STRATEGY_REL,
    Env,
)

from pfb.book.power import group_correlation, rho_verdict  # noqa: E402
from pfb.registry.api import begin, create_genesis, finish, register_hypothesis  # noqa: E402
from pfb.registry.bookfile import BookHypothesis  # noqa: E402
from pfb.registry.chain import sha256_hex  # noqa: E402
from pfb.registry.errors import CorrelationSourceInvalid, RegistryError  # noqa: E402
from pfb.registry.hypfile import load_hypothesis  # noqa: E402
from pfb.runner.confirm import (  # noqa: E402
    book_cap_units,
    confirmation_dry_run,
    register_confirmation_file,
)

S2_REL = "strategies/s2.py"
S3_REL = "strategies/s3.py"  # a third strategy on M2K: the third tie group
LOAD_ROOT = {"s2.py": "MES", "s3.py": "M2K"}
READ_REL, READ_ID = "hypotheses/cbb.toml", "CBB"
APRIL = weekdays(date(2025, 4, 1), date(2025, 4, 30))  # 22 weekdays of discovery data
X = [10, -5, 7, 3, -8, 12, -2, 4, -6, 9, 1, -3, 5, -7, 8, 2, -4, 6, -1, 3, -9, 11]
Z = [5, -8, 3, -6, 9, -2, 7, -4, 1, -9, 6, -3, 8, -5, 2, -7, 4, -1, 9, -6, 3, -2]
Y = [x + z for x, z in zip(X, Z, strict=True)]  # correlated with X, not perfectly
PLAN_CAP = 50  # the topstep 50K plan in config/firms: 5 minis


def load_book(path: Path) -> BookHypothesis:
    book = load_hypothesis(path)
    assert isinstance(book, BookHypothesis)
    return book


def _load(path: Path) -> Any:
    root = LOAD_ROOT.get(path.name, "MNQ")
    params = {"a": SimpleNamespace(default=1, grid=(1, 2, 3))}
    return SimpleNamespace(spec=SimpleNamespace(root=root, bar_minutes=1, session="globex", params=params,
                                                contracts=1))  # fmt: skip


def _deps(env: Env) -> Any:
    table = SimpleNamespace(
        contains=lambda root, first, last: True,
        sha256="f" * 64,
        windows=(SimpleNamespace(id="forward_test", first_trade_date=date(2025, 6, 1)),),
    )
    return SimpleNamespace(
        registry_config=lambda: env.config,
        closed_window_refusal=lambda root, first, last: None,
        confirmation_windows=lambda: table,
        catalogued_roots=lambda: frozenset({"MNQ", "MES", "M2K"}),
        lineage_last_read=lambda: date(2025, 8, 1),
        confirmation_gap=lambda roots, lineage, first: (15, 5),
        today_ct=lambda: date(2025, 8, 15),
        lint_strategy=lambda path: [],
        load_strategy=_load,
        cost_model_ids=lambda model, event_costs: ("book", SHA_B),
        fees_sha256=lambda firm: SHA_A,
        closed_windows_sha256=lambda: SHA_B,
        engine_version=lambda: "pfb-engine/0.4.0",  # the engine in force
    )


def _discovery_run(
    env: Env, runs_dir: Path, *, hyp_id: str, strategy_rel: str, root: str, nets: list[int]
) -> str:
    """An ok trial of an ordinary hypothesis over April 2025 with real folder hashes (a correlation run)."""
    sha = sha256_hex((env.repo / strategy_rel).read_bytes())
    rel = f"hypotheses/{hyp_id.lower()}.toml"
    text = env.hypothesis_text(
        hyp_id=hyp_id, strategy=f'"{strategy_rel}"', strategy_sha256=f'"{sha}"', roots=f'["{root}"]'
    )
    env.write(rel, text)
    env.commit()
    register_hypothesis(env.repo / rel, env.config, env.facts(spec_root=root))
    env.checkpoint()
    request = env.request(
        "trial", hypothesis_id=hyp_id, hypothesis_path=env.repo / rel, strategy_path=env.repo / strategy_rel,
        strategy_sha256=sha, root=root,
    )  # fmt: skip
    receipt = begin(request, config=env.config)
    shas = write_run(
        runs_dir / receipt.run_id, APRIL, [T(day=i, entry=1, exit=2, net=n) for i, n in enumerate(nets)]
    )
    named = {f"runs/{receipt.run_id}/{name}": value for name, value in shas.items()}
    finish(receipt, "ok", {"sharpe_daily": 0.1}, list(named), config=env.config, artifact_sha256=named)
    env.checkpoint()
    return receipt.run_id


def _read_text(env: Env, *, runs: list[str], measured: float, stated: str, two_groups: bool) -> str:
    sha1 = env.strategy_sha
    if two_groups:  # another strategy and root family: two tie groups (clause 7a)
        sha2 = sha256_hex((env.repo / S2_REL).read_bytes())
        rows = [
            member_toml(sha1, a=1, root="MNQ", window=(W_FIRST, W_LAST)),
            member_toml(sha2, a=1, root="MES", window=(W_FIRST, W_LAST), strategy=S2_REL),
        ]
    else:
        rows = [member_toml(sha1, a=a, window=(W_FIRST, W_LAST)) for a in (1, 2)]
    text = book_text(sha1, members=rows, book_id=READ_ID, power__member_correlation=stated)
    listed = ", ".join(f'"{r}"' for r in runs)
    source = f"[book.correlation]\nruns = [{listed}]\nmeasured = {measured!r}\n"
    return text.replace("[[book.member]]", source + "[[book.member]]", 1) + confirmation_toml("t")


@pytest.fixture
def ready(env: Env, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> SimpleNamespace:
    """Genesis, the pinned files, s2.py, and one ok discovery run per tie group (X on MNQ, Y on MES)."""
    Clock(monkeypatch)
    create_genesis(env.config)
    env.write("scripts/confirm_verdict.py", "print('verdict')\n")
    env.write("src/pfb/confirm/__init__.py", "\n")
    env.write(S2_REL, "x = 2\n")
    env.commit()
    runs_dir = tmp_path / "runs"
    r1 = _discovery_run(env, runs_dir, hyp_id="H1", strategy_rel=STRATEGY_REL, root="MNQ", nets=X)
    r2 = _discovery_run(env, runs_dir, hyp_id="H2", strategy_rel=S2_REL, root="MES", nets=Y)
    measured, shared = group_correlation([dict(zip(APRIL, X, strict=True)), dict(zip(APRIL, Y, strict=True))])
    return SimpleNamespace(env=env, runs_dir=runs_dir, runs=[r1, r2], measured=measured, shared=shared)


@pytest.fixture
def one_run_for_two_members(monkeypatch: pytest.MonkeyPatch) -> None:
    """These one-group books name ONE discovery run for their two members: the flat-members rule refuses that
    (MemberHoldsOvernight, tests/runner/test_confirm_flat_members.py): this file tests the cap and rho."""
    import pfb.runner.confirm as confirm_runner

    monkeypatch.setattr(confirm_runner, "check_flat", lambda *a, **k: None)


def _write_read(env: Env, text: str) -> Path:
    path = env.write(READ_REL, text)
    env.commit()
    return path


def _facts(env: Env, two_groups: bool) -> list[Any]:
    return [
        env.facts(spec_contracts=1),
        env.facts(spec_contracts=1, spec_root="MES" if two_groups else "MNQ"),
    ]


def _register(ready: SimpleNamespace, text: str, *, two_groups: bool = True, **kw: Any) -> Any:
    env = ready.env
    path = _write_read(env, text)
    return register_confirmation_file(
        path, _deps(env), load_book(path), _facts(env, two_groups), runs_dir=ready.runs_dir, **kw
    )


def _dry_run(ready: SimpleNamespace, text: str) -> list[Any]:
    env = ready.env
    path = _write_read(env, text)

    def collect(out: list[Any], check: Any) -> object:
        try:
            return check()
        except RegistryError as exc:
            out.append(exc)
            return None

    return confirmation_dry_run(
        path, _deps(env), load_book(path), env.config, collect, runs_dir=ready.runs_dir
    )


# --------------------------------------------------------------------------------------- (a) the cap ----
@pytest.mark.usefixtures("one_run_for_two_members")
def test_registration_resolves_the_plan_cap_into_the_book_member(ready: SimpleNamespace) -> None:
    text = _read_text(ready.env, runs=ready.runs[:1], measured=0.0, stated="0.0", two_groups=False)
    line = _register(ready, text, two_groups=False)
    assert line.record["confirmation"]["members"][0]["cap_units"] == PLAN_CAP


@pytest.mark.usefixtures("one_run_for_two_members")
def test_the_cap_is_the_plan_version_in_force_on_the_registration_date(
    ready: SimpleNamespace, tmp_path: Path
) -> None:
    firms = small_cap_firms(tmp_path / "plans", minis=1)
    text = _read_text(ready.env, runs=ready.runs[:1], measured=0.0, stated="0.0", two_groups=False)
    line = _register(ready, text, two_groups=False, firms_dir=firms)
    assert line.record["confirmation"]["members"][0]["cap_units"] == 10
    assert book_cap_units(load_book(ready.env.repo / READ_REL), date(2025, 8, 15), firms) == 10


# ---------------------------------------------------------------------------------------- (b) the rho ----
def test_a_two_group_book_whose_stated_rho_reaches_the_bound_registers(ready: SimpleNamespace) -> None:
    # Arrange
    text = _read_text(ready.env, runs=ready.runs, measured=ready.measured, stated="1.0", two_groups=True)
    # Act
    dry = _dry_run(ready, text)
    line = _register(ready, text)
    # Assert
    assert dry == []
    assert line.record["book"]["correlation"]["measured"] == ready.measured
    assert len(line.record["book"]["derived"]["groups"]) == 2
    assert line.record["confirmation"]["members"][0]["cap_units"] == PLAN_CAP


def test_a_declared_measured_rho_unlike_the_recomputed_one_is_refused_with_nothing_appended(
    ready: SimpleNamespace,
) -> None:
    # Arrange
    before = ready.env.config.registry_path.read_bytes()
    off = ready.measured + 2e-6
    text = _read_text(ready.env, runs=ready.runs, measured=off, stated="1.0", two_groups=True)
    # Act / Assert
    with pytest.raises(CorrelationSourceInvalid, match="differs from the recomputed"):
        _register(ready, text)
    refusals = _dry_run(ready, text)
    assert any(isinstance(e, CorrelationSourceInvalid) for e in refusals)
    assert ready.env.config.registry_path.read_bytes() == before


def test_a_stated_rho_below_the_90_percent_bound_is_refused_with_nothing_appended(
    ready: SimpleNamespace,
) -> None:
    # Arrange: a stated rho at or above the measured one (replay's check) but below its upper bound
    bound = rho_verdict(1.0, ready.measured, ready.shared)["bound"]
    stated = f"{(ready.measured + bound) / 2:.4f}"
    assert ready.measured < float(stated) < bound
    before = ready.env.config.registry_path.read_bytes()
    text = _read_text(ready.env, runs=ready.runs, measured=ready.measured, stated=stated, two_groups=True)
    # Act / Assert
    with pytest.raises(CorrelationSourceInvalid, match="below the one-sided 90 % upper bound"):
        _register(ready, text)
    refusals = _dry_run(ready, text)
    assert any(isinstance(e, CorrelationSourceInvalid) for e in refusals)
    assert ready.env.config.registry_path.read_bytes() == before


def test_a_correlation_folder_unlike_its_hashes_is_refused(ready: SimpleNamespace) -> None:
    before = ready.env.config.registry_path.read_bytes()
    (ready.runs_dir / ready.runs[1] / "daily.parquet").write_bytes(b"changed")
    text = _read_text(ready.env, runs=ready.runs, measured=ready.measured, stated="1.0", two_groups=True)
    with pytest.raises(CorrelationSourceInvalid, match="ArtifactMismatch"):
        _register(ready, text)
    assert ready.env.config.registry_path.read_bytes() == before


def test_a_correlation_run_of_no_member_is_refused(ready: SimpleNamespace) -> None:
    # only the MNQ group has a run: the MES group has no source, so rho cannot be measured
    text = _read_text(ready.env, runs=ready.runs[:1], measured=ready.measured, stated="1.0", two_groups=True)
    with pytest.raises(CorrelationSourceInvalid, match="cannot be measured"):
        _register(ready, text)


def _three_group_text(env: Env, *, runs: list[str], measured: float) -> str:
    """Members on MNQ (s.py), MES (s2.py) and M2K (s3.py): three tie groups (clause 7a)."""
    rows = [
        member_toml(env.strategy_sha, a=1, root="MNQ", window=(W_FIRST, W_LAST)),
        member_toml(sha256_hex((env.repo / S2_REL).read_bytes()), a=1, root="MES", window=(W_FIRST, W_LAST),
                    strategy=S2_REL),
        member_toml(sha256_hex((env.repo / S3_REL).read_bytes()), a=1, root="M2K", window=(W_FIRST, W_LAST),
                    strategy=S3_REL),
    ]  # fmt: skip
    text = book_text(
        env.strategy_sha,
        members=rows,
        book_id=READ_ID,
        power__member_correlation="1.0",
        power__trades_per_year="15000.0",
        power__trade_sd_cents="1733",
    )  # sqrt(3) * 1000 up
    listed = ", ".join(f'"{r}"' for r in runs)
    source = f"[book.correlation]\nruns = [{listed}]\nmeasured = {measured!r}\n"
    return text.replace("[[book.member]]", source + "[[book.member]]", 1) + confirmation_toml("t")


def _register_three(ready: SimpleNamespace, text: str) -> Any:
    env = ready.env
    path = _write_read(env, text)
    facts = [env.facts(spec_contracts=1, spec_root=root) for root in ("MNQ", "MES", "M2K")]
    return register_confirmation_file(path, _deps(env), load_book(path), facts, runs_dir=ready.runs_dir)


@pytest.fixture
def ready_three(ready: SimpleNamespace) -> SimpleNamespace:
    """ready plus s3.py and an ok discovery run of the M2K member (Z)."""
    env = ready.env
    env.write(S3_REL, "x = 3\n")
    env.commit()
    r3 = _discovery_run(env, ready.runs_dir, hyp_id="H3", strategy_rel=S3_REL, root="M2K", nets=Z)
    series = [dict(zip(APRIL, nets, strict=True)) for nets in (X, Y, Z)]
    measured, _ = group_correlation(series)
    return SimpleNamespace(**vars(ready), r3=r3, measured3=measured)


def test_a_three_group_book_with_runs_for_two_groups_is_refused_with_nothing_appended(
    ready_three: SimpleNamespace,
) -> None:
    # Arrange: runs for the MNQ and MES groups only, measured on those two
    before = ready_three.env.config.registry_path.read_bytes()
    text = _three_group_text(ready_three.env, runs=ready_three.runs, measured=ready_three.measured)
    # Act / Assert
    with pytest.raises(CorrelationSourceInvalid, match="has no correlation run"):
        _register_three(ready_three, text)
    assert ready_three.env.config.registry_path.read_bytes() == before


def test_a_three_group_book_with_a_run_for_every_group_registers(ready_three: SimpleNamespace) -> None:
    runs = [*ready_three.runs, ready_three.r3]
    text = _three_group_text(ready_three.env, runs=runs, measured=ready_three.measured3)
    line = _register_three(ready_three, text)
    assert len(line.record["book"]["derived"]["groups"]) == 3


def test_two_runs_of_one_member_are_refused_with_nothing_appended(ready: SimpleNamespace) -> None:
    # Arrange: a second ok run of the MNQ member's configuration (other nets) beside the first
    env = ready.env
    again = _discovery_run(env, ready.runs_dir, hyp_id="H1B", strategy_rel=STRATEGY_REL, root="MNQ", nets=Z)
    before = env.config.registry_path.read_bytes()
    text = _read_text(env, runs=[*ready.runs, again], measured=ready.measured, stated="1.0", two_groups=True)
    # Act / Assert
    with pytest.raises(CorrelationSourceInvalid, match="two correlation runs"):
        _register(ready, text)
    assert env.config.registry_path.read_bytes() == before


@pytest.mark.usefixtures("one_run_for_two_members")
def test_one_tie_group_passes_without_a_bound(ready: SimpleNamespace) -> None:
    # the declared measured value is not used with one tie group (rho_verdict's rule)
    text = _read_text(ready.env, runs=ready.runs[:1], measured=0.0, stated="0.0", two_groups=False)
    assert _dry_run(ready, text) == []
