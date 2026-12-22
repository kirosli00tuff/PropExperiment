"""Replay of the confirmation record kinds (rules R1-R9, docs/TRIALS.md section 9).

records.py dispatches confirm_read, confirm_begin and confirm_verdict here (lazily: this module imports
records) and calls `check_member_trial` / `member_begin_power` for a trial whose hypothesis record is a
confirm_read, and `check_book_correlation` for a book record carrying [book.correlation].

A confirm_read IS the hypothesis record of the read's member trials: every hypothesis rule binds it except
the global-N power check, replaced by R5 (the pfb.confirm functions). `derive_confirmation` computes every
derived figure of the record's "confirmation" and "power" objects from its inputs; registration
(pfb.registry.confirmreg) builds the record with it and replay recomputes it and refuses any difference
(ChainBroken). None of the three kinds adds to N (R7): N moves only through the member trials' begins.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from fractions import Fraction
from typing import Any

from pfb.confirm import errors as cerr
from pfb.confirm.betting import LossBoundDerivation, register_betting
from pfb.confirm.errors import ConfirmError
from pfb.confirm.levels import alpha_j, member_level, pass_threshold, r4t_member_threshold
from pfb.confirm.power import r4e_min_edge, r4t_min_edge
from pfb.confirm.power import require_power as require_r5
from pfb.confirm.studentized import check_r4t_registration
from pfb.registry.bookfile import (
    CORRELATION_SOURCE_KEY,
    is_book_record,
    member_index,
    windows_share_a_day,
)
from pfb.registry.chain import canonical_bytes
from pfb.registry.confirmcal import check_calendar
from pfb.registry.confirmkeys import (
    CALENDAR_KEY,
    CAP_UNITS_KEY,
    CLOSED_BY_CLOSE_OPEN,
    CONFIRMATION_KEY,
    CONFIRMATION_KEYS,
    FORM_T,
    GUARD_TEXT,
    LOSS_COMPONENT_KEYS,
    MEMBER_BOOK,
    MEMBER_SINGLE,
    MIN_GAP_TRADE_DATES,
    OUTCOME_PASS,
    OUTCOMES,
    STAT_KEYS,
    STATUS_MEMBER_OK,
    STATUS_NEVER_BEGUN,
    STATUS_RUN_FAILED,
    STATUS_RUN_OPEN,
    UNITS_KEY,
    VERDICT_MEMBER_KEYS,
    begin_line_key,
    read_line_key,
    verdict_line_key,
)
from pfb.registry.confirmr5 import check_r5, recorded_f
from pfb.registry.confirmview import ct_date_of_utc, fraction_text
from pfb.registry.errors import (
    AlreadyBegun,
    BeginTooEarly,
    ChainBroken,
    CodeChanged,
    ConfirmationClosed,
    ConfirmationFormRefused,
    ConfirmationInvalid,
    ConfirmationNotBegun,
    ConfirmationRerun,
    ConfirmationUnderpowered,
    CorrelationSourceInvalid,
    FactorUnavailable,
    LineageTooClose,
    LossBoundInvalid,
    ReadNotRegistered,
    RegistryError,
    UndeclaredConfiguration,
    VerdictExists,
    VerdictInvalid,
    WindowAlreadyRead,
    WindowNotDesignated,
    WindowStarted,
)
from pfb.registry.inputs import SHA_RE
from pfb.registry.powercheck import POWER_INPUTS, power_at, window_days, window_years
from pfb.registry.records import (
    ARTIFACT_SHA_KEY,
    CODE_KEY,
    ENGINE_CHECK,
    PURPOSE_STORED,
    STATUS_FAILED,
    STATUS_OK,
    TRIAL,
    _Replay,  # pyright: ignore[reportPrivateUsage]
    line_sha256,
    realized_power_figures,
)

EXPECTED_TRADES_DAYS = 1461  # n_W = trades_per_year x days(W) x 4 / 1461 (365.25 days a year, exact)
EXPECTED_TRADES_YEARS = 4
_FORM_CODES = frozenset({cerr.R4T_OUTSIDE_REGION, cerr.R4T_TRADES_BELOW_FLOOR})
_LOSS_CODES = frozenset(
    {cerr.LOSS_BOUND_BELOW_SIX_SD, cerr.LOSS_BOUND_BELOW_COMPONENTS, cerr.LOSS_COMPONENTS_INCOMPLETE}
)
_F_CODES = frozenset({cerr.F_OUTSIDE_GRID, cerr.F_ABOVE_TWO})
# The inputs of a "confirmation" object (everything else in it is derived by derive_confirmation).
INPUT_KEYS = ("form", "window", "studies", "studies_none_reason", "verdict_script_sha256",
              "confirm_code_sha256", CALENDAR_KEY)  # fmt: skip
BETTING_INPUT_KEYS = ("l_cents", "l_note", *LOSS_COMPONENT_KEYS, "s_runs", "s_reason")
R6_INPUT_KEYS = ("lineage_last_read", "gap_trade_dates", "designated")
# what every member trial of a read shares with the read's first member begin; no flag lifts it.
MEMBER_PINNED_KEYS = (CODE_KEY, "instruments_sha256")
MEMBER_CODE_PINNED = "a confirmation read cannot change code after its first member ran"


@dataclass
class ConfirmReplay:
    reads: dict[int, Mapping[str, Any]] = field(default_factory=dict)
    begins: dict[int, Mapping[str, Any]] = field(default_factory=dict)
    verdicts: dict[int, Mapping[str, Any]] = field(default_factory=dict)
    line_sha: dict[str, str] = field(default_factory=dict)


def _cr(state: _Replay) -> ConfirmReplay:
    if state.confirm is None:
        state.confirm = ConfirmReplay()
    return state.confirm


def state_fields(cr: ConfirmReplay) -> dict[str, Any]:
    """The LedgerState fields of the replayed confirmation records."""
    return {
        "confirm_reads": dict(cr.reads),
        "confirm_begins": dict(cr.begins),
        "confirm_verdicts": dict(cr.verdicts),
        "confirm_line_sha256": dict(cr.line_sha),
    }


def confirm_call[T](fn: Callable[[], T], where: str) -> T:
    """Run a pfb.confirm function; its ConfirmError is re-raised as the registry class of its code (code in
    text)."""
    try:
        return fn()
    except ConfirmError as exc:
        text = f"{where}: {exc.code}: {exc.reason}"
        if exc.code in _FORM_CODES:
            raise ConfirmationFormRefused(text) from exc
        if exc.code in _LOSS_CODES:
            raise LossBoundInvalid(text) from exc
        if exc.code in _F_CODES:
            raise FactorUnavailable(text) from exc
        if exc.code == cerr.R5_POWER_SHORT:
            raise ConfirmationUnderpowered(text) from exc
        raise ConfirmationInvalid(text) from exc


# ------------------------------------------------------------------------------- derived figures ----
def expected_trades(trades_per_year: object, window: Sequence[str]) -> Fraction:
    """n_W per member, exact: Fraction(repr(float(trades_per_year))) x days(W) x 4 / 1461."""
    rate = Fraction(repr(float(trades_per_year)))  # type: ignore[arg-type]
    return rate * window_days(window) * EXPECTED_TRADES_YEARS / EXPECTED_TRADES_DAYS


def positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def units_ok(units: object, members: int) -> bool:
    """a list (or tuple) of one int > 0 per book member."""
    if not isinstance(units, list | tuple):
        return False
    listed: list[object] = list(units)  # pyright: ignore[reportUnknownArgumentType]
    return len(listed) == members and all(positive_int(u) for u in listed)


def _members(
    hyp: Mapping[str, Any], contracts: int | None, cap_units: object, units: object = None
) -> list[dict[str, Any]]:
    """Schema 2: one member per (root, grid point), roots-major then grid-product order (grid names
    sorted); a book: one member of every book root (k = 1) with its registered cap and its
    book members' units per contract."""
    if is_book_record(hyp):
        count = len(hyp["book"]["members"])
        if not positive_int(cap_units):
            raise ConfirmationInvalid(
                f"a book read registers its cap: {CAP_UNITS_KEY} {cap_units!r} must be an int > 0 "
                "(micro units)"
            )
        if not units_ok(units, count) or not isinstance(units, list | tuple):
            raise ConfirmationInvalid(
                f"a book read registers its {UNITS_KEY}: {units!r} must hold one int > 0 (micro units a "
                f"contract) for each of its {count} members"
            )
        return [
            {
                "kind": MEMBER_BOOK,
                "roots": list(hyp["roots"]),
                "members": count,
                CAP_UNITS_KEY: cap_units,
                UNITS_KEY: list(units),  # pyright: ignore[reportUnknownArgumentType]
            }
        ]
    if cap_units is not None or units is not None:
        raise ConfirmationInvalid(
            f"a schema-2 read carries no {CAP_UNITS_KEY} or {UNITS_KEY} (only a book has a plan cap)"
        )
    if contracts is None or isinstance(contracts, bool) or not isinstance(contracts, int) or contracts < 1:
        raise ConfirmationInvalid("a schema-2 read's members carry the SPEC's contracts (an int >= 1)")
    names = sorted(hyp["grid"])
    return [
        {
            "kind": MEMBER_SINGLE,
            "strategy_path": hyp["strategy_path"],
            "strategy_sha256": hyp["strategy_sha256"],
            "root": root,
            "params": dict(zip(names, values, strict=True)),
            "contracts": contracts,
        }
        for root in hyp["roots"]
        for values in itertools.product(*(hyp["grid"][n] for n in names))
    ]


