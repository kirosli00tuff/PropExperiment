"""Input checks shared by the confirm modules (private)."""

from __future__ import annotations

import math
from fractions import Fraction

from pfb.confirm.errors import BAD_INDEX, BAD_INTEGER, BAD_NUMBER, ConfirmError


def is_int(value: object) -> bool:
    """True for a real int (a bool is not one)."""
    return isinstance(value, int) and not isinstance(value, bool)


def check_index(name: str, value: object) -> int:
    """j or k: an int >= 1."""
    if not is_int(value) or value < 1:  # type: ignore[operator]
        raise ConfirmError(BAD_INDEX, f"{name} {value!r} must be an int >= 1")
    return value  # type: ignore[return-value]


def check_int(name: str, value: object, minimum: int) -> int:
    """An int >= minimum."""
    if not is_int(value) or value < minimum:  # type: ignore[operator]
        raise ConfirmError(BAD_INTEGER, f"{name} {value!r} must be an int >= {minimum}")
    return value  # type: ignore[return-value]


def exact_positive(name: str, value: object) -> Fraction:
    """A finite number > 0 as an exact Fraction (a float converts exactly, a bool is refused)."""
    if isinstance(value, bool) or not isinstance(value, int | float | Fraction):
        raise ConfirmError(BAD_NUMBER, f"{name} {value!r} must be a number")
    if isinstance(value, float) and not math.isfinite(value):
        raise ConfirmError(BAD_NUMBER, f"{name} {value!r} must be finite")
    exact = Fraction(value)
    if exact <= 0:
        raise ConfirmError(BAD_NUMBER, f"{name} {value!r} must be > 0")
    return exact
