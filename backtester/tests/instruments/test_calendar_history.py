"""History does not move: for every trade date up to 2026-06-19 the open intervals (so the trade
days), the RTH windows and the must-be-flat intervals from today's calendars equal those of the upstream
extraction the extension started from.

The golden digests were computed with history_digest below from the files at commit 694c1fd
(`git show 694c1fd:config/calendars/<g>.json` loaded from a scratch directory); the extended files give the
same digests.
"""

from __future__ import annotations

import hashlib
from datetime import date, timedelta

import numpy as np
import pytest

from pfb.instruments import sessions

HISTORY_END = date(2026, 6, 19)
GOLDEN = {
    "NQ": "b584abd75a663ea2502926487c666c26d242b79355034340a2ff0582e7f0e85a",
    "ZN": "634de021f9f87009dfb1b812ca334d9406411025a9f7a096484f331e0ce0342f",
    "6E": "cd82190da68dae74e658ef0e0abb6065f87a395a1cf71d898ab3f1f376710404",
    "CL": "51a19ee765b1d552db1a4c57d4275c96ee33241acd5046393b600ac03031a6ae",
    "GC": "27a8782570299a55f75019c54656ba47c53b44579a5959ae369edd4a477961c5",
    "SI": "9905e3c600936aadc407854acbe0b281ac7547b119dfa5be21789505483098c9",
    "HG": "77ab680e9adbada77cdf798b400bb86d31b4f4db5e79620a469fb9e51d0ae412",
    "ZC": "ac28309da216926cd0e13c79c82e5a6972709d6cf9c6eb244596b8cb682c29f5",
    "HE": "e5c378711db09e5d5b4bdb1d2259686bffa461b4e136e765433bd4eaf6bfacb2",
    "MBT": "b39efcc2afa32618ec2703de4cbf380a0abd4c817ee408feb9d7dda8dc2cb3d0",
}


def history_digest(root: str) -> str:
    """sha256 over (open interval starts, ends, trade days, must-be-flat starts, ends) as little-endian int
    arrays from the first covered date to HISTORY_END, then repr of the RTH window of every trade day."""
    cal = sessions.calendar_of(root)
    digest = hashlib.sha256()
    starts, ends, days = sessions.open_intervals(root, cal.first, HISTORY_END)
    flat_starts, flat_ends = sessions.must_be_flat_intervals_ns(root, cal.first, HISTORY_END)
    for arr in (starts, ends, days, flat_starts, flat_ends):
        digest.update(np.ascontiguousarray(arr).astype(arr.dtype.newbyteorder("<")).tobytes())
    for ordinal in sorted(set(days.tolist())):
        day = date(1970, 1, 1) + timedelta(days=ordinal)
        digest.update(repr(sessions.session_window_ns(root, day, "rth")).encode())
    return digest.hexdigest()


@pytest.mark.parametrize("root", sorted(GOLDEN))
def test_history_up_to_2026_06_19_equals_the_pe_extraction(root: str) -> None:
    assert history_digest(root) == GOLDEN[root]
