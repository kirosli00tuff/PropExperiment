"""Registration, begin and verdict appends of a confirmation read.

register_confirmation appends a confirm_read record (N unchanged) for a schema-2 or schema-3 file carrying
[confirmation]: the file's ordinary pre-lock checks (api.hypothesis_prelock, bookreg.book_prelock; unchanged),
then INSIDE the ledger lock upstream in sync, j = registered reads + 1 and every derived figure (R5 in place
of the global-N power check) by confirmrec.derive_confirmation; replay of the whole ledger with the new record
makes every registration check before a byte is written. The window and data refusals need the gateway and the
designated window table and are pfb.runner.confirm's.

append_confirm_begin / append_confirm_verdict append the other two kinds (N unchanged); replay refuses them by
their named classes (BeginTooEarly writes nothing). confirm_code_sha256 and verdict_script_sha256 are the two
pins a read registers.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pfb.registry.api import (
    HypothesisFacts,
    RegistryConfig,
    _common,  # pyright: ignore[reportPrivateUsage]
    _state,  # pyright: ignore[reportPrivateUsage]
    _validate,  # pyright: ignore[reportPrivateUsage]
    dry_append,
    hypothesis_prelock,
    ledger_anchor,
)
from pfb.registry.bookfile import BookHypothesis
from pfb.registry.bookreg import book_prelock
from pfb.registry.chain import LedgerLine, locked_append, sha256_hex
from pfb.registry.codehash import CODE_SUFFIX, PFB_SRC, SEPARATOR
from pfb.registry.confirmdecl import ConfirmationDecl
from pfb.registry.confirmkeys import (
    CALENDAR_KEY,
    CONFIRM_BEGIN,
    CONFIRM_READ,
    CONFIRM_VERDICT,
    CONFIRMATION_KEY,
    VERDICT_BODY_KEYS,
    read_line_key,
)
from pfb.registry.confirmrec import BETTING_INPUT_KEYS, derive_confirmation
from pfb.registry.confirmview import (  # re-exported: the the registry's seam
    MemberRuns,
    ReadRuns,
    RunRef,
    ct_date_of_utc,
    fraction_text,
    parse_fraction,
    read_roots,
    read_runs,
)
from pfb.registry.errors import BadRequest, ReadNotRegistered, RegistryError
from pfb.registry.hypfile import load_hypothesis
from pfb.registry.records import BOOK_KEY, LedgerState
from pfb.registry.sync import require_synced

CONFIRM_CODE_ROOT = PFB_SRC
# the one pinned code hash covers these, relative to CONFIRM_CODE_ROOT (a directory: every *.py
# under it, recursively; one that does not exist yet contributes nothing).
# plus the book verdict's pool_daily (analysis/book_gate.py) and derived_power / member_index
# (registry/bookfile.py).
CONFIRM_CODE_PATHS = (
    "confirm", "book", "metrics/stats.py", "analysis/power.py", "analysis/book_gate.py",
    "registry/bookfile.py",
)  # fmt: skip
VERDICT_SCRIPT_REL = "scripts/confirm_verdict.py"
Builder = Callable[[tuple[LedgerLine, ...]], dict[str, Any]]


@dataclass(frozen=True)
class ConfirmationContext:
    """What registration needs from outside the registry (pfb.runner.confirm resolves it)."""

    designated_id: str
    designated_first: str
    designated_sha256: str
    lineage_last_read: str
    gap_trade_dates: int
    verdict_script_sha256: str
    confirm_code_sha256: str
    cap_units: int | None = None  # a book read's cap in micro units (pfb.runner.confirm resolves it)
    units: tuple[int, ...] | None = None  # a book read's units per contract, member order (instruments)
    w_trade_dates: int | None = None  # W's trade dates (the calendars' fewest over the groups); form e
    # W's calendar digest (pfb.confirm.calendar_digest.WindowCalendar.to_json())
    calendar: Mapping[str, Any] | None = None


# ------------------------------------------------------------------------------------------ pins ----
def _confirm_code_files(code_root: Path) -> list[tuple[str, Path]]:
    root = code_root.resolve()
    named: dict[str, Path] = {}
    for rel in CONFIRM_CODE_PATHS:
        target = root / rel
        paths = sorted(target.rglob(f"*{CODE_SUFFIX}")) if target.is_dir() else [target]
        for path in paths:
            if path.is_file():
                named[path.relative_to(root.parent).as_posix()] = path
    return sorted(named.items())


def confirm_code_sha256(code_root: Path = CONFIRM_CODE_ROOT) -> str:
    """sha256 over the files of CONFIRM_CODE_PATHS in codehash's canonical form (name relative to the code
    root's parent, NUL, byte length, NUL, bytes; sorted by name). BadRequest when none exists."""
    files = _confirm_code_files(code_root)
    if not files:
        raise BadRequest(f"no confirmation code file under {code_root.name!r}")
    digest = hashlib.sha256()
    for name, path in files:
        data = path.read_bytes()
        digest.update(name.encode("utf-8") + SEPARATOR + str(len(data)).encode("ascii") + SEPARATOR + data)
    return digest.hexdigest()