def _weekdays_in(window: Sequence[str]) -> int:
    """Weekdays from W's first to its last date, both included (a trade-date count never exceeds it)."""
    first, last = (date.fromisoformat(text) for text in window)
    return sum(1 for i in range((last - first).days + 1) if (first + timedelta(days=i)).weekday() < 5)


def _w_trade_dates(value: object, window: Sequence[str], where: str) -> int:
    """W's trade dates as registration counted them, an int from 1 to W's weekdays."""
    if not positive_int(value) or value > _weekdays_in(window):  # type: ignore[operator]
        raise ConfirmationInvalid(
            f"{where}: a form e read records W's trade dates as registration counts them: {value!r} must be "
            f"an int from 1 to W's {_weekdays_in(window)} weekdays"
        )
    assert isinstance(value, int)
    return value


def _form_figures(
    form: str, j: int, k: int, power: Mapping[str, Any], window: Sequence[str], n_w: Fraction,
    betting_in: Mapping[str, Any] | None, where: str, w_trade_dates: object = None,
    replay: tuple[bool, Fraction | None] = (False, None),
) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any]]:  # fmt: skip
    """(pass_rule, betting, r5) of one form, R5 refused when short (the pfb.confirm functions). replay: (True,
    f) skips that refusal (confirmr5 decides) and uses f, when given, in place of the f table."""
    replaying, f_given = replay
    target, sd = int(power["target_edge_cents"]), int(power["trade_sd_cents"])
    if form == FORM_T:
        if betting_in is not None:
            raise ConfirmationInvalid(f"{where}: form t has no betting inputs")
        floor = confirm_call(lambda: check_r4t_registration(j, k, n_w), where)
        res = confirm_call(
            lambda: r4t_min_edge(
                j=j, k=k, trades_per_year=float(power["trades_per_year"]), trade_sd_cents=sd,
                years=window_years([window]), target_edge_cents=target,
                trade_skew=float(power["trade_skew"]), trade_kurtosis=float(power["trade_kurtosis"]),
            ),
            where,
        )  # fmt: skip
        if not replaying:
            confirm_call(lambda: require_r5(res), where)
        rule = {
            "p_max": fraction_text(r4t_member_threshold(j, k)),
            "guard": GUARD_TEXT,
            "floor_trades": floor,
        }
        r5 = {"t_conf": res.t_conf, "z_conf": res.z_conf, "k_a": res.k_a, "days": res.days,
              "min_edge_cents": res.min_edge_cents}  # fmt: skip
        return rule, None, {**r5, "target_edge_cents": target, "passed": res.passed}
    if betting_in is None:
        raise ConfirmationInvalid(f"{where}: form e needs its betting inputs")
    l_cents = betting_in["l_cents"]
    dates = _w_trade_dates(w_trade_dates, window, where)
    derivation = LossBoundDerivation(betting_in["l_note"], *(betting_in[key] for key in LOSS_COMPONENT_KEYS))
    lam = confirm_call(lambda: register_betting(target, sd, l_cents, derivation), where)
    res_e = confirm_call(
        lambda: r4e_min_edge(
            j=j,
            k=k,
            mu_cents=target,
            s_cents=sd,
            l_cents=l_cents,
            expected_trades=n_w,
            trade_dates=dates,
            f=f_given,
        ),
        where,
    )
    if not replaying:
        confirm_call(lambda: require_r5(res_e), where)
    betting = {
        "mu_cents": target, "s_cents": sd, **{key: betting_in[key] for key in BETTING_INPUT_KEYS},
        "lam_num": lam.lam_num, "lam_den": lam.lam_den, "lam_branch": lam.branch,
    }  # fmt: skip
    r5 = {
        "t_e": res_e.t_e, "f": fraction_text(res_e.f), "f_table_sha256": f_table_of(f_given),
        "loss_ratio": fraction_text(res_e.loss_ratio), "required_ratio": res_e.required_ratio,
        "min_edge_cents": res_e.min_edge_cents, "target_edge_cents": target, "passed": res_e.passed,
        "trade_dates": dates,
    }  # fmt: skip
    return {"threshold": pass_threshold(j, k)}, betting, r5


