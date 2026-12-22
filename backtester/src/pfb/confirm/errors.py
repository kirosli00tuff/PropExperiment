"""ConfirmError and its named refusal codes (rules R3 to R5).

Every refusal of the confirmation statistics raises ConfirmError with one code below. It is a ValueError,
so a caller that already catches ValueError keeps refusing.
"""

from __future__ import annotations

BAD_INDEX = "BadIndex"  # j or k not an int >= 1
BAD_INTEGER = "BadInteger"  # an integer input (cents, counts, threshold) missing, not an int, or out of range
BAD_NUMBER = "BadNumber"  # a numeric input (lam, level, trades, years, shape) not exact or out of range
BAD_SERIES = "BadSeries"  # a daily series: empty, dates not strictly increasing, nets not ints
LOSS_BOUND_BELOW_SIX_SD = "LossBoundBelowSixSd"  # L_cents < 6 s_cents
LOSS_BOUND_BELOW_COMPONENTS = "LossBoundBelowComponents"  # L < trades a day (stop + cost) + gap
LOSS_COMPONENTS_INCOMPLETE = "LossComponentsIncomplete"  # some components of L declared, not all four
LAMBDA_MISMATCH = "LambdaMismatch"  # the stored lam_num / lam_den differs from the recomputed one
READ_ENDED = "ReadEnded"  # R4-e: a date fed after the read ended (PASS or ruin)
R4T_OUTSIDE_REGION = "R4tOutsideRegion"  # j (j + 1) k > 6
R4T_TRADES_BELOW_FLOOR = "R4tTradesBelowFloor"  # expected trades in W under the floor
F_OUTSIDE_GRID = "FOutsideGrid"  # a key outside the f table on the unsafe side
F_ABOVE_TWO = "FAboveTwo"  # the conservative cell is marked "> 2"
F_TABLE_INVALID = "FTableInvalid"  # the f table rows are malformed or the grid is incomplete
R5_POWER_SHORT = "R5PowerShort"  # R5: the registered target edge is under the read's minimum edge
ROOT_NOT_BRACKETED = "RootNotBracketed"  # t_e: the crossing equation has no root in the search interval

CODES = frozenset(
    {
        BAD_INDEX,
        BAD_INTEGER,
        BAD_NUMBER,
        BAD_SERIES,
        LOSS_BOUND_BELOW_SIX_SD,
        LOSS_BOUND_BELOW_COMPONENTS,
        LOSS_COMPONENTS_INCOMPLETE,
        LAMBDA_MISMATCH,
        READ_ENDED,
        R4T_OUTSIDE_REGION,
        R4T_TRADES_BELOW_FLOOR,
        F_OUTSIDE_GRID,
        F_ABOVE_TWO,
        F_TABLE_INVALID,
        R5_POWER_SHORT,
        ROOT_NOT_BRACKETED,
    }
)


class ConfirmError(ValueError):
    """A refused confirmation computation: `code` is one of CODES, `reason` says why."""

    def __init__(self, code: str, reason: str) -> None:
        if code not in CODES:
            raise ValueError(f"unknown confirm refusal code {code!r}")
        super().__init__(f"{code}: {reason}")
        self.code = code
        self.reason = reason
