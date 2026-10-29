"""Q1-Q3 ratings for the single-product equity dossiers (YM, MYM, MNQ, RTY).

CombinationScorer-OpusXHigh, Stage E.32b step 3b. Source read: briefs/R2_dossiers_for_rating.md only.
Each dossier: ids with band and shortest member, then (value, reason) for Q1, Q2, Q3; optional per-id overrides.
"""


def id_range(first, last, band, shortest):
    lo, hi = int(first[1:]), int(last[1:])
    return [(f"C{n:03d}", band, shortest) for n in range(lo, hi + 1)]


# ---------------------------------------------------------------- shared reasons
F01_Q1_YM = ("Identified non-informational hedging flow into the close (short-gamma and leveraged-ETF rebalancing, "
             "[quote removed: 16 words]"
             "conditional or flat (F01.E10, F01.E11, F01.E14), so 3 not 4.")
F01_Q2_YM = ("[quote removed: 17 words]"
             "[quote removed: 16 words]")
F01_Q3_YM = ("[quote removed: 16 words]"
             "[quote removed: 16 words]"
             "dossier does not state; the documented C-30-to-close configuration was run singly only on NQ (R1-14).")

F04_Q1 = ("[quote removed: 16 words]"
          "[quote removed: 16 words]"
          "F04.E08 (abstract) within 1 s.")
F04_Q2 = ("[quote removed: 19 words]"
          "and ZN (F04.E01); nothing on this underlying: other-product evidence.")

F05_Q1 = ("[quote removed: 17 words]"
          "FOMC-day close momentum on SPY 1993-2013 (F05.E02); no post-statement drift on equity-index futures at the "
          "band; F05.E06 is the pre-FOMC drift, gone after 2015.")
F05_Q2 = ("[quote removed: 16 words]"
          "class (F05.E01); nothing on this underlying.")
F05_Q3 = ("Family overlap only: R1-04 K2 post-FOMC (rates), R1-07 K5-fomc-01 (MGC, confirmation null) and R1-01 MES "
          "family E; no FOMC configuration closed on this underlying.")

F08_Q1_15 = ("Identified carry-over of prior-US-close imbalances into the European open on the ES cousin (F08.E03, "
             "[quote removed: 17 words]"
             "the main session; the cash-open handoff has only F01.E05 (SPY, to 2013).")
F08_Q1_30 = ("Identified carry-over of prior-US-close imbalances into the European open on the ES cousin (F08.E03, "
             "[quote removed: 17 words]"
             "main session; the cash-open handoff has only F01.E05 (SPY, to 2013).")
F08_Q2 = ("[quote removed: 16 words]"
          "(F01.E05); nothing on this underlying.")

F10_Q1_15 = ("Plausible participant story (worked orders, refill) but forward order-flow predictability decays to "
             "[quote removed: 17 words]"
             "support is gamma-conditioned reversal on ES (F10.E06, working paper).")
F10_Q1_30 = ("[quote removed: 17 words]"
             "insignificance (F10.E01, NYSE 1996; F10.E02 seconds, abstract); only gamma-conditioned reversal on ES "
             "reaches 60 min (F10.E06, working paper).")
F10_Q2 = ("Cousin working paper in sample, gross (F10.E06, ES) and other-asset-class peer-reviewed evidence that decays "
          "(F10.E01); ZM program test net negative (F10.E07); nothing on this underlying.")

F11_Q1 = ("Generic price-path autocorrelation with no identified flow or clock; F11.E01 documents reversion at 2-16 min "
          "[quote removed: 19 words]"
          "fail OOS net on MNQ and NQ.")
F11_Q2 = ("Peer-reviewed OOS on a cross-asset futures pool, gross and tiny, equity membership unrecorded (F11.E01, full "
          "text); SPY practitioner WP dropped (F11.E09); cousin preprints negative (F11.E10); nothing on this "
          "underlying.")