def f_table_of(f_given: Fraction | None) -> str | None:
    """r5.f_table_sha256: the table in force (registration, or a replay looking f up again); a replay that
    was handed the recorded f keeps the recorded sha (set by confirm_read)."""
    from pfb.confirm.power import live_f_table_sha256

    return live_f_table_sha256() if f_given is None else None


def derive_confirmation(
    hyp: Mapping[str, Any], power_inputs: Mapping[str, Any], inputs: Mapping[str, Any], *, j: int,
    n_used: int, registered_on: date, contracts: int | None, where: str, cap_units: object = None,
    units: object = None, replay: tuple[bool, Fraction | None] = (False, None),
) -> tuple[dict[str, Any], dict[str, Any]]:  # fmt: skip
    """The record's "confirmation" and "power" objects from the hypothesis fields, the [power] inputs and
    the confirmation inputs (INPUT_KEYS, "betting_in", "r6_in"); a book's registered cap_units and units
    (inputs, like a schema-2 read's contracts). Refuses with the named classes. replay: _form_figures'."""
    window = list(inputs["window"])
    check_calendar(inputs[CALENDAR_KEY], where)
    try:
        members = _members(hyp, contracts, cap_units, units)
    except ConfirmationInvalid as exc:
        raise ConfirmationInvalid(f"{where}: {exc}") from exc
    k = len(members)
    if not is_book_record(hyp) and k != hyp["budget"]:
        raise ConfirmationInvalid(f"{where}: budget {hyp['budget']} must equal k = roots x grid points = {k}")
    n_w = expected_trades(power_inputs["trades_per_year"], window)
    pass_rule, betting, r5 = _form_figures(
        inputs["form"], j, k, power_inputs, window, n_w, inputs["betting_in"], where,
        inputs.get("w_trade_dates"), replay,
    )  # fmt: skip
    studies = [dict(s) for s in inputs["studies"]]
    r6_in = inputs["r6_in"]
    confirmation = {
        "j": j, "form": inputs["form"], "k": k, "window": window, "members": members,
        "level": fraction_text(alpha_j(j)), "member_level": fraction_text(member_level(j, k)),
        "expected_trades": fraction_text(n_w), "pass_rule": pass_rule, "betting": betting, "r5": r5,
        "studies": studies, "studies_none_reason": inputs["studies_none_reason"],
        "in_sample_replication": any(s["sample_last"] >= window[0] for s in studies), "conditions": [],
        "r6": {"strict_form": True, **{key: r6_in[key] for key in R6_INPUT_KEYS},
               "registered_on": registered_on.isoformat()},
        "verdict_script_sha256": inputs["verdict_script_sha256"],
        "confirm_code_sha256": inputs["confirm_code_sha256"], CALENDAR_KEY: inputs[CALENDAR_KEY],
    }  # fmt: skip
    alpha = power_at(power_inputs, [window], n_used)
    power = {
        **{key: power_inputs[key] for key in POWER_INPUTS},
        "years": window_years([window]),
        "n_used": n_used,
        "min_edge_cents": r5["min_edge_cents"],
        "min_edge_cents_alpha": alpha.min_edge_cents_alpha,
    }
    return confirmation, power


