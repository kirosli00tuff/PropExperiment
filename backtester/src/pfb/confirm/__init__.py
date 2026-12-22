"""Confirmation-read statistics (rules R3 to R5).

Pure, typed functions: no ledger, no gateway, no file I/O, no clock.

    levels       R3 levels alpha_j, member level, the R4-e threshold, the R4-t region and floors (exact)
    betting      R4-e: lam from integers with L's registration checks, the exact K path (whole or by date)
    studentized  R4-t: P3 and the PASS rule with guard and realized-trade floor
    power        R5: t_e, the minimum edge of both forms
    ftable       R5: the f table loader and its conservative lookup
    constants    every constant (frozen from a pre-check simulation)
    ftable_data  the 484 generated f rows
    errors       ConfirmError and its named codes
"""
