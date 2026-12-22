"""BookRefused and its named codes: the code is the refusal's name in app, MCP, API and CLI JSON. Codes shared
with the verdict (pfb.confirm.verdict_errors) carry the same name, so a book member's refusal inside a
confirmation verdict maps onto one of the verdict's own codes (pfb.book.series.VERDICT_CODE_OF)."""

from __future__ import annotations

# a trade enters and exits on different trade dates, or a member's daily net on a date differs from the
# sum of its trades dated there
TRADE_SPANS_DATES = "TradeSpansDates"
SERIES_INVALID = "SeriesInvalid"  # a run frame lacks a column, has a wrong dtype, nulls or unordered dates
ARTIFACT_UNCHECKED = "ArtifactUnchecked"  # a member's result record carries no artifact hashes
ARTIFACT_MISMATCH = "ArtifactMismatch"  # a run folder file is missing or hashes otherwise
DATE_OUTSIDE_WINDOW = "DateOutsideWindow"  # a daily row dated outside the confirmation window W
DATE_NOT_TRADE_DATE = "DateNotTradeDate"  # a daily row on no trade date of W
MEMBER_NOT_RUN = "MemberNotRun"  # a book member has no run among those given
MEMBER_RERUN = "MemberRerun"  # a book member holds two runs among those given
ROOT_UNSIZED = "BookRootUnsized"  # a member root has no stated mini equivalent (mini 10 units, micro 1)
PLAN_UNAVAILABLE = "BookPlanUnavailable"  # [book].account names no plan file, or its cap is unknown
PROP_ARGUMENTS = "BookPropArguments"  # prop_mc and prop_seed are given together, prop_mc >= 1, seed >= 0

CODES = frozenset(
    {
        TRADE_SPANS_DATES,
        SERIES_INVALID,
        ARTIFACT_UNCHECKED,
        ARTIFACT_MISMATCH,
        DATE_OUTSIDE_WINDOW,
        DATE_NOT_TRADE_DATE,
        MEMBER_NOT_RUN,
        MEMBER_RERUN,
        ROOT_UNSIZED,
        PLAN_UNAVAILABLE,
        PROP_ARGUMENTS,
    }
)


class BookRefused(RuntimeError):
    """A refused book read: `code` is one of CODES, `reason` says why; nothing was written."""

    def __init__(self, code: str, reason: str) -> None:
        if code not in CODES:
            raise ValueError(f"unknown book refusal code {code!r}")
        super().__init__(f"{code}: {reason}")
        self.code = code
        self.reason = reason