def inputs_of(confirmation: Mapping[str, Any]) -> dict[str, Any]:
    """The inputs of a recorded "confirmation" object (what derive_confirmation is fed in replay)."""
    betting, r5 = confirmation["betting"], confirmation["r5"]
    return {
        **{key: confirmation[key] for key in INPUT_KEYS},
        "betting_in": None if betting is None else {key: betting[key] for key in BETTING_INPUT_KEYS},
        "w_trade_dates": r5.get("trade_dates") if isinstance(r5, dict) else None,
        "r6_in": {key: confirmation["r6"][key] for key in R6_INPUT_KEYS},
    }


# ------------------------------------------------------------------------------------ confirm_read ----
def _shape(confirmation: object, where: str) -> Mapping[str, Any]:
    ok = isinstance(confirmation, dict) and set(confirmation) == CONFIRMATION_KEYS
    if not ok or not isinstance(confirmation.get("betting"), dict | None):  # type: ignore[union-attr]
        raise ChainBroken(f"{where}: confirmation holds exactly {sorted(CONFIRMATION_KEYS)}")
    assert isinstance(confirmation, dict)
    r6, window = confirmation["r6"], confirmation["window"]
    if not (isinstance(r6, dict) and isinstance(window, list) and len(window) == 2):
        raise ChainBroken(f"{where}: confirmation.r6 is an object and window [first, last]")
    for key in ("verdict_script_sha256", "confirm_code_sha256"):
        if not isinstance(confirmation[key], str) or not SHA_RE.fullmatch(confirmation[key]):
            raise ChainBroken(f"{where}: confirmation.{key} is not a sha256 (64 lowercase hex)")
    return confirmation


def _weekdays_between(a: date, b: date) -> int:
    """Weekdays strictly between a and b (a trade-date count never exceeds it)."""
    return sum(1 for i in range(1, (b - a).days) if (a + timedelta(days=i)).weekday() < 5)


def _check_window_rules(
    cr: ConfirmReplay, record: Mapping[str, Any], conf: Mapping[str, Any], where: str
) -> None:
    first, last = conf["window"]
    designated = conf["r6"]["designated"]
    if record["windows"] != [[first, last]]:
        raise ConfirmationInvalid(
            f"{where}: W {first}..{last} is the file's one window (every book member's)"
        )
    if not isinstance(designated, dict) or first < str(designated.get("first_trade_date")):
        raise WindowNotDesignated(f"{where}: W starts before the designated window's first trade date")
    # trade date D opens 17:00 CT the calendar day before D, so a CT date one day before W first is late.
    if (ct_date_of_utc(record["time_utc"]) + timedelta(days=1)).isoformat() >= first:
        raise WindowStarted(
            f"{where}: registered on or after the CT day before W's first date {first}, when its first "
            "trade date opens (17:00 CT the evening before; R6(e))"
        )
    for j, earlier in cr.reads.items():
        if windows_share_a_day([first, last], earlier[CONFIRMATION_KEY]["window"]):
            raise WindowAlreadyRead(f"{where}: W shares a day with read {j}'s window (R6(d), strict form)")