def verdict_script_sha256(repo_root: Path) -> str:
    """sha256 of scripts/confirm_verdict.py's bytes (BadRequest when it does not exist)."""
    path = repo_root / VERDICT_SCRIPT_REL
    if not path.is_file():
        raise BadRequest(f"{VERDICT_SCRIPT_REL} does not exist: a read pins the verdict script")
    return sha256_hex(path.read_bytes())


# -------------------------------------------------------------------------------- registration ----
def confirmation_inputs(decl: ConfirmationDecl, context: ConfirmationContext) -> dict[str, Any]:
    """derive_confirmation's inputs from the file's [confirmation] and the resolved context."""
    betting = decl.betting
    betting_in = None
    if betting is not None:
        values = (
            betting.l_cents,
            betting.l_note,
            *betting.components(),
            list(betting.s_runs),
            betting.s_reason,
        )
        betting_in = dict(zip(BETTING_INPUT_KEYS, values, strict=True))
    return {
        "form": decl.form,
        "window": [decl.first, decl.last],
        "studies": [{"source": s.source, "sample_last": s.sample_last} for s in decl.studies],
        "studies_none_reason": decl.studies_none_reason,
        "verdict_script_sha256": context.verdict_script_sha256,
        "confirm_code_sha256": context.confirm_code_sha256,
        CALENDAR_KEY: None if context.calendar is None else dict(context.calendar),
        "betting_in": betting_in,
        "w_trade_dates": context.w_trade_dates,
        "r6_in": {
            "lineage_last_read": context.lineage_last_read,
            "gap_trade_dates": context.gap_trade_dates,
            "designated": {
                "id": context.designated_id,
                "first_trade_date": context.designated_first,
                "sha256": context.designated_sha256,
            },
        },
    }


def _prelock(
    path: Path, config: RegistryConfig, facts: HypothesisFacts | Sequence[HypothesisFacts]
) -> tuple[Any, dict[str, Any], int | None]:
    """(parsed file, record body without power, schema-2 SPEC contracts) by the file's own pre-lock checks."""
    hyp_path = path if path.is_absolute() else config.repo_root / path
    parsed = load_hypothesis(hyp_path)
    if parsed.confirmation is None:
        raise BadRequest(f"{path.name} declares no [confirmation]: register it as a hypothesis")
    if isinstance(parsed, BookHypothesis):
        listed = [facts] if isinstance(facts, HypothesisFacts) else list(facts)
        book, body = book_prelock(hyp_path, config, listed)
        return book, body, None
    if not isinstance(facts, HypothesisFacts):
        raise BadRequest(f"{path.name} is a schema-2 file: one HypothesisFacts")
    hyp, body = hypothesis_prelock(hyp_path, config, facts)
    return hyp, {**body, BOOK_KEY: None}, facts.spec_contracts


