"""The optional [confirmation] table of a schema-2 or schema-3 hypothesis file.

    [confirmation]
    form = "e"                     # "e" (R4-e, betting) or "t" (R4-t, studentized); one form per read (R9)
    window = { first = 2027-03-09, last = 2027-09-06 }   # W whole: the file's one [[window]] (every book
                                                          # member window)
    studies = [{ source = "...", sample_last = 2026-06-30 }]  # [] needs studies_none_reason
    studies_none_reason = ""
    conditions = []                # this build: none

    [confirmation.betting]         # form e only
    l_cents = 60000                # the bound L on one trade date's loss
    l_note = "..."                 # how L was derived
    stop_loss_cents = ...          # the four components: all four or none
    max_trades_per_day = ...
    gap_allowance_cents = ...
    stressed_cost_cents = ...
    s_runs = ["trial-..."]         # discovery runs measuring s; [] needs s_reason (the R8 track)
    s_reason = ""

Any fault is ConfirmationInvalid (a HypothesisInvalid). The parse binds only the table's own shape; the
rules that need the rest of the file, the ledger or the window table are registration's (pfb.registry.
confirmreg) and replay's (pfb.registry.confirmrec).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from pfb.registry.confirmkeys import FORM_E, FORM_T, FORMS, LOSS_COMPONENT_KEYS
from pfb.registry.errors import ConfirmationInvalid, LossBoundInvalid
from pfb.registry.inputs import iso_date

CONFIRMATION_TABLE = "confirmation"
TABLE_KEYS = frozenset({"form", "window", "studies", "studies_none_reason", "conditions"})
OPTIONAL_TABLE_KEYS = frozenset({"betting"})
WINDOW_KEYS = frozenset({"first", "last"})
STUDY_KEYS = frozenset({"source", "sample_last"})
BETTING_REQUIRED = frozenset({"l_cents", "l_note", "s_runs", "s_reason"})
BETTING_KEYS = BETTING_REQUIRED | frozenset(LOSS_COMPONENT_KEYS)


@dataclass(frozen=True)
class StudyDecl:
    source: str
    sample_last: str


@dataclass(frozen=True)
class BettingDecl:
    l_cents: int
    l_note: str
    stop_loss_cents: int | None
    max_trades_per_day: int | None
    gap_allowance_cents: int | None
    stressed_cost_cents: int | None
    s_runs: tuple[str, ...]
    s_reason: str

    def components(self) -> tuple[int | None, ...]:
        return (
            self.stop_loss_cents,
            self.max_trades_per_day,
            self.gap_allowance_cents,
            self.stressed_cost_cents,
        )


@dataclass(frozen=True)
class ConfirmationDecl:
    form: str
    first: str
    last: str
    studies: tuple[StudyDecl, ...]
    studies_none_reason: str
    conditions: tuple[str, ...]
    betting: BettingDecl | None


def _text(value: object, what: str, *, empty_ok: bool = False) -> str:
    if not isinstance(value, str) or (not empty_ok and not value.strip()):
        raise ConfirmationInvalid(f"{what} must be a {'' if empty_ok else 'non-empty '}string")
    return value


def _int(value: object, what: str, minimum: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        raise ConfirmationInvalid(f"{what} must be an integer >= {minimum}")
    return value


def _keys(raw: object, required: frozenset[str], optional: frozenset[str], what: str) -> Mapping[str, Any]:
    if not isinstance(raw, dict):
        raise ConfirmationInvalid(f"{what} must be a table")
    missing, extra = sorted(required - set(raw)), sorted(set(raw) - required - optional)
    if missing or extra:
        raise ConfirmationInvalid(f"{what}: keys missing {missing}, extra {extra}")
    return raw


def _window(raw: object, where: str) -> tuple[str, str]:
    table = _keys(raw, WINDOW_KEYS, frozenset(), f"{where}: confirmation.window")
    first = iso_date(table["first"], f"{where}: confirmation.window.first", ConfirmationInvalid)
    last = iso_date(table["last"], f"{where}: confirmation.window.last", ConfirmationInvalid)
    if first > last:
        raise ConfirmationInvalid(f"{where}: confirmation.window first {first} is after last {last}")
    return first, last


def _studies(raw: object, none_reason: str, where: str) -> tuple[StudyDecl, ...]:
    if not isinstance(raw, list):
        raise ConfirmationInvalid(f"{where}: confirmation.studies must be a list of tables")
    out: list[StudyDecl] = []
    for i, item in enumerate(raw):
        what = f"{where}: confirmation.studies[{i}]"
        table = _keys(item, STUDY_KEYS, frozenset(), what)
        out.append(
            StudyDecl(
                source=_text(table["source"], f"{what}.source"),
                sample_last=iso_date(table["sample_last"], f"{what}.sample_last", ConfirmationInvalid),
            )
        )
    if bool(out) == bool(none_reason.strip()):
        raise ConfirmationInvalid(
            f"{where}: studies_none_reason is non-empty exactly when confirmation.studies is [] (R6(b))"
        )
    return tuple(out)


def _betting(raw: object, where: str) -> BettingDecl:
    what = f"{where}: confirmation.betting"
    table = _keys(raw, BETTING_REQUIRED, frozenset(LOSS_COMPONENT_KEYS), what)
    declared = [key for key in LOSS_COMPONENT_KEYS if key in table]
    if declared and len(declared) != len(LOSS_COMPONENT_KEYS):
        raise LossBoundInvalid(
            f"{what}: the loss bound components {list(LOSS_COMPONENT_KEYS)} are declared all four or none "
            f"(LossComponentsIncomplete); got {declared}"
        )
    components = {
        key: _int(table[key], f"{what}.{key}", 0) if key in table else None for key in LOSS_COMPONENT_KEYS
    }
    s_runs = table["s_runs"]
    if not isinstance(s_runs, list) or not all(isinstance(r, str) and r for r in s_runs):
        raise ConfirmationInvalid(f"{what}.s_runs must be a list of run ids")
    if len(set(s_runs)) != len(s_runs):
        raise ConfirmationInvalid(f"{what}.s_runs repeats a run id")
    s_reason = _text(table["s_reason"], f"{what}.s_reason", empty_ok=True)
    if bool(s_runs) == bool(s_reason.strip()):
        raise ConfirmationInvalid(f"{what}: s_reason is non-empty exactly when s_runs is [] (the R8 track)")
    return BettingDecl(
        l_cents=_int(table["l_cents"], f"{what}.l_cents", 1),
        l_note=_text(table["l_note"], f"{what}.l_note"),
        stop_loss_cents=components["stop_loss_cents"],
        max_trades_per_day=components["max_trades_per_day"],
        gap_allowance_cents=components["gap_allowance_cents"],
        stressed_cost_cents=components["stressed_cost_cents"],
        s_runs=tuple(s_runs),
        s_reason=s_reason,
    )


def parse_confirmation(raw: object, where: str) -> ConfirmationDecl:
    """The [confirmation] table of a hypothesis file (ConfirmationInvalid on any fault)."""
    table = _keys(raw, TABLE_KEYS, OPTIONAL_TABLE_KEYS, f"{where}: [confirmation]")
    form = table["form"]
    if form not in FORMS:
        raise ConfirmationInvalid(f"{where}: confirmation.form must be one of {list(FORMS)} (one form, R9)")
    first, last = _window(table["window"], where)
    none_reason = _text(table["studies_none_reason"], f"{where}: studies_none_reason", empty_ok=True)
    studies = _studies(table["studies"], none_reason, where)
    if table["conditions"] != []:
        raise ConfirmationInvalid(f"{where}: confirmation.conditions must be [] in this build")
    has_betting = "betting" in table
    if has_betting != (form == FORM_E):
        raise ConfirmationInvalid(
            f"{where}: [confirmation.betting] is declared for form {FORM_E!r} only, and form "
            f"{FORM_E!r} needs it (form {FORM_T!r} has none)"
        )
    return ConfirmationDecl(
        form=form,
        first=first,
        last=last,
        studies=studies,
        studies_none_reason=none_reason,
        conditions=(),
        betting=_betting(table["betting"], where) if has_betting else None,
    )