def _check_lineage(state: _Replay, conf: Mapping[str, Any], where: str) -> None:
    r6 = conf["r6"]
    lineage, gap = r6["lineage_last_read"], r6["gap_trade_dates"]
    if not isinstance(lineage, str) or isinstance(gap, bool) or not isinstance(gap, int):
        raise ChainBroken(f"{where}: r6.lineage_last_read is a date and gap_trade_dates an int")
    begun_last = max(
        (b["last"] for b in state.begun.values() if b["kind"] in (TRIAL, ENGINE_CHECK) and b["last"]),
        default="",
    )
    first = date.fromisoformat(conf["window"][0])
    if lineage < begun_last or gap < MIN_GAP_TRADE_DATES or not lineage < first.isoformat():
        raise LineageTooClose(
            f"{where}: lineage_last_read {lineage} (ledger's last {begun_last or 'none'}) with {gap} trade "
            f"dates before W; R6(c) needs >= {MIN_GAP_TRADE_DATES}"
        )
    if gap > _weekdays_between(date.fromisoformat(lineage), first):
        raise ChainBroken(f"{where}: gap_trade_dates {gap} exceeds the weekdays between lineage and W")


def _check_s_runs(state: _Replay, conf: Mapping[str, Any], where: str) -> None:
    betting = conf["betting"]
    if betting is None:
        return
    for run_id in betting["s_runs"]:
        begin, result = state.begun.get(run_id), state.results.get(run_id)
        realized = realized_power_figures(result["metrics"]) if result is not None else None
        if (
            begin is None
            or begin["kind"] not in (TRIAL, ENGINE_CHECK)
            or result is None
            or result["status"] != STATUS_OK
            or realized is None
            or realized[0] > int(betting["s_cents"])
        ):
            raise ConfirmationInvalid(
                f"{where}: s_runs names {run_id!r}, not an ok trial or engine_check result with a realized "
                f"trade_sd_cents <= s_cents {betting['s_cents']}"
            )


def _check_purpose(record: Mapping[str, Any], where: str) -> None:
    if record["purpose"] != PURPOSE_STORED["research"] or record["suite"].get("neighbourhood") is not False:
        raise ConfirmationInvalid(f"{where}: a confirmation read is purpose research with no neighbourhood")
    if is_book_record(record) and CORRELATION_SOURCE_KEY not in record["book"]:
        raise CorrelationSourceInvalid(f"{where}: a book in a confirmation read declares [book.correlation]")


def confirm_read(state: _Replay, record: Mapping[str, Any], where: str) -> int:
    cr = _cr(state)
    conf = _shape(record[CONFIRMATION_KEY], where)
    j = len(cr.reads) + 1
    if conf["j"] != j:
        raise ChainBroken(f"{where}: confirmation j {conf['j']!r} is not the next read index {j}")
    _check_purpose(record, where)
    state._register_hypothesis(record, where, global_power=False)  # pyright: ignore[reportPrivateUsage]
    _check_window_rules(cr, record, conf, where)
    _check_lineage(state, conf, where)
    _check_trade_dates(conf, where)
    is_book, is_t = is_book_record(record), conf["form"] == FORM_T
    contracts = None if is_book else _first_contracts(conf, where)
    cap_units = _book_cap_units(conf, where) if is_book else None
    units = _book_units(record, conf, where) if is_book else None
    derived = derive_confirmation(
        record, record["power"], inputs_of(conf), j=j, n_used=record["n_before"] + record["budget"],
        registered_on=ct_date_of_utc(record["time_utc"]), contracts=contracts, where=where,
        cap_units=cap_units, units=units, replay=(True, None if is_t else recorded_f(conf["r5"])),
    )  # fmt: skip
    if canonical_bytes(_replayed(derived, conf, record["power"], where)) != canonical_bytes(
        (conf, record["power"])
    ):
        raise ChainBroken(f"{where}: the confirmation or power figures differ from those recomputed")
    _check_s_runs(state, conf, where)
    cr.reads[j] = record
    cr.line_sha[read_line_key(j)] = line_sha256(record)
    return 0


