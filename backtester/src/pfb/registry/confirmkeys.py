"""Names and exact key sets of the confirmation record kinds.

Three kinds share ledger/registry.jsonl with every other kind (schema "pfb.registry/1" unchanged):
confirm_read (the registration of read j; it IS the hypothesis record of the read's member trials),
confirm_begin (the read has begun: its window is spent for good for every root) and confirm_verdict. None of
them adds to N; N moves only through the member trials' begins (R7). This module imports nothing from
records.py: records.py builds its KEYS from these sets.
"""

from __future__ import annotations

HYPOTHESIS = "hypothesis"  # records.HYPOTHESIS (not imported: see the module docstring)
CONFIRM_READ = "confirm_read"
CONFIRM_BEGIN = "confirm_begin"
CONFIRM_VERDICT = "confirm_verdict"
CONFIRM_KINDS = (CONFIRM_READ, CONFIRM_BEGIN, CONFIRM_VERDICT)
HYPOTHESIS_KINDS = frozenset({HYPOTHESIS, CONFIRM_READ})  # the kinds whose record is a hypothesis record

CONFIRMATION_KEY = "confirmation"
FORM_E, FORM_T = "e", "t"
FORMS = (FORM_E, FORM_T)
MEMBER_SINGLE, MEMBER_BOOK = "single", "book"
STATUS_MEMBER_OK, STATUS_RUN_FAILED, STATUS_RUN_OPEN = "ok", "run_failed", "run_open"
STATUS_NEVER_BEGUN = (
    "never_begun"  # closed by close_open with no (or, a book, not every) trial begin
)
MEMBER_STATUSES = (STATUS_MEMBER_OK, STATUS_RUN_FAILED, STATUS_RUN_OPEN, STATUS_NEVER_BEGUN)
CLOSED_BY_CLOSE_OPEN = frozenset({STATUS_RUN_OPEN, STATUS_NEVER_BEGUN})
OUTCOME_PASS, OUTCOME_FAIL = "PASS", "FAIL"
OUTCOMES = (OUTCOME_PASS, OUTCOME_FAIL)
GUARD_TEXT = "3/2"  # pass_rule.guard of form t (p <= alpha_j / (1.5 k))

MIN_GAP_TRADE_DATES = 5  # R6(c): trade dates strictly between the lineage's last read and W's first
MIN_GAP_WEEKDAYS = 8  # where no calendar covers, weekdays are counted and 5 + 3 required

CONFIRMATION_KEYS = frozenset(
    {
        "j", "form", "k", "window", "members", "level", "member_level", "expected_trades", "pass_rule",
        "betting", "r5", "studies", "studies_none_reason", "in_sample_replication", "conditions", "r6",
        "verdict_script_sha256", "confirm_code_sha256", "calendar",
    }
)  # fmt: skip
# confirmation.calendar is W's calendar digest (pfb.confirm.calendar_digest), an input
CALENDAR_KEY = "calendar"
MEMBER_SINGLE_KEYS = frozenset({"kind", "strategy_path", "strategy_sha256", "root", "params", "contracts"})
# a book member carries its cap in integer micro units, resolved at registration (10 x the plan's
# eval.max_contracts_minis in force on the registration date); the verdict uses it and never the plan file
CAP_UNITS_KEY = "cap_units"
# beside it, each book member's micro units per contract (member order, from config/instruments.toml
# at registration); the verdict's cap sweep uses them and never opens instruments.toml
UNITS_KEY = "units"
MEMBER_BOOK_KEYS = frozenset({"kind", "roots", "members", CAP_UNITS_KEY, UNITS_KEY})
PASS_RULE_KEYS = {FORM_E: frozenset({"threshold"}), FORM_T: frozenset({"p_max", "guard", "floor_trades"})}
LOSS_COMPONENT_KEYS = ("stop_loss_cents", "max_trades_per_day", "gap_allowance_cents", "stressed_cost_cents")
BETTING_KEYS = frozenset(
    {"mu_cents", "s_cents", "l_cents", "l_note", *LOSS_COMPONENT_KEYS, "lam_num", "lam_den", "lam_branch",
     "s_runs", "s_reason"}
)  # fmt: skip
# the floats of each form's r5 block (replay accepts each within a relative 1e-9 of the
# recorded value); every other r5 field is an integer or an exact fraction and is compared exactly
R5_FLOAT_KEYS = {FORM_T: ("t_conf", "z_conf", "k_a"), FORM_E: ("t_e", "required_ratio")}
R5_KEYS = {
    FORM_T: frozenset({"t_conf", "z_conf", "k_a", "days", "min_edge_cents", "target_edge_cents", "passed"}),
    FORM_E: frozenset(
        {
            "t_e",
            "f",
            "f_table_sha256",  # the f table the read registered under (pfb.confirm.ftable)
            "loss_ratio",
            "required_ratio",
            "min_edge_cents",
            "target_edge_cents",
            "passed",
            "trade_dates",
        }  # W's trade dates as registration counted them (an input)
    ),
}
STUDY_KEYS = frozenset({"source", "sample_last"})
R6_KEYS = frozenset({"strict_form", "lineage_last_read", "gap_trade_dates", "registered_on", "designated"})
DESIGNATED_KEYS = frozenset({"id", "first_trade_date", "sha256"})

# Body keys (records.py adds its _COMMON keys to each).
BEGIN_BODY_KEYS = frozenset({"j", "hypothesis_id", "read_sha256", "window", "roots", "designated_sha256"})
VERDICT_BODY_KEYS = frozenset(
    {
        "j", "hypothesis_id", "read_sha256", "begin_sha256", "verdict_script_sha256", "confirm_code_sha256",
        "form", "members", "passed_members", "close_open",
    }
)  # fmt: skip
VERDICT_MEMBER_KEYS = frozenset(
    {
        "index", "run_ids", "result_sha256s", "artifact_sha256", "status", "outcome", "reason", "end_date",
        "dates_read", "trade_dates_in_w", "realized_trades", "net_cents", "series_sha256", "stat",
    }
)  # fmt: skip
STAT_KEYS = {
    FORM_E: frozenset({"max_k", "final_k", "lam", "threshold"}),
    FORM_T: frozenset({"p", "p_psr", "p_unit", "p_max", "floor", "degenerate"}),
}
VERDICT_ARTIFACTS = ("daily.parquet", "trades.parquet")  # artifact_sha256: {run_id: {name: sha256}}


def read_line_key(j: int) -> str:
    """LedgerState.confirm_line_sha256 key of read j's confirm_read line."""
    return f"read:{j}"


def begin_line_key(j: int) -> str:
    return f"begin:{j}"


def verdict_line_key(j: int) -> str:
    return f"verdict:{j}"
