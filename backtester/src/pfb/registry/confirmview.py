"""Read-only views of the confirmation reads in the ledger.

`ConfirmationView` / `confirmation_view(state)` / `load_confirmation_view(config)`: what the
DataGateway verifies a ConfirmationGrant against (it loads the view itself; the chain and the anchor are
checked by read_state). `read_runs(state, j)` (the member runs of read j in member order),
`fraction_text` / `parse_fraction` (fractions stored as reduced "num/den" text) and `ct_date_of_utc` (a
record's America/Chicago date). Nothing here writes.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from fractions import Fraction
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from pfb.registry.confirmkeys import CONFIRMATION_KEY, MEMBER_BOOK, MEMBER_SINGLE
from pfb.registry.errors import BadRequest

if TYPE_CHECKING:
    from pfb.registry.api import RegistryConfig
    from pfb.registry.records import LedgerState

CT_ZONE = ZoneInfo("America/Chicago")
_TRIAL = "trial"  # records.TRIAL (not imported at module level: records imports this package lazily)
_STATUS_BEGUN = "begun"
_ARTIFACT_SHA_KEY = "artifact_sha256"
SPENT_DENOMINATOR_FACTOR = 20  # sum_{i <= J} 1 / (20 i (i + 1)) = J / (20 (J + 1))


def fraction_text(x: Fraction) -> str:
    """A fraction as reduced text "num/den" (an integer too: "3/1")."""
    value = Fraction(x)
    return f"{value.numerator}/{value.denominator}"


def parse_fraction(text: str) -> Fraction:
    """The inverse of fraction_text: exactly "num/den", den >= 1, in lowest terms; else BadRequest."""
    if not isinstance(text, str) or text.count("/") != 1:
        raise BadRequest(f"fraction {text!r} is not text 'num/den'")
    num_text, den_text = text.split("/")
    try:
        num, den = int(num_text, 10), int(den_text, 10)
    except ValueError as exc:
        raise BadRequest(f"fraction {text!r} is not text 'num/den'") from exc
    if den < 1 or str(num) != num_text or str(den) != den_text:
        raise BadRequest(f"fraction {text!r} needs canonical integers and a denominator >= 1")
    value = Fraction(num, den)
    if (value.numerator, value.denominator) != (num, den):
        raise BadRequest(f"fraction {text!r} is not in lowest terms")
    return value


def ct_date_of_utc(time_utc: str) -> date:
    """The America/Chicago calendar date of a record's time_utc ("YYYY-MM-DDTHH:MM:SS[.ffffff]Z")."""
    if not isinstance(time_utc, str) or not time_utc.endswith("Z"):
        raise BadRequest(f"time {time_utc!r} is not a UTC timestamp ending in Z")
    try:
        moment = datetime.fromisoformat(time_utc[:-1] + "+00:00")
    except ValueError as exc:
        raise BadRequest(f"time {time_utc!r} is not a UTC timestamp") from exc
    return moment.astimezone(CT_ZONE).date()


@dataclass(frozen=True)
class ConfirmationReadView:
    """One registered read: its window W = [first, last], every member root, whether it has begun and has a
    verdict (closed), and its open member trials: run_id -> (begin_sha256, root, first, last)."""

    j: int
    hypothesis_id: str
    form: str
    first: date
    last: date
    roots: frozenset[str]
    begun: bool
    closed: bool
    open_runs: Mapping[str, tuple[str, str, date, date]]


@dataclass(frozen=True)
class ConfirmationView:
    reads: Mapping[int, ConfirmationReadView]


def read_roots(record: Mapping[str, Any]) -> frozenset[str]:
    """Every member root of a confirm_read record (a book member: every book root)."""
    roots: set[str] = set()
    for member in record[CONFIRMATION_KEY]["members"]:
        if member["kind"] == MEMBER_BOOK:
            roots.update(member["roots"])
        else:
            roots.add(member["root"])
    return frozenset(roots)


def _member_trials(state: LedgerState, hypothesis_id: str) -> list[tuple[str, Mapping[str, Any]]]:
    """(run_id, begin) of every trial begin under the read's hypothesis id, in ledger order."""
    return [
        (run_id, begin)
        for run_id, begin in state.begun.items()
        if begin["kind"] == _TRIAL and begin["hypothesis_id"] == hypothesis_id
    ]