def _replayed(
    derived: tuple[dict[str, Any], dict[str, Any]],
    conf: Mapping[str, Any],
    power: Mapping[str, Any],
    where: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The recomputed objects with the recorded r5 in place once it replays (confirmr5.check_r5);
    every other field is then compared byte for byte."""
    new_conf, new_power = derived
    new_r5 = dict(new_conf["r5"])
    if new_r5.get("f_table_sha256", "") is None:  # replayed on the recorded f: the recorded table's sha
        new_r5["f_table_sha256"] = conf["r5"]["f_table_sha256"]
    sd = int(power["trade_sd_cents"])
    r5 = check_r5(conf["r5"], new_r5, form=conf["form"], s_cents=sd, power=new_power, where=where)
    return {**new_conf, "r5": r5}, {**new_power, "min_edge_cents": r5["min_edge_cents"]}


def _check_trade_dates(conf: Mapping[str, Any], where: str) -> None:
    """a form e read's r5 holds trade_dates, an int from 1 to W's weekdays (an input)."""
    if conf["form"] == FORM_T:
        return
    r5 = conf["r5"]
    value = r5.get("trade_dates") if isinstance(r5, dict) else None
    if not positive_int(value) or value > _weekdays_in(conf["window"]):  # type: ignore[operator]
        raise ChainBroken(f"{where}: a form e read's r5.trade_dates is an int from 1 to W's weekdays")


def _first_contracts(conf: Mapping[str, Any], where: str) -> int:
    """The SPEC contracts a schema-2 read's members carry (an input: the record holds no other copy)."""
    members = conf["members"]
    first = members[0] if isinstance(members, list) and members else None
    contracts = first.get("contracts") if isinstance(first, dict) else None
    if isinstance(contracts, bool) or not isinstance(contracts, int):
        raise ChainBroken(f"{where}: a schema-2 read's members carry the SPEC's contracts")
    return contracts


def _book_cap_units(conf: Mapping[str, Any], where: str) -> int:
    """The cap a book read registered (an input: the record holds no other copy)."""
    members = conf["members"]
    first = members[0] if isinstance(members, list) and len(members) == 1 else None
    cap = first.get(CAP_UNITS_KEY) if isinstance(first, dict) else None
    if not positive_int(cap):
        raise ChainBroken(f"{where}: a book read's member carries {CAP_UNITS_KEY}, an int > 0 (micro units)")
    assert isinstance(cap, int)
    return cap


def _book_units(record: Mapping[str, Any], conf: Mapping[str, Any], where: str) -> list[int]:
    """The units per contract a book read registered (an input: the record holds no other copy)."""
    members = conf["members"]
    first = members[0] if isinstance(members, list) and len(members) == 1 else None
    units = first.get(UNITS_KEY) if isinstance(first, dict) else None
    if not isinstance(units, list) or not units_ok(units, len(record["book"]["members"])):
        raise ChainBroken(
            f"{where}: a book read's member carries {UNITS_KEY}, one int > 0 for each book member"
        )
    return [int(u) for u in units]  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]


# ---------------------------------------------------------------------------- confirm_begin ----
def _read_of(cr: ConfirmReplay, j: object, where: str) -> Mapping[str, Any]:
    if isinstance(j, bool) or not isinstance(j, int) or j not in cr.reads:
        raise ReadNotRegistered(f"{where}: confirmation read {j!r} is not registered")
    return cr.reads[j]


def confirm_begin(state: _Replay, record: Mapping[str, Any], where: str) -> int:
    cr = _cr(state)
    read = _read_of(cr, record["j"], where)
    j, conf = record["j"], read[CONFIRMATION_KEY]
    if j in cr.begins:
        raise AlreadyBegun(f"{where}: read {j} has begun already")
    if j in cr.verdicts:
        raise ConfirmationClosed(f"{where}: read {j} has its verdict")
    if ct_date_of_utc(record["time_utc"]).isoformat() <= conf["window"][1]:
        raise BeginTooEarly(f"{where}: read {j} begins only after W's last date {conf['window'][1]}")
    expected = (read["hypothesis_id"], cr.line_sha[read_line_key(j)], conf["window"], list(read["roots"]),
                conf["r6"]["designated"]["sha256"])  # fmt: skip
    mine = (record["hypothesis_id"], record["read_sha256"], record["window"], record["roots"],
            record["designated_sha256"])  # fmt: skip
    if canonical_bytes(mine) != canonical_bytes(expected):
        raise ChainBroken(f"{where}: the begin's hypothesis, read sha, window, roots or table sha differ")
    cr.begins[j] = record
    cr.line_sha[begin_line_key(j)] = line_sha256(record)
    return 0


# ------------------------------------------------------------------------- member trials ----
def _member_key(begin: Mapping[str, Any], hyp: Mapping[str, Any], where: str) -> object:
    if is_book_record(hyp):
        return member_index(begin, hyp, where)
    key = (begin["strategy_sha256"], begin["root"], canonical_bytes(begin["params"]))
    members = hyp[CONFIRMATION_KEY]["members"]
    if all((m["strategy_sha256"], m["root"], canonical_bytes(m["params"])) != key for m in members):
        raise UndeclaredConfiguration(f"{where}: the trial is no member of read {hyp[CONFIRMATION_KEY]['j']}")
    return key


