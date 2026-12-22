"""VerdictRefused and its named codes.

A refused verdict writes nothing. The code is the refusal's name in the script's JSON (and in app, MCP and CLI
JSON). ConfirmError (pfb.confirm.errors) keeps its own codes for the pure statistics.
"""

from __future__ import annotations

SCRIPT_HASH_MISMATCH = "ScriptHashMismatch"  # the verdict script differs from the registered sha256
CODE_HASH_MISMATCH = "CodeHashMismatch"  # the pinned code hash differs from the registered one
READ_UNKNOWN = "ReadUnknown"  # no confirm_read with this j
READ_NOT_BEGUN = "ReadNotBegun"  # the read has no confirm_begin
VERDICT_EXISTS = "VerdictExists"  # R9: the read already has its verdict of record
MEMBER_NOT_RUN = "MemberNotRun"  # a member has no trial begin (a book: fewer runs than book members)
MEMBER_RUN_OPEN = "MemberRunOpen"  # a member trial is open (or crashed) and --close-open was not given
MEMBER_RERUN = "MemberRerun"  # R9: a single member holds more than one trial (the replay should refuse it)
ARTIFACT_UNCHECKED = "ArtifactUnchecked"  # the result record carries no hashes for daily / trades
ARTIFACT_MISMATCH = "ArtifactMismatch"  # a run folder file is missing or hashes otherwise
DAILY_TRADES_MISMATCH = "DailyTradesMismatch"  # daily eq_close nets do not sum to the trades' net_cents
DATE_OUTSIDE_WINDOW = "DateOutsideWindow"  # a daily row dated outside W
DATE_NOT_TRADE_DATE = "DateNotTradeDate"  # a daily row dated on no trade date of W
CALENDAR_NOT_COVERING = "CalendarNotCovering"  # no calendar covers W for a member root
# W's calendar digest from the calendars in force differs from the read's registered one
CALENDAR_DIGEST_MISMATCH = "CalendarDigestMismatch"
LAMBDA_MISMATCH = "LambdaMismatch"  # the stored lam differs from the one recomputed from mu, s, L
THRESHOLD_MISMATCH = "ThresholdMismatch"  # a stored pass rule or level differs from the recomputed one
BOOK_SERIES_UNAVAILABLE = "BookSeriesUnavailable"  # a book member and no book_series function
SERIES_INVALID = "SeriesInvalid"  # a run's daily / trades frame lacks a column or breaks its shape

CODES = frozenset(
    {
        SCRIPT_HASH_MISMATCH,
        CODE_HASH_MISMATCH,
        READ_UNKNOWN,
        READ_NOT_BEGUN,
        VERDICT_EXISTS,
        MEMBER_NOT_RUN,
        MEMBER_RUN_OPEN,
        MEMBER_RERUN,
        ARTIFACT_UNCHECKED,
        ARTIFACT_MISMATCH,
        DAILY_TRADES_MISMATCH,
        DATE_OUTSIDE_WINDOW,
        DATE_NOT_TRADE_DATE,
        CALENDAR_NOT_COVERING,
        CALENDAR_DIGEST_MISMATCH,
        LAMBDA_MISMATCH,
        THRESHOLD_MISMATCH,
        BOOK_SERIES_UNAVAILABLE,
        SERIES_INVALID,
    }
)


class VerdictRefused(RuntimeError):
    """A refused verdict: `code` is one of CODES, `reason` says why; nothing was written."""

    def __init__(self, code: str, reason: str) -> None:
        if code not in CODES:
            raise ValueError(f"unknown verdict refusal code {code!r}")
        super().__init__(f"{code}: {reason}")
        self.code = code
        self.reason = reason