def _read_view(state: LedgerState, j: int, record: Mapping[str, Any]) -> ConfirmationReadView:
    confirmation = record[CONFIRMATION_KEY]
    hyp_id = record["hypothesis_id"]
    open_runs = {
        run_id: (
            state.begin_sha256[run_id],
            begin["root"],
            date.fromisoformat(begin["first"]),
            date.fromisoformat(begin["last"]),
        )
        for run_id, begin in _member_trials(state, hyp_id)
        if run_id not in state.finished
    }
    first, last = confirmation["window"]
    return ConfirmationReadView(
        j=j,
        hypothesis_id=hyp_id,
        form=confirmation["form"],
        first=date.fromisoformat(first),
        last=date.fromisoformat(last),
        roots=read_roots(record),
        begun=j in state.confirm_begins,
        closed=j in state.confirm_verdicts,
        open_runs=open_runs,
    )


def confirmation_view(state: LedgerState) -> ConfirmationView:
    """The view of every registered read of a replayed ledger."""
    return ConfirmationView(
        reads={j: _read_view(state, j, record) for j, record in sorted(state.confirm_reads.items())}
    )


def load_confirmation_view(config: RegistryConfig) -> ConfirmationView:
    """Read, anchor-check, chain-verify and replay the ledger, then its confirmation view."""
    from pfb.registry.api import read_state

    return confirmation_view(read_state(config))


def confirmation_counts(state: LedgerState) -> dict[str, Any]:
    """The count of confirmation reads, apart from N: J reads registered (each index spent at
    registration), how many begun, with a verdict, with a passing member; the next index and the spent
    budget sum_{i <= J} alpha_i = J / (20 (J + 1)) as text."""
    reads = len(state.confirm_reads)
    return {
        "reads": reads,
        "begun": len(state.confirm_begins),
        "verdicts": len(state.confirm_verdicts),
        "passes": sum(1 for v in state.confirm_verdicts.values() if v.get("passed_members")),
        "next_j": reads + 1,
        "spent": fraction_text(Fraction(reads, SPENT_DENOMINATOR_FACTOR * (reads + 1))),
    }


@dataclass(frozen=True)
class RunRef:
    """One member trial run: status "begun" (open or crashed), "ok" or "failed"."""

    run_id: str
    root: str
    begin_sha256: str
    result_sha256: str | None
    status: str
    artifact_sha256: Mapping[str, str] | None


@dataclass(frozen=True)
class MemberRuns:
    index: int
    kind: str
    runs: tuple[RunRef, ...]


@dataclass(frozen=True)
class ReadRuns:
    j: int
    record: Mapping[str, Any]
    begin: Mapping[str, Any] | None
    verdict: Mapping[str, Any] | None
    members: tuple[MemberRuns, ...]


def _single_index(members: list[Mapping[str, Any]], begin: Mapping[str, Any]) -> int | None:
    from pfb.registry.chain import canonical_bytes

    mine = (begin["strategy_sha256"], begin["root"], canonical_bytes(begin["params"]))
    for index, member in enumerate(members):
        if (member["strategy_sha256"], member["root"], canonical_bytes(member["params"])) == mine:
            return index
    return None


def _run_ref(state: LedgerState, run_id: str, begin: Mapping[str, Any]) -> RunRef:
    result = state.results.get(run_id)
    shas = result.get(_ARTIFACT_SHA_KEY) if result is not None else None
    return RunRef(
        run_id=run_id,
        root=begin["root"],
        begin_sha256=state.begin_sha256[run_id],
        result_sha256=state.result_sha256.get(run_id) if result is not None else None,
        status=_STATUS_BEGUN if result is None else str(result["status"]),
        artifact_sha256=dict(shas) if isinstance(shas, dict) else None,
    )


def read_runs(state: LedgerState, j: int) -> ReadRuns:
    """Read j's record, begin, verdict and its member runs in member order (a book: one member holding every
    member trial of the book, in ledger order). BadRequest when j is not registered."""
    record = state.confirm_reads.get(j)
    if record is None:
        raise BadRequest(f"confirmation read {j} is not registered")
    members = list(record[CONFIRMATION_KEY]["members"])
    trials = _member_trials(state, record["hypothesis_id"])
    if members and members[0]["kind"] == MEMBER_BOOK:
        refs = tuple(_run_ref(state, run_id, begin) for run_id, begin in trials)
        grouped = (MemberRuns(index=0, kind=MEMBER_BOOK, runs=refs),)
    else:
        buckets: list[list[RunRef]] = [[] for _ in members]
        for run_id, begin in trials:
            index = _single_index(members, begin)
            if index is not None:
                buckets[index].append(_run_ref(state, run_id, begin))
        grouped = tuple(
            MemberRuns(index=i, kind=MEMBER_SINGLE, runs=tuple(refs)) for i, refs in enumerate(buckets)
        )
    return ReadRuns(
        j=j,
        record=record,
        begin=state.confirm_begins.get(j),
        verdict=state.confirm_verdicts.get(j),
        members=grouped,
    )
