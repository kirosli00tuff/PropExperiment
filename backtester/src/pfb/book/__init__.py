"""`pfb book`: a registered schema-3 book read as ONE test (docs/TRIALS.md section 8).

- inputs: the latest ok run of each member (bookreg.book_runs), each folder checked against its result
  record's hashes, its frames read once; the plan's eval cap in integer micro units;
- cap: the sweep that skips, whole and in member (priority) order, a trade that would lift open size above the
  cap;
- series: the pooled daily net on the union of member trade dates, capped (the tested series) and uncapped
  (information); book_member_series is the seam between the verdict and the book code (a book member of
  a confirmation read);
- power: clause 8 at the members' realized inputs and the stated rho; the rho check against the one-sided
  90 % upper bound of the correlation measured on discovery data (Fisher z);
- prop: the cap breaches of the pooled minute path and the prop Monte Carlo under [book].account;
- report: the pfb.book/1 object. Reads only: nothing is appended and N does not move.

Every file of this package is in the confirmation code pin (registry.confirmreg.CONFIRM_CODE_PATHS).
"""
