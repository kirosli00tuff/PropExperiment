# Calendar sources: the extension from 2026-06-20 through 2028-12-31

The seven CME group calendars (equity, rates, fx, energy, metals, grains, livestock) were ported from an earlier
extraction that ended on 2026-06-19. Their last era now runs to 2028-12-31. Rows are written through 2029-01-01 so
the evening of Sunday 2028-12-31 is booked right. crypto.json is not extended. It still ends where its last sourced date does: its
24/7 regime began 2026-06-01, so there is no history to say how it treats a holiday. The files are pinned in
src/pfb/instruments/calendar_pin.py. This file is not pinned (only *.json enter the calendars sha256).

## 1. What the rows rest on

- CME Group publishes Globex holiday calendars, but its pages could not be read by a program. So no CME row from
  2026-06-20 has been checked against CME's own page: every one is marked rule-derived, 2026 and 2027 included.
- Topstep's 2026 holiday schedule was read. Its rows from 2026-07-03 are not marked. It closes every position 15
  minutes before a CME early close, and that lead gives the Topstep rows for 2027 and 2028, which are marked.

## 2. The stated rule (every CME row from 2026-06-20; code: src/pfb/instruments/holiday_rule.py)

The holiday set is CME's US set: New Year's Day, Martin Luther King Jr. Day, Presidents' Day, Good Friday,
Memorial Day, Juneteenth, Independence Day, Labor Day, Thanksgiving, Christmas.

The dates follow the federal observance rule: a Saturday holiday moves to Friday and a Sunday holiday moves
to Monday. A Saturday New Year's Day is not observed, so 2027-12-31 is a regular day. Good Friday is Easter
Sunday minus 2 days, from the Gregorian computus.

Each group's treatment is the one its calendar holds in the latest years (2024 to 2026). Times are CT early
halts.

| case | equity | rates | fx | energy | metals | grains | livestock |
|---|---|---|---|---|---|---|---|
| New Year's, Good Friday, Christmas (observed date) | closed | closed | closed | closed | closed | closed | closed |
| other holiday on Mon to Thu | 12:00 | 12:00 | regular | 13:30 | 13:30 | closed | closed |
| other holiday on a Friday (observed) | 12:00 | 12:00 | 12:00 | 12:00 | 12:00 | closed | closed |
| day after Thanksgiving | 12:15 | 12:15 | 13:45 | 13:45 | 13:45 | 12:05, late open 08:30 | 12:05 |
| Christmas Eve, when Christmas is not shifted and Dec 24 is Mon to Thu | 12:15 | 12:15 | 12:45 | 12:45 | 12:45 | 12:05 | 12:15 |
| Jul 3, when Jul 4 is not shifted and Jul 3 is Mon to Thu | 12:15 | regular | regular | regular | regular | regular | regular |

Two more rules apply:

- Grains late open 08:30 (no evening session) on the day after Independence Day, Thanksgiving, Christmas or
  New Year's Day, when that day is a weekday. It does not apply when Christmas or New Year's Day is observed
  from a Sunday (as in the calendar on 2022-12-27 and 2023-01-03).
- Topstep close-by on every date with an equity row: the equity halt less 15 minutes, or "markets closed"
  where equity is closed. topstep_lead_min_by_year for 2027 and 2028 is 15, the 2026 value.

The rule was checked against the calendars' own rows from 2024-01-01 to 2026-06-19 (equity to 2026-12-31). It
gives every row except two one-off days:

- 2025-01-09, the National Day of Mourning.
- 2026-04-03, Good Friday with the jobs report: equity 08:15, rates and fx 10:15, Topstep 08:00.

The rule does not predict a one-off day of either kind. A Good Friday on which the jobs report is released
would break it again. It is assumed that the 2027 and 2028 reports (first Fridays, 2027-04-02 and 2028-04-07)
miss Good Friday (2027-03-26, 2028-04-14) (not verified). Session hours are assumed unchanged after 2026-06-19.
A search found no CME notice changing regular hours for these groups (not verified).

## 3. What an error does

- The calendar books a date closed that the exchange opens: the date is not traded. A strategy loses that
  day's trades, and a confirmation series has one date fewer.
- The calendar books a date open on which the exchange was closed: the date is a trade date with no bars, so
  it enters a series as a zero day.
- A wrong halt time moves the session end and the must-be-flat time on that date.

## 4. Re-check before a read

`pfb.instruments.sessions.rule_derived_dates(root, first, last)` returns the rule-derived dates in
[first, last] for root's group. `GroupCalendar.rule_derived_in(first, last)` gives the same for a group. Check
each date against CME's published schedule before a read of a window that holds it. A correction changes the
file and so its pin: a reviewed commit.

## 5. Cross-check (third party, not a source)

A third-party table of the 2027 CME trading hours agrees with the rule on every date and group, with two
exceptions: it gives the Treasuries halt on Monday 2027-07-05 as 13:30 where the rule gives 12:00 (as on every
Monday holiday since 2019), and it gives no grains or livestock treatment for Thanksgiving Day.