def _builder(
    path: Path,
    config: RegistryConfig,
    facts: HypothesisFacts | Sequence[HypothesisFacts],
    context: ConfirmationContext,
) -> Builder:
    hyp, body, contracts = _prelock(path, config, facts)
    inputs = confirmation_inputs(hyp.confirmation, context)
    where = f"confirmation read {hyp.id!r}"

    def build(lines: tuple[LedgerLine, ...]) -> dict[str, Any]:
        state = _state(lines)
        require_synced(state, config.pe_root)
        common = _common(CONFIRM_READ, state, 0)
        confirmation, power = derive_confirmation(
            body,
            hyp.power.to_json(),
            inputs,
            j=len(state.confirm_reads) + 1,
            n_used=state.n + hyp.budget,
            registered_on=ct_date_of_utc(common["time_utc"]),
            contracts=contracts,
            where=where,
            cap_units=context.cap_units,
            units=context.units,
        )
        return {**common, **body, "power": power, CONFIRMATION_KEY: confirmation}

    return build


def register_confirmation(
    path: Path,
    config: RegistryConfig,
    facts: HypothesisFacts | Sequence[HypothesisFacts],
    context: ConfirmationContext,
) -> LedgerLine:
    """Append the confirm_read record of read j (index spent here, N unchanged); the first refusal raised."""
    build = _builder(path, config, facts, context)
    return locked_append(config.registry_path, build, _validate, anchor=ledger_anchor(config))


def confirmation_refusals(
    path: Path,
    config: RegistryConfig,
    facts: HypothesisFacts | Sequence[HypothesisFacts],
    context: ConfirmationContext,
) -> list[RegistryError]:
    """register_confirmation's refusal (at most one), nothing appended (`--dry-run`)."""
    try:
        dry_append(config, _builder(path, config, facts, context))
    except RegistryError as exc:
        return [exc]
    return []


# ----------------------------------------------------------------------------- begin, verdict ----
def begin_body(state: LedgerState, j: int) -> dict[str, Any]:
    """The confirm_begin body of read j from the ledger state (ReadNotRegistered when j has none)."""
    read = state.confirm_reads.get(j)
    if read is None:
        raise ReadNotRegistered(f"confirmation read {j!r} is not registered")
    conf = read[CONFIRMATION_KEY]
    return {
        "j": j,
        "hypothesis_id": read["hypothesis_id"],
        "read_sha256": state.confirm_line_sha256[read_line_key(j)],
        "window": list(conf["window"]),
        "roots": list(read["roots"]),
        "designated_sha256": conf["r6"]["designated"]["sha256"],
    }


def append_confirm_begin(config: RegistryConfig, j: int) -> LedgerLine:
    """Append read j's confirm_begin (N unchanged): from here W is spent for good for every root."""

    def build(lines: tuple[LedgerLine, ...]) -> dict[str, Any]:
        state = _state(lines)
        return {**_common(CONFIRM_BEGIN, state, 0), **begin_body(state, j)}

    return locked_append(config.registry_path, build, _validate, anchor=ledger_anchor(config))


def append_confirm_verdict(config: RegistryConfig, body: Mapping[str, Any]) -> LedgerLine:
    """Append a confirm_verdict (N unchanged); body holds exactly the verdict keys (BadRequest otherwise)."""
    if set(body) != VERDICT_BODY_KEYS:
        raise BadRequest(f"a verdict body holds exactly {sorted(VERDICT_BODY_KEYS)}")
    fixed = dict(body)

    def build(lines: tuple[LedgerLine, ...]) -> dict[str, Any]:
        return {**_common(CONFIRM_VERDICT, _state(lines), 0), **fixed}

    return locked_append(config.registry_path, build, _validate, anchor=ledger_anchor(config))


__all__ = [
    "CONFIRM_CODE_PATHS", "CONFIRM_CODE_ROOT", "ConfirmationContext", "MemberRuns", "ReadRuns", "RunRef",
    "append_confirm_begin", "append_confirm_verdict", "begin_body", "confirm_code_sha256",
    "confirmation_inputs", "confirmation_refusals", "ct_date_of_utc", "fraction_text", "parse_fraction",
    "read_roots", "read_runs", "register_confirmation", "verdict_script_sha256",
]  # fmt: skip