def check_member_trial(state: _Replay, record: Mapping[str, Any], hyp: Mapping[str, Any], where: str) -> None:
    """A trial under a confirm_read: its read begun and open, one member, never run before (R9)."""
    cr = _cr(state)
    j = hyp[CONFIRMATION_KEY]["j"]
    if j not in cr.begins:
        raise ConfirmationNotBegun(f"{where}: read {j} has not begun (confirm_begin first)")
    if j in cr.verdicts:
        raise ConfirmationClosed(f"{where}: read {j} has its verdict")
    mine = _member_key(record, hyp, where)
    first: Mapping[str, Any] | None = None
    for begin in state.begun.values():
        same_read = begin["kind"] == TRIAL and begin["hypothesis_id"] == hyp["hypothesis_id"]
        if same_read and _member_key(begin, hyp, where) == mine:
            raise ConfirmationRerun(f"{where}: this member of read {j} has a trial begin already (R9)")
        first = begin if first is None and same_read else first
    if first is not None:
        _check_member_pins(record, first, j, where)


def _check_member_pins(record: Mapping[str, Any], first: Mapping[str, Any], j: int, where: str) -> None:
    """a later member trial runs at the first member begin's code and instruments (no flag lifts it)."""
    for key in MEMBER_PINNED_KEYS:
        if record.get(key) != first.get(key):
            raise CodeChanged(
                f"{where}: {MEMBER_CODE_PINNED}: read {j}'s first member trial {first['run_id']!r} began at "
                f"{key} {str(first.get(key))[:12]}, this one at {str(record.get(key))[:12]}"
            )


def member_begin_power(hyp: Mapping[str, Any], n_used: int) -> dict[str, Any]:
    """A member trial's begin power: R5's minimum edge of the read (the R5 branch at begin)."""
    r5 = hyp[CONFIRMATION_KEY]["r5"]
    return {
        "n_used": n_used,
        "min_edge_cents": r5["min_edge_cents"],
        "target_edge_cents": r5["target_edge_cents"],
    }


# -------------------------------------------------------------------------- confirm_verdict ----
def member_run_ids(state: _Replay, read: Mapping[str, Any]) -> list[list[str]]:
    """The trial run ids of each member of a read, in member order and ledger order (a book: one member
    holding every member trial)."""
    conf = read[CONFIRMATION_KEY]
    trials = [
        (run_id, begin)
        for run_id, begin in state.begun.items()
        if begin["kind"] == TRIAL and begin["hypothesis_id"] == read["hypothesis_id"]
    ]
    if is_book_record(read):
        return [[run_id for run_id, _ in trials]]
    keys = [(m["strategy_sha256"], m["root"], canonical_bytes(m["params"])) for m in conf["members"]]
    out: list[list[str]] = [[] for _ in keys]
    for run_id, begin in trials:
        key = (begin["strategy_sha256"], begin["root"], canonical_bytes(begin["params"]))
        if key in keys:
            out[keys.index(key)].append(run_id)
    return out


def _run_status(state: _Replay, run_ids: Sequence[str], needed: int) -> str:
    if len(run_ids) < needed:  # no trial begin (a book: not every member's); only close_open closes it
        return STATUS_NEVER_BEGUN
    if any(run_id not in state.finished for run_id in run_ids):
        return STATUS_RUN_OPEN
    if any(state.results[run_id]["status"] == STATUS_FAILED for run_id in run_ids):
        return STATUS_RUN_FAILED
    return STATUS_MEMBER_OK


def _artifacts_ok(state: _Replay, shas: object, run_ids: Sequence[str]) -> bool:
    """{run_id: {file name in the run folder: sha256}}, each pair one of that run's result artifact hashes
    (artifact names "<base>/<run_id>/<file>", pfb.registry.artifacts.file_in_folder)."""
    from pfb.registry.artifacts import file_in_folder

    if not isinstance(shas, dict):
        return False
    for run_id, named in shas.items():
        result = state.results.get(run_id) if run_id in run_ids else None
        recorded = result.get(ARTIFACT_SHA_KEY) if result is not None else None
        if not isinstance(named, dict) or not isinstance(recorded, dict):
            return False
        in_folder = {file_in_folder(name, run_id): sha for name, sha in recorded.items()}
        if any(name is None or in_folder.get(name) != sha for name, sha in named.items()):
            return False
    return True


def _check_member_entry(
    state: _Replay, entry: object, index: int, run_ids: list[str], form: str, where: str, needed: int = 1
) -> tuple[str, str]:
    """One verdict member against the ledger (needed: the trial begins it takes, a book's member count);
    returns (status, outcome)."""
    what = f"{where}: member {index}"
    if not isinstance(entry, dict) or set(entry) != VERDICT_MEMBER_KEYS or entry["index"] != index:
        raise VerdictInvalid(f"{what} holds exactly {sorted(VERDICT_MEMBER_KEYS)} with its index")
    if entry["run_ids"] != run_ids:
        raise VerdictInvalid(f"{what}: run_ids must be exactly the member's trial begins {run_ids}")
    if entry["result_sha256s"] != [state.result_sha.get(run_id) for run_id in run_ids]:
        raise VerdictInvalid(f"{what}: result_sha256s are not the sha256 of the runs' result lines")
    status = _run_status(state, run_ids, needed)
    if entry["status"] != status or entry["outcome"] not in OUTCOMES:
        raise VerdictInvalid(f"{what}: status must be {status!r} and outcome PASS or FAIL")
    if status != STATUS_MEMBER_OK and entry["outcome"] == OUTCOME_PASS:
        raise VerdictInvalid(f"{what}: a member whose run is not ok cannot PASS")
    if not _artifacts_ok(state, entry["artifact_sha256"], run_ids):
        raise VerdictInvalid(f"{what}: artifact_sha256 must be a subset of its runs' result artifact hashes")
    if not isinstance(entry["stat"], dict) or set(entry["stat"]) != STAT_KEYS[form]:
        raise VerdictInvalid(f"{what}: stat holds exactly {sorted(STAT_KEYS[form])}")
    return status, entry["outcome"]


