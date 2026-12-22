"""The cap sweep (pfb.book.cap): a member trade that would lift open size above the plan's eval cap is
skipped whole, in the registered priority order (member order), size in integer micro units (mini 10, micro
1), a trade open on [entry_ts, exit_ts)."""

from __future__ import annotations

from datetime import date

import pytest

from pfb.book.cap import MemberTrades, Trade, cap_trades, units_per_contract

D = date(2025, 4, 2)


def trade(entry: int, exit_: int, contracts: int = 1, net: int = 100) -> Trade:
    return Trade(
        entry_ts=entry, exit_ts=exit_, contracts=contracts, entry_date=D, trade_date=D, net_cents=net
    )


def test_units_per_contract_counts_a_mini_as_ten_and_a_micro_as_one() -> None:
    assert units_per_contract(1) == 10 and units_per_contract(10) == 1
    with pytest.raises(ValueError):
        units_per_contract(3)


def test_trades_under_the_cap_are_all_accepted() -> None:
    # Arrange: two micro members, one contract each, cap 2 units
    members = [MemberTrades(1, (trade(0, 10),)), MemberTrades(1, (trade(5, 15),))]
    # Act
    result = cap_trades(members, cap_units=2)
    # Assert
    assert result.accepted == ((True,), (True,)) and result.skipped_trades == 0
    assert result.skipped_by_member == (0, 0)


def test_the_trade_that_would_exceed_the_cap_is_skipped_whole_not_cut() -> None:
    # Arrange: a 3-contract micro trade opens while 2 units are open; cap 4
    members = [MemberTrades(1, (trade(0, 10, contracts=2),)), MemberTrades(1, (trade(5, 15, contracts=3),))]
    # Act
    result = cap_trades(members, cap_units=4)
    # Assert
    assert result.accepted == ((True,), (False,)) and result.skipped_by_member == (0, 1)


def test_at_the_same_entry_time_the_member_listed_first_has_priority() -> None:
    # Arrange: two minis (10 units each) entering at once under a 1-mini cap
    first = MemberTrades(10, (trade(0, 10),))
    second = MemberTrades(10, (trade(0, 10),))
    # Act
    forward = cap_trades([first, second], cap_units=10)
    backward = cap_trades([second, first], cap_units=10)
    # Assert: priority is the order given (the book's member order), not the trade's content
    assert forward.accepted == ((True,), (False,)) and backward.accepted == ((True,), (False,))


def test_an_earlier_entry_wins_whatever_the_member_order() -> None:
    late_first = MemberTrades(10, (trade(5, 10),))
    early_second = MemberTrades(10, (trade(0, 10),))
    result = cap_trades([late_first, early_second], cap_units=10)
    assert result.accepted == ((False,), (True,))


def test_a_trade_closed_at_the_next_entry_time_no_longer_counts() -> None:
    # [entry, exit): the first trade is closed at ts 10, when the second enters
    members = [MemberTrades(10, (trade(0, 10),)), MemberTrades(10, (trade(10, 20),))]
    assert cap_trades(members, cap_units=10).accepted == ((True,), (True,))


def test_a_skipped_trade_does_not_block_a_later_one() -> None:
    members = [
        MemberTrades(10, (trade(0, 100),)),
        MemberTrades(10, (trade(5, 50), trade(150, 160))),
    ]
    result = cap_trades(members, cap_units=10)
    assert result.accepted == ((True,), (False, True)) and result.skipped_trades == 1


def test_a_micro_and_a_mini_add_in_micro_units() -> None:
    # Arrange: cap 1 mini = 10 units; 9 micros open, then a mini (10 units) and one more micro
    micros = MemberTrades(1, (trade(0, 100, contracts=9),))
    mini = MemberTrades(10, (trade(1, 100),))
    one = MemberTrades(1, (trade(2, 100),))
    # Act
    result = cap_trades([micros, mini, one], cap_units=10)
    # Assert
    assert result.accepted == ((True,), (False,), (True,))


def test_a_trade_larger_than_the_cap_is_always_skipped() -> None:
    result = cap_trades([MemberTrades(10, (trade(0, 1, contracts=2),))], cap_units=10)
    assert result.accepted == ((False,),)


def test_a_negative_cap_is_refused() -> None:
    with pytest.raises(ValueError):
        cap_trades([], cap_units=-1)
