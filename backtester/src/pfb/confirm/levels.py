"""R3 levels and the R4-t region, exact (rule R3).

alpha_j = 1 / (20 j (j + 1)); a member of a read of k is tested at alpha_j / k; the R4-e PASS threshold is the
integer 20 j (j + 1) k; R4-t is allowed only where j (j + 1) k <= 6, with a floor on trades of 136 when
j (j + 1) k = 2 and 250 otherwise.
"""

from __future__ import annotations

from fractions import Fraction

from pfb.confirm import constants
from pfb.confirm._checks import check_index
from pfb.confirm.errors import R4T_OUTSIDE_REGION, ConfirmError


def alpha_j(j: int) -> Fraction:
    """R3: the level of read j, BUDGET / (j (j + 1))."""
    check_index("j", j)
    return constants.BUDGET / (j * (j + 1))


def member_level(j: int, k: int) -> Fraction:
    """R3: each of the k members of read j is tested at alpha_j / k (Bonferroni)."""
    check_index("k", k)
    return alpha_j(j) / k


def pass_threshold(j: int, k: int) -> int:
    """R4-e: K must reach 20 j (j + 1) k = 1 / member_level(j, k), an integer."""
    check_index("j", j)
    check_index("k", k)
    return constants.THRESHOLD_FACTOR * j * (j + 1) * k


def r4t_product(j: int, k: int) -> int:
    """j (j + 1) k: the integer that decides the R4-t region and floor."""
    check_index("j", j)
    check_index("k", k)
    return j * (j + 1) * k


def in_r4t_region(j: int, k: int) -> bool:
    """R4-t is allowed iff j (j + 1) k <= R4T_MAX_PRODUCT."""
    return r4t_product(j, k) <= constants.R4T_MAX_PRODUCT


def require_r4t_region(j: int, k: int) -> None:
    """Refuse (R4tOutsideRegion) a pair outside the R4-t region."""
    if not in_r4t_region(j, k):
        raise ConfirmError(
            R4T_OUTSIDE_REGION,
            f"R4-t needs j (j + 1) k <= {constants.R4T_MAX_PRODUCT}; read {j} with {k} members gives "
            f"{r4t_product(j, k)}",
        )


def r4t_trade_floor(j: int, k: int) -> int:
    """The floor on expected and realized trades in W; refused outside the region."""
    require_r4t_region(j, k)
    if r4t_product(j, k) == constants.R4T_HIGH_LEVEL_PRODUCT:
        return constants.R4T_FLOOR_HIGH_LEVEL
    return constants.R4T_FLOOR_OTHER


def r4t_member_threshold(j: int, k: int) -> Fraction:
    """R4-t: a member passes at p <= alpha_j / (GUARD_T k)."""
    return member_level(j, k) / constants.GUARD_T