def check_verdict(
    state: _Replay, record: Mapping[str, Any], read: Mapping[str, Any], pins: Mapping[str, str], where: str
) -> None:
    """A verdict's pins equal its read's; its members are the read's members with their runs in order."""
    conf = read[CONFIRMATION_KEY]
    expected = {
        "hypothesis_id": read["hypothesis_id"], **pins, "form": conf["form"],
        "verdict_script_sha256": conf["verdict_script_sha256"],
        "confirm_code_sha256": conf["confirm_code_sha256"],
    }  # fmt: skip
    if any(record[key] != value for key, value in expected.items()):
        raise VerdictInvalid(
            f"{where}: the verdict's pins differ from read {record['j']}'s ({sorted(expected)})"
        )
    groups = member_run_ids(state, read)
    needed = len(read["book"]["members"]) if is_book_record(read) else 1
    if is_book_record(read) and len(groups[0]) > needed:
        raise VerdictInvalid(f"{where}: a book member holds at most one trial of each book member")
    members, close_open = record["members"], record["close_open"]
    if not isinstance(members, list) or len(members) != len(groups) or not isinstance(close_open, bool):
        raise VerdictInvalid(f"{where}: members lists the read's {len(groups)} members; close_open a bool")
    results = [
        _check_member_entry(state, m, i, groups[i], conf["form"], where, needed)
        for i, m in enumerate(members)
    ]
    if any(status in CLOSED_BY_CLOSE_OPEN for status, _ in results) and not close_open:
        raise VerdictInvalid(
            f"{where}: a member run is open or never began; only close_open closes it (FAIL run_open / "
            "never_begun)"
        )
    passed = [i for i, (_, outcome) in enumerate(results) if outcome == OUTCOME_PASS]
    if record["passed_members"] != passed or (passed and conf["in_sample_replication"]):
        raise VerdictInvalid(
            f"{where}: passed_members must be the PASS indexes {passed}, none for an in-sample replication"
        )


def confirm_verdict(state: _Replay, record: Mapping[str, Any], where: str) -> int:
    cr = _cr(state)
    read = _read_of(cr, record["j"], where)
    j = record["j"]
    if j not in cr.begins:
        raise ConfirmationNotBegun(f"{where}: read {j} has not begun")
    if j in cr.verdicts:
        raise VerdictExists(f"{where}: read {j} has its verdict")
    pins = {"read_sha256": cr.line_sha[read_line_key(j)], "begin_sha256": cr.line_sha[begin_line_key(j)]}
    check_verdict(state, record, read, pins, where)
    cr.verdicts[j] = record
    cr.line_sha[verdict_line_key(j)] = line_sha256(record)
    return 0


# ---------------------------------------------------------------- [book.correlation] (schema 3) ----
def check_book_correlation(state: _Replay, record: Mapping[str, Any], where: str) -> None:
    """Each run an ok trial / engine_check result with artifact hashes whose window shares no day with a
    member window (discovery data only); member_correlation >= measured."""
    book = record["book"]
    source = book[CORRELATION_SOURCE_KEY]
    windows = [m["window"] for m in book["members"]]
    for run_id in source["runs"]:
        begin, result = state.begun.get(run_id), state.results.get(run_id)
        if (
            begin is None
            or begin["kind"] not in (TRIAL, ENGINE_CHECK)
            or result is None
            or result["status"] != STATUS_OK
            or not result.get(ARTIFACT_SHA_KEY)
            or any(windows_share_a_day([begin["first"], begin["last"]], w) for w in windows)
        ):
            raise CorrelationSourceInvalid(
                f"{where}: correlation run {run_id!r} is not an ok trial or engine_check result with "
                "artifact hashes on discovery data (its window shares no day with a member window)"
            )
    if float(book["member_correlation"]) < float(source["measured"]):
        raise CorrelationSourceInvalid(f"{where}: member_correlation is below the measured correlation")


__all__ = [
    "ConfirmReplay", "RegistryError", "check_book_correlation", "check_member_trial", "confirm_begin",
    "confirm_call", "confirm_read", "confirm_verdict", "derive_confirmation", "expected_trades", "inputs_of",
    "member_begin_power", "state_fields",
]  # fmt: skip