F12_Q1 = ("Identified non-informational flow at fixed dates (dealer delta and gamma hedging, LETF rebalancing); evidence "
          "on the ES cousin (F12.E01 3rd-Friday reversal 2003-2021, 2015-23 not significant alone; F12.E03 high-gamma "
          "reversal 2018-24) and stocks/ETFs (F12.E02), not on this underlying.")
F12_Q2 = ("[quote removed: 18 words]"
          "ETFs, full text); nothing on this underlying.")
F12_Q3_FAM = ("[quote removed: 18 words]"
              "any test and R1-19 an evidence finding (LR-R1).")

DOSSIERS_EQ = [
    # ------------------------------------------------------------------ YM
    {"dossier": "YM|F01", "ids": id_range("C001", "C006", "15, 30", 15),
     "Q1": (3, F01_Q1_YM), "Q2": (3, F01_Q2_YM), "Q3": (1, F01_Q3_YM)},
    {"dossier": "YM|F04", "ids": id_range("C007", "C012", "15, 30", 15),
     "Q1": (2, F04_Q1), "Q2": (2, F04_Q2),
     "Q3": (2, "Family overlap only: R1-01 MES family E scheduled-macro windows (cousin) and R1-04 K2 ISM pre-drift "
               "(rates); no macro-release configuration closed on YM or MYM.")},
    {"dossier": "YM|F05", "ids": id_range("C013", "C018", "15, 30", 15),
     "Q1": (2, F05_Q1), "Q2": (2, F05_Q2), "Q3": (2, F05_Q3)},
    {"dossier": "YM|F08", "ids": id_range("C019", "C024", "15, 30", 15),
     "Q1": (3, F08_Q1_15), "Q2": (2, F08_Q2),
     "Q3": (1, "Same family and underlying: R1-03 K1-cp3-01 prior-day close-location (MYM traded, 08:30 CT entry to "
               "[quote removed: 18 words]"
               "same handoff signals is a close variant; R1-01 MES family overlap.")},
    {"dossier": "YM|F10", "ids": id_range("C025", "C030", "15, 30", 15),
     "Q1": (2, F10_Q1_15), "Q2": (2, F10_Q2),
     "Q3": (2, "[quote removed: 19 words]"
               "features without book data (other family); R1-20 is an execution line.")},
    {"dossier": "YM|F11", "ids": id_range("C031", "C036", "15, 30", 15),
     "Q1": (1, F11_Q1), "Q2": (2, F11_Q2),
     "Q3": (1, "[quote removed: 19 words]"
               "and R1-03 K1-cp2-01 ORB (MYM traded) are closed; R1-01 MES and R1-21 ZM family overlap.")},
    {"dossier": "YM|F12", "ids": id_range("C037", "C042", "15, 30", 15),
     "Q1": (3, F12_Q1), "Q2": (2, F12_Q2), "Q3": (2, F12_Q3_FAM)},
    # ------------------------------------------------------------------ MYM
    {"dossier": "MYM|F01", "ids": [("C043", "30, 60", 30), ("C044", "30, 60, 120", 30)],
     "Q1": (3, "As YM|F01 (same underlying): identified hedging flow into the close; YM row F01.E02 mostly pre-2015, "
               "post-2015 evidence cousin, conditional or flat (F01.E10, F01.E11, F01.E14); shortest member 30 = the "
               "documented horizon."),
     "Q2": (3, "[quote removed: 18 words]"
               "gross (F01.E04), so 3 not 4."),
     "Q3": (1, "Close variant: R1-13 E16-H1 pooled incl. YM; R1-03 K1-cp1-01 on MYM itself (first-half-hour momentum "
               "[quote removed: 16 words]"
               "family); no single-product run of the documented configuration.")},
    {"dossier": "MYM|F04", "ids": [("C045", "30, 60", 30), ("C046", "30, 60, 120", 30)],
     "Q1": (2, "[quote removed: 18 words]"
               "absorption per F04.E01 and F04.E08 (abstract)."),
     "Q2": (2, F04_Q2),
     "Q3": (2, "[quote removed: 16 words]"
               "configuration closed on MYM or YM.")},
    {"dossier": "MYM|F05", "ids": [("C047", "30, 60", 30), ("C048", "30, 60, 120", 30)],
     "Q1": (2, F05_Q1), "Q2": (2, F05_Q2), "Q3": (2, F05_Q3)},
    {"dossier": "MYM|F08", "ids": [("C049", "30, 60", 30), ("C050", "30, 60, 120", 30)],
     "Q1": (3, F08_Q1_30), "Q2": (2, F08_Q2),
     "Q3": (1, "[quote removed: 16 words]"
               "[quote removed: 19 words]"
               "variant; R1-01 MES family overlap.")},
    {"dossier": "MYM|F10", "ids": [("C051", "30, 60", 30), ("C052", "30, 60, 120", 30)],
     "Q1": (2, F10_Q1_30), "Q2": (2, F10_Q2),
     "Q3": (2, "[quote removed: 18 words]"
               "book data (other family); R1-20 is an execution line.")},
    {"dossier": "MYM|F11", "ids": [("C053", "30, 60", 30), ("C054", "30, 60, 120", 30)],
     "Q1": (1, "[quote removed: 17 words]"
               "[quote removed: 16 words]"),
     "Q2": (2, F11_Q2),
     "Q3": (1, "[quote removed: 19 words]"
               "[quote removed: 17 words]"
               "closed ML configuration."),
     "override": {"C054": {"Q3": (1, "Close variant: R1-11 MYM Gate 0 ML over 64 bar features tested this product at "
                                     "h60 and h120, both band members, with a superset feature space; R1-03 K1-cp2-01 "
                                     "ORB on MYM; an own-price-path rule is narrower than the closed ML configuration.")}}},
    {"dossier": "MYM|F12", "ids": [("C055", "30, 60", 30), ("C056", "30, 60, 120", 30)],
     "Q1": (3, F12_Q1), "Q2": (2, F12_Q2), "Q3": (2, F12_Q3_FAM)},
    # ------------------------------------------------------------------ MNQ
    {"dossier": "MNQ|F01", "ids": id_range("C057", "C061", "15, 30", 15),
     "Q1": (3, "[quote removed: 16 words]"
               "[quote removed: 17 words]"
               "conditional or flat (F01.E10, F01.E11)."),
     "Q2": (3, "[quote removed: 17 words]"
               "(F01.E04), so 3 not 4; the registered net test on this path is negative (F01.E14)."),
     "Q3": (0, "[quote removed: 17 words]"
               "[quote removed: 17 words]"
               "MNQ and R1-15 r_ROD ML on NQ are also closed.")},
    {"dossier": "MNQ|F04", "ids": id_range("C062", "C066", "15, 30", 15),
     "Q1": (2, F04_Q1), "Q2": (2, F04_Q2),
     "Q3": (2, "[quote removed: 18 words]"
               "not a ban (LR-R1).")},
    {"dossier": "MNQ|F05", "ids": id_range("C067", "C071", "15, 30", 15),
     "Q1": (2, F05_Q1), "Q2": (2, F05_Q2), "Q3": (2, F05_Q3)},
    {"dossier": "MNQ|F08", "ids": id_range("C072", "C076", "15, 30", 15),
     "Q1": (3, F08_Q1_15), "Q2": (2, F08_Q2),
     "Q3": (1, "Same family and underlying: R1-03 K1-cp3-01 prior-day close-location (MNQ traded, 08:30 CT to flat), "
               "[quote removed: 17 words]"
               "handoff signals is a close variant; R1-01 MES family overlap.")},
    {"dossier": "MNQ|F10", "ids": id_range("C077", "C081", "15, 30", 15),
     "Q1": (2, F10_Q1_15), "Q2": (2, F10_Q2),
     "Q3": (2, "[quote removed: 18 words]"
               "[quote removed: 16 words]")},
    {"dossier": "MNQ|F11", "ids": id_range("C082", "C086", "15, 30", 15),
     "Q1": (1, "[quote removed: 19 words]"
               "[quote removed: 20 words]"
               "on NQ 15-min; near 0, but not a full-text contradiction at 15-30 min."),
     "Q2": (0, "[quote removed: 16 words]"
               "[quote removed: 18 words]"
               "(F11.E01); the 0 rests on full-text and reused rows, not abstracts."),
     "Q3": (1, "[quote removed: 18 words]"
               "[quote removed: 19 words]"
               "closed; R1-19 noise-area momentum is an evidence finding.")},
    {"dossier": "MNQ|F12", "ids": id_range("C087", "C091", "15, 30", 15),
     "Q1": (3, F12_Q1), "Q2": (2, F12_Q2),
     "Q3": (1, "[quote removed: 17 words]"
               "[quote removed: 16 words]"
               "but negative-GEX close momentum on all days would re-test R1-14.")},
    # ------------------------------------------------------------------ RTY
    {"dossier": "RTY|F01", "ids": id_range("C092", "C096", "15, 30", 15),
     "Q1": (3, "[quote removed: 16 words]"
               "and IWM OOS R2 2.43% 2000-2013 (F01.E05); post-2015 evidence is cousin, conditional or flat (F01.E10, "
               "F01.E11, F01.E14)."),
     "Q2": (3, "[quote removed: 17 words]"
               "not 4; same-index ETF OOS (F01.E05); pooled program test incl. RTY net negative (F01.E15)."),
     "Q3": (1, "[quote removed: 19 words]"
               "[quote removed: 16 words]"
               "documented C-30 configuration was never run singly on RTY.")},
    {"dossier": "RTY|F04", "ids": id_range("C097", "C101", "15, 30", 15),
     "Q1": (2, F04_Q1), "Q2": (2, F04_Q2),
     "Q3": (2, "[quote removed: 18 words]"
               "not a ban (LR-R1).")},
    {"dossier": "RTY|F05", "ids": id_range("C102", "C106", "15, 30", 15),
     "Q1": (2, F05_Q1), "Q2": (2, F05_Q2), "Q3": (2, F05_Q3)},
    {"dossier": "RTY|F08", "ids": id_range("C107", "C111", "15, 30", 15),
     "Q1": (3, F08_Q1_15), "Q2": (2, F08_Q2),
     "Q3": (1, "Same family and underlying: R1-03 K1-cp3-01 prior-day close-location (M2K traded, RTY path, 08:30 CT "
               "[quote removed: 21 words]"
               "variant; R1-01 MES family overlap.")},
    {"dossier": "RTY|F09", "ids": id_range("C112", "C116", "15, 30", 15),
     "Q1": (2, "[quote removed: 17 words]"
               "[quote removed: 16 words]"
               "seconds on NQ; M2K-RTY is arbitrage-tight (F09.E10)."),
     "Q2": (2, "Preprint in sample on this underlying (F09.E06, Russell futures on ICE, full text), not peer-reviewed "
               "and not a trading test, so below 3: other-venue evidence."),
     "Q3": (2, "[quote removed: 18 words]"
               "S1/S2 on ZM; no cross-market configuration closed on RTY or M2K.")},
    {"dossier": "RTY|F10", "ids": id_range("C117", "C121", "15, 30", 15),
     "Q1": (2, F10_Q1_15), "Q2": (2, F10_Q2),
     "Q3": (2, "[quote removed: 18 words]"
               "(other family); R1-20 is an execution line.")},
    {"dossier": "RTY|F11", "ids": id_range("C122", "C126", "15, 30", 15),
     "Q1": (1, F11_Q1), "Q2": (2, F11_Q2),
     "Q3": (1, "[quote removed: 18 words]"
               "[quote removed: 18 words]")},
    {"dossier": "RTY|F12", "ids": id_range("C127", "C131", "15, 30", 15),
     "Q1": (3, F12_Q1), "Q2": (2, F12_Q2), "Q3": (2, F12_Q3_FAM)},
]
