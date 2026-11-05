"""Stage E.36 P4.2 search-proof generator (ProofCoder): synthetic minute rows on ZL's grid, null and planted.

Protocol v1.1 P4.2 ("As E.32 P4.2 ... F3 to F10 on a synthetic MBP-1 stream"), E.32 P4.2 (search proofs: "synthetic
minute rows on the real decision grid G_h(D), the 796 OOF dates and the P3.6 exclusion calendar (the 20 burn-in dates
as history; mids, touch prices, labels and the ... feature columns generated to match the data facts' rates)"), with
P0.4's substitutions: ZL is the traded leg, f = 0.880, S5 -> S_pool (43 columns), FH15 and TB30. Adapted from E.33's
synth33.py (sha256 5a5ed5b9...). Per seed it writes tables in the INTERFACE36 3.1 (features) and 3.2 (labels) schemas.
Everything is synthetic except the calendar (cal36: trade dates, P1.4 exclusions, P3.6 rule-3 release instants, C.7,
C.10) and the touch-spread distribution, measured as a book state on the 20 B3 dates (RULES36 rule 4; the counts are
copied below from work/ProofCoder/zl_spread_b3.json, written by work/ProofCoder/measure_spread36.py).

Generator (ZL ticks of 0.01 cents/lb; every choice is a reading in work/ProofCoder_readings.md):
  Open-time axis per date: minute marks t_j = 08:35 + j min, j = -PRE..278 (j = 0..277 the grid marks, 278 = 13:13).
  Three sample points per minute: A_j = t_j (features, sigma), B_j = t_j + L (entries, FH exits, TB barrier checks),
  C_j = t_j + 2L (TB exit fills at tau + L); L = 1 s (P0.3).                                 [READING ProofCoder-3]
  Volatility (ProofCoder-1): sigma_D = exp(mu + a_D), a_D = PHI a_{D-1} + SD sqrt(1 - PHI^2) e_D (PHI 0.90, SD 0.20),
    mu = 0.5 ln(V1) - SD^2 with V1 = (20.37^2 - 1/6)/15, so E[sigma_D^2] x 15 + 1/6 = 20.37^2 (P0.5 sigma_15).
  Plant (ProofCoder-4): z_j unit-variance Gaussian AR(1), phi = exp(-1/5); F10_1(t_j) = clip(z_j / sqrt(2/pi), +-5).
  Latent price: X(B_j) - X(A_j) = beta z_j / 60 + sigma_D sqrt(1/60) e1,  X(C_j) - X(B_j) = beta z_j / 60 +
    sigma_D sqrt(1/60) e2,  X(A_{j+1}) - X(C_j) = beta z_j 58/60 + sigma_D sqrt(58/60) e3  (e i.i.d. N(0, 1)).
    Null seeds: beta = 0 (X is a martingale; no feature carries signal). Planted: beta = PLANT_BETA (calibrate()).
  Touch (ProofCoder-2): spread s in {1, ..., 5} ticks (5 = 5 or more), s(A_j) ~ pi i.i.d.; s(B_j) = s(A_j) with
    probability KEEP_AB else a fresh draw from pi; s(C_j) = s(B_j) with probability KEEP_BC else fresh; pi and the
    keep probabilities from the B3 counts. bid = floor(X) - s//2 (s odd) or floor(X + 0.5) - s//2 (s even); ask =
    bid + s. Both sides always exist, no price limit: P3.6 rules 5-6 and P3.2's fallbacks never fire (flags 0).
  Labels (P3.3, P3.4, P3.7): FH15: N_long = bid(B_{i+15}) - ask(B_i) - f, N_short = bid(B_i) - ask(B_{i+15}) - f.
    TB30: m0 = M(B_i), b = 1.0 sigma_ZL(D) sqrt(30); tau = the first B_{i+k}, k = 1..30, with M - m0 >= b or <= -b
    (else the vertical B_{i+30}); exit fill at tau + L = C_{i+k}. Rows: G_h(D) = {0..277-h}; entry_ok = not excluded
    (P1.4) and the span [t, t + L + h] meets no [R - 2 min, R + 30 min] (P3.6 rule 3); row_ok = entry_ok.
  sigma_ZL(D): population SD of the 1-minute mid changes at the A marks j = 0..278 of the 20 dates before D (P0.3).
  Features (43, INTERFACE36 2): from the synthetic ZL path where the protocol's definition uses ZL's own book (C.3,
    C.6, L1, L2.7-L2.9, F10.4-F10.6, F10.12), from independent ZS and ZM bar-close walks (L1, L2), from the calendar
    (C.1, C.2, C.7-C.10, C.15), and noise processes independent of the path otherwise (ProofCoder-5).

CLI:
  uv run python synth36.py write --seed S --root DIR [--kind null|planted] [--n-oof N]
  uv run python synth36.py calibrate --out FILE [--draws K]
  uv run python synth36.py oracle --seed S [--kind ...]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
for _p in (str(REPO), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ---------------------------------------------------------------- declared generator constants
NS = 1_000_000_000
L_NS = NS                      # L = 1.000 s (selection; P0.3)
MIN_NS = 60 * NS
FEE = 0.880                    # f, ZL ticks per round trip (P0.3; Topstep USD 5.28 / USD 6.00)
N_BURN = 20                    # P1.4
N_OOF = 796
N_FEAT_MIN = 263               # feature minutes i = 0..262 (INTERFACE36 3.1)
LAST_MARK = 278                # A marks j = 0..278 = 08:35..13:13 (sigma intervals, P0.3)
PRE = 120                      # open-time minutes before 08:35 kept for look-backs (L1.2 needs 120)
NJ = PRE + LAST_MARK + 1       # minutes j = -120..278
SIGMA_15_TARGET = 20.37        # P0.5: ZL day-session SD of 15-minute mid changes, ticks (ProofCoder-1)
LOGVOL_SD, LOGVOL_PHI = 0.20, 0.90   # E.33 READING P-VOL: log sigma_D AR(1) across dates
RELEASE_PRE_NS, RELEASE_POST_NS = 2 * MIN_NS, 30 * MIN_NS   # P3.6 rule 3
TB_KAPPA = 1.0                 # P3.4
# ProofCoder-2: ZL touch spreads (ticks) as of t and t + L at the 278 minute marks of the 20 B3 dates (book states
# only), pooled; 5 = "5 or more" (44 of 11,120 states); and the states with s(u) = s(u + 1 s), folded at 5.
SPREAD_SUPPORT = (1, 2, 3, 4, 5)
SPREAD_COUNTS = (3426, 6029, 1435, 186, 44)
SPREAD_EQ_AB = (3792, 5560)    # (s(t), s(t + L)) equal / pairs
SPREAD_EQ_BC = (3887, 5560)    # (s(t + L), s(t + 2L)) equal / pairs
PLANT_FEATURE = "F10_1"        # the lead's declaration (OFI_5, chosen by position)
PLANT_PHI = math.exp(-1.0 / 5.0)     # ProofCoder-4: 5-minute memory
PLANT_BETA = 0.6224                  # ticks of drift per minute per unit of z; calibrate() 2026-10-29 19:30 PDT
#                                      (ProofCoder-6; work/ProofCoder_calibration.json)
SEED_TAG = 20261029
NULL_SEEDS = tuple(range(1, 21))
PLANTED_SEEDS = tuple(range(101, 121))
LABELS = {"F15": ("FH", 15), "T30": ("TB", 30)}
TARGET_ORACLE_SR = 0.35
SQRT_2_OVER_PI = math.sqrt(2.0 / math.pi)
# ProofCoder-5: leader and volume constants of the synthetic world (no signal; design choices)
SIGMA_ZS_TICKS, SIGMA_ZM_TICKS = 2.2, 3.15     # 1-minute SD of the ZS and ZM bar-close walks, their ticks
LEVEL_ZL, LEVEL_ZS, LEVEL_ZM = 6000.0, 5600.0, 4000.0   # ticks: 60 c/lb, 1400 c/bu, 400 USD/st
LEVEL_SD_FRAC = 0.05
VOL_MEAN = {"ZL": 25.0, "ZS": 120.0, "ZM": 50.0}        # contracts per minute
VOL_LOGSD, VOL_PHI = 0.5, 0.90
SV_KAPPA, SV_NOISE = 1.0, 8.0        # signed ZL volume per minute = SV_KAPPA dM + SV_NOISE e (contemporaneous)
TICK_C_PER_LB, TICK_C_PER_BU, TICK_USD_PER_ST = 0.01, 0.25, 0.10   # ZL, ZS, ZM ticks (P0.3)

_FAMILIES = (("C", (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15)), ("L1", tuple(range(1, 9))),
             ("L2", tuple(range(1, 10))), ("F10", tuple(range(1, 13))))
FEATURE_COLUMNS = tuple(f"{fam}_{j}" for fam, idx in _FAMILIES for j in idx)
LABEL_COLUMNS = ("i", "t_ns", "entry_ok", "row_ok", "y", "n_long", "n_short", "w", "span_end_ns") + tuple(
    f"{s}_{f}" for s in ("long", "short") for f in ("made", "net", "entry_ns", "exit_ns", "flags")) + (
    "mid_move",)                     # INTERFACE36 3.2: M(t + L + h) - M(t + L); reported only
CLIP = 5.0
# P4 G4: clipped after their own normalisation; L1.4, L1.6, L1.8 computed from the clipped L1.1, then clipped
CLIPPED = frozenset(["C_5", "L1_1", "L1_2", "L1_3", "L1_4", "L1_6", "L1_8", "F10_1", "F10_2", "F10_3", "F10_10",
                     "F10_11", "F10_12"] + [f"L2_{k}" for k in range(1, 10)])
assert len(FEATURE_COLUMNS) == 43 and len(CLIPPED) == 22 and 0.0 < FEE < 1.0


def kind_of_seed(seed: int) -> str:
    """P4.2: seeds 1-20 null, 101-120 planted; any other seed needs an explicit kind."""
    if seed in NULL_SEEDS:
        return "null"
    if seed in PLANTED_SEEDS:
        return "planted"
    raise ValueError(f"seed {seed} is not a proof seed; pass the kind explicitly")


def beta_of(kind: str) -> float:
    if kind == "null":
        return 0.0
    if kind == "planted":
        if not PLANT_BETA > 0:
            raise RuntimeError("PLANT_BETA is not calibrated")
        return PLANT_BETA
    raise ValueError(f"kind {kind!r}")


# ---------------------------------------------------------------- spread model (ProofCoder-2)
def spread_pmf() -> np.ndarray:
    c = np.asarray(SPREAD_COUNTS, dtype=np.float64)
    return c / c.sum()


def keep_prob(eq: tuple) -> float:
    """[quote removed: 21 words]"""
    s2 = float(np.sum(spread_pmf() ** 2))
    p = (eq[0] / eq[1] - s2) / (1.0 - s2)
    if not 0.0 <= p < 1.0:
        raise ValueError(f"keep probability {p}")
    return p


KEEP_AB, KEEP_BC = keep_prob(SPREAD_EQ_AB), keep_prob(SPREAD_EQ_BC)


def _categorical(u: np.ndarray) -> np.ndarray:
    cdf = np.cumsum(spread_pmf())
    cdf[-1] = 1.0
    return np.asarray(SPREAD_SUPPORT, dtype=np.int64)[np.searchsorted(cdf, u, side="right")]


def draw_spreads(rng: np.random.Generator, n_dates: int) -> np.ndarray:
    """[quote removed: 19 words]"""
    u = rng.random((816, NJ, 5))[:n_dates]
    s_a = _categorical(u[:, :, 0])
    s_b = np.where(u[:, :, 1] < KEEP_AB, s_a, _categorical(u[:, :, 2]))
    s_c = np.where(u[:, :, 3] < KEEP_BC, s_b, _categorical(u[:, :, 4]))
    return np.stack([s_a, s_b, s_c], axis=2)


def touch(x: np.ndarray, s: np.ndarray) -> tuple:
    """[quote removed: 21 words]"""
    base = np.where(s % 2 == 1, np.floor(x), np.floor(x + 0.5))
    bid = (base - (s // 2)).astype(np.int64)
    return bid, bid + s.astype(np.int64)


# ---------------------------------------------------------------- calendar (real dates, from cal36)
@dataclass(frozen=True)
class Calendar:
    dates: tuple            # trade dates "YYYY-MM-DD": 20 burn-in, then the OOF dates
    t0_ns: np.ndarray       # 08:35:00 CT of each date (UTC ns)
    excluded: np.ndarray    # P1.4 (rule 4)
    releases: tuple         # P3.6 rule 3 instants R per date
    c7: np.ndarray          # C.7 = min(cal36.expiry_trade_dates(D), 60) / 60
    c8: np.ndarray          # 1 if D carries a rule-3 release
    c10: np.ndarray         # Monday or first trade date after a full closure
    c15: np.ndarray         # June, July or August
    zl_front: tuple         # cal36.zl_front (written to _day only)

    @property
    def n_oof(self) -> int:
        return len(self.dates) - N_BURN


@lru_cache(maxsize=4)
def load_calendar(n_oof: int | None = None) -> Calendar:
    """The 816 trade dates (or the burn-in and the first n_oof OOF dates) with cal36's calendar fields. cal36 reads
    calendars, manifests, the release CSVs and the ZL definition records (C.7); no book, bar or outcome."""
    import cal36
    days = cal36.trade_dates()
    if len(days) != N_BURN + N_OOF or list(cal36.burn_in()) != days[:N_BURN]:
        raise RuntimeError("cal36 calendar size")
    if n_oof is not None:
        if not 1 <= n_oof <= N_OOF:
            raise ValueError(f"n_oof {n_oof}")
        days = days[:N_BURN + n_oof]
    c7 = []
    for d in days:
        n = cal36.expiry_trade_dates(d)
        c7.append(min(n, 60) / 60.0 if n is not None else 0.0)
    return Calendar(
        dates=tuple(d.isoformat() for d in days),
        t0_ns=np.array([cal36.ct_ns(d, "08:35:00") for d in days], dtype=np.int64),
        excluded=np.array([cal36.excluded(d)[0] for d in days], dtype=bool),
        releases=tuple(tuple(int(r) for r in cal36.releases(d)) for d in days),
        c7=np.array(c7),
        c8=np.array([1.0 if cal36.releases(d) else 0.0 for d in days]),
        c10=np.array([1.0 if cal36.monday_or_after_closure(d) else 0.0 for d in days]),
        c15=np.array([1.0 if cal36.jja(d) else 0.0 for d in days]),
        zl_front=tuple(int(cal36.zl_front(d)) for d in days))


# ---------------------------------------------------------------- random streams
_STREAMS = ("vol", "plant", "diffusion", "spread", "level", "ctx", "leaders", "volume", "sv", "ofi", "book")


def streams(seed: int) -> dict:
    """Independent PCG64 streams per component, so a component's draws never depend on another's."""
    root = np.random.SeedSequence(entropy=[SEED_TAG, int(seed)])
    return {name: np.random.Generator(np.random.PCG64(child))
            for name, child in zip(_STREAMS, root.spawn(len(_STREAMS)), strict=True)}


def ar1(rng: np.random.Generator, shape: tuple, phi: float) -> np.ndarray:
    """Unit-variance stationary Gaussian AR(1) along axis 1 (minutes); shape (dates, minutes)."""
    eps = rng.standard_normal(shape)
    out = np.empty(shape)
    out[:, 0] = eps[:, 0]
    c = math.sqrt(1.0 - phi * phi)
    for j in range(1, shape[1]):
        out[:, j] = phi * out[:, j - 1] + c * eps[:, j]
    return out


def window_sum(x: np.ndarray, k: int) -> np.ndarray:
    """[quote removed: 19 words]"""
    c = np.cumsum(x, axis=1)
    out = c.copy()
    out[:, k:] = c[:, k:] - c[:, :-k]
    return out


def log_sigma_mean() -> float:
    """mu of log sigma_D: 15 E[sigma_D^2] + 1/6 (two uniform mid roundings) = 20.37^2 (ProofCoder-1)."""
    target_var_1m = (SIGMA_15_TARGET ** 2 - 1.0 / 6.0) / 15.0
    return 0.5 * math.log(target_var_1m) - LOGVOL_SD ** 2


def trailing_sigma(marks: np.ndarray) -> np.ndarray:
    """P0.3 sigma_X(D): population SD of the 1-minute changes at the marks j = 0..278 of the 20 dates before D
    (marks: (dates, 279) prices in ticks; NaN on the burn-in dates)."""
    d1 = np.diff(marks, axis=1)
    out = np.full(marks.shape[0], np.nan)
    for d in range(N_BURN, marks.shape[0]):
        out[d] = float(np.std(d1[d - N_BURN:d].ravel()))
    return out


# ---------------------------------------------------------------- the ZL price path
@dataclass
class Path_:
    sigma: np.ndarray       # true sigma_D (ticks/min of X), per date
    z: np.ndarray           # planted latent, (dates, NJ)
    bid: np.ndarray         # (dates, NJ, 3) integer ticks at A_j, B_j, C_j
    ask: np.ndarray
    spread: np.ndarray      # (dates, NJ, 3) ticks
    sigma_zl: np.ndarray    # sigma_ZL(D) from the 20 previous dates (NaN when undefined)


def mid_a(path: Path_) -> np.ndarray:
    return (path.bid[:, :, 0] + path.ask[:, :, 0]) / 2.0


def with_sigma(path: Path_) -> Path_:
    """The path with sigma_ZL(D) recomputed from its own A-point mids (P0.3)."""
    return replace(path, sigma_zl=trailing_sigma(mid_a(path)[:, PRE:PRE + LAST_MARK + 1]))


def make_path(seed: int, beta: float, n_dates: int, rng: dict | None = None) -> Path_:
    rng = rng or streams(seed)
    a = np.empty(816)
    e = rng["vol"].standard_normal(816)
    a[0] = LOGVOL_SD * e[0]
    for d in range(1, 816):
        a[d] = LOGVOL_PHI * a[d - 1] + LOGVOL_SD * math.sqrt(1 - LOGVOL_PHI ** 2) * e[d]
    sigma = np.exp(log_sigma_mean() + a)[:n_dates]
    z = ar1(rng["plant"], (816, NJ), PLANT_PHI)[:n_dates]
    eps = rng["diffusion"].standard_normal((816, NJ, 3))[:n_dates]
    spread = draw_spreads(rng["spread"], n_dates)
    level = (LEVEL_ZL * (1.0 + LEVEL_SD_FRAC * rng["level"].standard_normal(816)) + rng["level"].random(816))[:n_dates]
    return build_path(sigma, z, eps, spread, level, beta)


def build_path(sigma: np.ndarray, z: np.ndarray, eps: np.ndarray, spread: np.ndarray, level: np.ndarray,
               beta: float) -> Path_:
    """The latent price at A, B, C from its draws (the docstring's equations): the drift over minute j is beta z_j,
    z_j known at t_j, so X(A_{j+1}) and every earlier point use z only up to z_j."""
    n_dates = len(sigma)
    s = sigma[:, None]
    d_ab = beta * z / 60.0 + s * math.sqrt(1 / 60.0) * eps[:, :, 0]
    d_bc = beta * z / 60.0 + s * math.sqrt(1 / 60.0) * eps[:, :, 1]
    d_ca = beta * z * (58.0 / 60.0) + s * math.sqrt(58 / 60.0) * eps[:, :, 2]
    total = d_ab + d_bc + d_ca
    xa = level[:, None] + np.concatenate([np.zeros((n_dates, 1)), np.cumsum(total[:, :-1], axis=1)], axis=1)
    x = np.stack([xa, xa + d_ab, xa + d_ab + d_bc], axis=2)
    bid, ask = touch(x, spread)
    return with_sigma(Path_(sigma, z, bid, ask, spread, None))


# ---------------------------------------------------------------- leaders and volumes (ProofCoder-5)
@dataclass
class Leaders:
    s: np.ndarray           # ZS rule-B bar close at t_j (ZS ticks), (dates, NJ)
    m: np.ndarray           # ZM rule-B bar close at t_j (ZM ticks)
    vol: dict               # per root: contracts in (t_{j-1}, t_j] (ZL trades; ZS, ZM bar volumes)
    sigma_zs: np.ndarray
    sigma_zm: np.ndarray


def make_leaders(rng: dict, n_dates: int) -> Leaders:
    g = rng["leaders"]
    out = {}
    for name, lvl, sd in (("s", LEVEL_ZS, SIGMA_ZS_TICKS), ("m", LEVEL_ZM, SIGMA_ZM_TICKS)):
        base = lvl * (1.0 + LEVEL_SD_FRAC * g.standard_normal(816))
        walk = base[:, None] + np.cumsum(sd * g.standard_normal((816, NJ)), axis=1)
        out[name] = np.round(walk)[:n_dates]          # bar closes are trade prices on the tick grid
    v = rng["volume"]
    vol = {r: (VOL_MEAN[r] * np.exp(VOL_LOGSD * ar1(v, (816, NJ), VOL_PHI) - 0.5 * VOL_LOGSD ** 2))[:n_dates]
           for r in ("ZL", "ZS", "ZM")}
    marks = slice(PRE, PRE + LAST_MARK + 1)
    return Leaders(out["s"], out["m"], vol, trailing_sigma(out["s"][:, marks]), trailing_sigma(out["m"][:, marks]))


# ---------------------------------------------------------------- features (INTERFACE36 3.1)
def _clip(x: np.ndarray) -> np.ndarray:
    return np.clip(x, -CLIP, CLIP)


def rolling_z(c: np.ndarray, k: int) -> np.ndarray:
    """[quote removed: 21 words]"""
    c0 = c - c[:, :1]
    s1 = np.concatenate([np.zeros((c.shape[0], 1)), np.cumsum(c0, axis=1)], axis=1)
    s2 = np.concatenate([np.zeros((c.shape[0], 1)), np.cumsum(c0 * c0, axis=1)], axis=1)
    out = np.zeros_like(c)
    hi = np.arange(k, c.shape[1])                     # column of t; window columns t-k..t-1
    mean = (s1[:, hi] - s1[:, hi - k]) / k
    var = np.maximum((s2[:, hi] - s2[:, hi - k]) / k - mean * mean, 0.0)
    sd = np.sqrt(var)
    out[:, hi] = np.where(sd > 1e-12, (c0[:, hi] - mean) / np.where(sd > 1e-12, sd, 1.0), 0.0)
    return out


def l13_fits(cal: Calendar, o_c: np.ndarray, s_c: np.ndarray, m_u: np.ndarray) -> dict:
    """L1.3 per date D >= 10: centred OLS O = a + b_S S + b_M M on the marks 08:35-13:13 of the 10 dates before D,
    release marks [R - 2, R + 30] min excluded; sd_e = population SD of the fit residual in ZL ticks."""
    nd = o_c.shape[0]
    marks = np.arange(PRE, PRE + LAST_MARK + 1)
    keep = np.ones((nd, len(marks)), dtype=bool)
    for d in range(nd):
        t = cal.t0_ns[d] + (marks - PRE) * MIN_NS
        for r in cal.releases[d]:
            keep[d] &= ~((t >= r - RELEASE_PRE_NS) & (t <= r + RELEASE_POST_NS))
    fit = {"a": np.full(nd, np.nan), "b_s": np.full(nd, np.nan), "b_m": np.full(nd, np.nan),
           "sd_e": np.full(nd, np.nan)}
    for d in range(10, nd):
        rows = slice(d - 10, d)
        k = keep[rows]
        y = o_c[rows][:, marks][k]
        x = np.column_stack([s_c[rows][:, marks][k], m_u[rows][:, marks][k]])
        xm, ym = x.mean(axis=0), y.mean()
        b, *_ = np.linalg.lstsq(x - xm, y - ym, rcond=None)
        resid = (y - ym) - (x - xm) @ b
        fit["a"][d], fit["b_s"][d], fit["b_m"][d] = ym - xm @ b, b[0], b[1]
        fit["sd_e"][d] = float(np.std(resid)) / TICK_C_PER_LB
    return fit


def rolling_slope(x: np.ndarray, y: np.ndarray, k: int) -> np.ndarray:
    """[quote removed: 20 words]"""
    def ws(v):
        return window_sum(v, k)
    sx, sy, sxx, sxy = ws(x), ws(y), ws(x * x), ws(x * y)
    den = k * sxx - sx * sx
    out = np.where(den > 0, (k * sxy - sx * sy) / np.where(den > 0, den, 1.0), np.nan)
    out[:, :k] = np.nan
    return out


def make_features(seed: int, cal: Calendar, path: Path_, leaders: Leaders, rng: dict | None = None) -> np.ndarray:
    """(OOF dates, 263, 43) float64. Feature minute i is column PRE + i; every value uses columns <= PRE + i of its
    own date and whole earlier dates only."""
    rng = rng or streams(seed)
    nd = len(cal.dates)
    oof = slice(N_BURN, nd)
    no = nd - N_BURN
    j_i = PRE + np.arange(N_FEAT_MIN)
    i = np.arange(N_FEAT_MIN, dtype=np.float64)
    out: dict = {}
    m = mid_a(path)                                     # ZL mid at A_j, ticks
    sig = path.sigma_zl[oof][:, None]

    # C context (P4 C; C.11-C.13 = 1: every family valid, E.33 READING P-FLAGS)
    out["C_1"] = np.broadcast_to(i / 278.0, (no, N_FEAT_MIN))
    out["C_2"] = out["C_1"] ** 2
    out["C_3"] = np.minimum(path.spread[oof][:, j_i, 0], 5.0).astype(np.float64)
    ctx = rng["ctx"]
    out["C_4"] = 3.2 + 0.4 * ar1(ctx, (816, NJ), 0.90)[oof][:, j_i]
    v15 = window_sum(leaders.vol["ZL"], 15)              # ZL contracts in (t - 15, t]
    vbar = np.full_like(v15, np.nan)
    for d in range(N_BURN, nd):
        vbar[d] = v15[d - N_BURN:d].mean(axis=0)          # same minute of day, 20 prior dates (C.5)
    out["C_5"] = np.log((v15[oof][:, j_i] + 1.0) / (vbar[oof][:, j_i] + 1.0))
    out["C_6"] = np.broadcast_to(np.log(sig), (no, N_FEAT_MIN))
    out["C_7"] = np.broadcast_to(cal.c7[oof][:, None], (no, N_FEAT_MIN))
    out["C_8"] = np.broadcast_to(cal.c8[oof][:, None], (no, N_FEAT_MIN))
    out["C_9"] = out["C_8"] * (i >= 175)[None, :]      # 11:30 = 08:35 + 175 min
    out["C_10"] = np.broadcast_to(cal.c10[oof][:, None], (no, N_FEAT_MIN))
    for k in (11, 12, 13):
        out[f"C_{k}"] = np.ones((no, N_FEAT_MIN))
    out["C_15"] = np.broadcast_to(cal.c15[oof][:, None], (no, N_FEAT_MIN))

    # F09c crush (L1): C = 11 O + 2.2 M - S, O cents/lb, M USD/st, S cents/bu (P4 F09c)
    o_c, s_c, m_u = m * TICK_C_PER_LB, leaders.s * TICK_C_PER_BU, leaders.m * TICK_USD_PER_ST
    crush = 11.0 * o_c + 2.2 * m_u - s_c
    z30 = _clip(rolling_z(crush, 30))
    out["L1_1"] = z30[oof][:, j_i]
    out["L1_2"] = rolling_z(crush, 120)[oof][:, j_i]
    fit = l13_fits(cal, o_c, s_c, m_u)
    e_l = (o_c - fit["a"][:, None] - fit["b_s"][:, None] * s_c - fit["b_m"][:, None] * m_u) / TICK_C_PER_LB
    out["L1_3"] = (e_l / fit["sd_e"][:, None])[oof][:, j_i]
    out["L1_4"] = z30[oof][:, j_i] - z30[oof][:, j_i - 5]
    d30 = {k: v[:, j_i] - v[:, j_i - 30] for k, v in (("o", 11.0 * o_c[oof]), ("m", 2.2 * m_u[oof]), ("s", s_c[oof]))}
    den = np.abs(d30["o"]) + np.abs(d30["m"]) + np.abs(d30["s"])
    out["L1_5"] = np.where(den > 0, d30["o"] / np.where(den > 0, den, 1.0), 0.0)
    out["L1_6"] = out["L1_1"] * (1.0 - np.abs(out["L1_5"]))
    w = {r: window_sum(leaders.vol[r], 15)[oof][:, j_i] for r in ("ZL", "ZS", "ZM")}
    out["L1_7"] = w["ZL"] / (w["ZL"] + w["ZS"] + w["ZM"])
    out["L1_8"] = out["L1_1"] * out["L1_7"]

    # F09p propagation (L2)
    for n, k in enumerate((5, 15, 30)):
        out[f"L2_{n + 1}"] = (leaders.s[oof][:, j_i] - leaders.s[oof][:, j_i - k]) / (
            leaders.sigma_zs[oof][:, None] * math.sqrt(k))
        out[f"L2_{n + 4}"] = (leaders.m[oof][:, j_i] - leaders.m[oof][:, j_i - k]) / (
            leaders.sigma_zm[oof][:, None] * math.sqrt(k))
        d_s = s_c[oof][:, j_i] - s_c[oof][:, j_i - k]
        d_m = m_u[oof][:, j_i] - m_u[oof][:, j_i - k]
        d_o = o_c[oof][:, j_i] - o_c[oof][:, j_i - k]
        g_r = (fit["b_s"][oof][:, None] * d_s + fit["b_m"][oof][:, None] * d_m - d_o) / TICK_C_PER_LB
        out[f"L2_{n + 7}"] = g_r / (sig * math.sqrt(k))

    # F10 ZL order flow and book state; F10_1 is the planted feature (OFI_5)
    out["F10_1"] = path.z[oof][:, j_i] / SQRT_2_OVER_PI
    ofi = rng["ofi"].standard_normal((816, NJ))[:nd]
    for n, k in ((2, 15), (3, 30)):
        out[f"F10_{n}"] = window_sum(ofi, k)[oof][:, j_i] / (math.sqrt(k) * SQRT_2_OVER_PI)
    dm = np.zeros_like(m)
    dm[:, 1:] = np.diff(m, axis=1)                     # dM over (t_{j-1}, t_j]
    sv = SV_KAPPA * dm + SV_NOISE * rng["sv"].standard_normal((816, NJ))[:nd]
    for n, k in ((4, 5), (5, 15), (6, 30)):
        out[f"F10_{n}"] = np.clip(window_sum(sv, k) / window_sum(leaders.vol["ZL"], k), -1.0, 1.0)[oof][:, j_i]
    bk = rng["book"]
    qi = np.tanh(0.8 * ar1(bk, (816, NJ), 0.6))[:nd]
    out["F10_7"] = qi[oof][:, j_i]
    out["F10_8"] = (window_sum(qi, 5) / 5.0)[oof][:, j_i]
    out["F10_9"] = np.tanh(0.5 * window_sum(bk.standard_normal((816, NJ))[:nd], 5) / math.sqrt(5))[oof][:, j_i]
    sw_b, sw_s = bk.poisson(0.1, (816, NJ))[:nd], bk.poisson(0.1, (816, NJ))[:nd]
    out["F10_10"] = ((window_sum(sw_b, 15) - window_sum(sw_s, 15)) / 3.0)[oof][:, j_i]
    rf_b, rf_a = bk.poisson(0.2, (816, NJ))[:nd], bk.poisson(0.2, (816, NJ))[:nd]
    out["F10_11"] = ((window_sum(rf_b, 15) - window_sum(rf_a, 15)) / 2.0)[oof][:, j_i]
    slope = rolling_slope(sv, dm, 60)
    ref = np.full(nd, np.nan)
    for d in range(N_BURN, nd):                        # trailing 20-date reference median over the marks (E.32 0.3)
        ref[d] = float(np.median(slope[d - N_BURN:d, PRE:PRE + LAST_MARK + 1]))
    out["F10_12"] = np.where(np.abs(ref[oof])[:, None] > 0,
                             slope[oof][:, j_i] / np.abs(ref[oof])[:, None], 0.0)

    feats = np.empty((no, N_FEAT_MIN, len(FEATURE_COLUMNS)))
    for k, name in enumerate(FEATURE_COLUMNS):
        v = np.asarray(out[name], dtype=np.float64)
        feats[:, :, k] = _clip(v) if name in CLIPPED else v
    if not np.all(np.isfinite(feats)):
        bad = [FEATURE_COLUMNS[k] for k in range(feats.shape[2]) if not np.all(np.isfinite(feats[:, :, k]))]
        raise AssertionError(f"non-finite synthetic feature {bad}")
    return feats


# ---------------------------------------------------------------- labels (INTERFACE36 3.2)
def release_hit(t_ns: np.ndarray, end_ns: np.ndarray, releases) -> np.ndarray:
    """[quote removed: 21 words]"""
    hit = np.zeros(t_ns.shape, dtype=bool)
    for r in releases:
        hit |= (t_ns <= r + RELEASE_POST_NS) & (end_ns >= r - RELEASE_PRE_NS)
    return hit


def interval_bounds(t_ns: np.ndarray, end_ns: np.ndarray, t0: int) -> tuple:
    """First and last one-minute interval (index from t0) that the span [t, end] meets by more than 1 s (P3.7).
    Spans start on minute marks here."""
    if np.any((t_ns - t0) % MIN_NS):
        raise ValueError("spans must start on minute marks")
    lo = (t_ns - t0) // MIN_NS
    full = (end_ns - t0) // MIN_NS
    rem = (end_ns - t0) - full * MIN_NS
    hi = np.where(rem > NS, full, full - 1)
    return lo, hi


def uniqueness(t_ns: np.ndarray, end_ns: np.ndarray, t0: int) -> np.ndarray:
    """P3.7 average uniqueness of one date's rows (raw, no renormalisation); cross-checked against lab36."""
    lo, hi = interval_bounds(t_ns, end_ns, t0)
    if len(lo) == 0:
        return np.zeros(0)
    if np.any(hi < lo):
        raise ValueError("a span meets no interval by more than one second")
    diff = np.zeros(int(hi.max()) + 2)
    np.add.at(diff, lo, 1.0)
    np.add.at(diff, hi + 1, -1.0)
    c = np.cumsum(diff)[:-1]
    inv = np.where(c > 0, 1.0 / np.where(c > 0, c, 1.0), 0.0)
    pref = np.concatenate([[0.0], np.cumsum(inv)])
    return (pref[hi + 1] - pref[lo]) / (hi - lo + 1)


def make_labels(label: str, cal: Calendar, path: Path_) -> dict:
    """Label tables of every OOF date: dict of arrays (dates, rows), per INTERFACE36 3.2."""
    kind, h = LABELS[label]
    nd = len(cal.dates) - N_BURN
    n = LAST_MARK - h            # |G_h| = 278 - h rows, i = 0..277-h
    i = np.arange(n)
    oof = slice(N_BURN, len(cal.dates))
    bid, ask = path.bid[oof], path.ask[oof]
    jb = PRE + i
    t0 = cal.t0_ns[oof][:, None]
    t_ns = t0 + i[None, :] * MIN_NS
    entry_t = t_ns + L_NS
    ask_e, bid_e = ask[:, jb, 1], bid[:, jb, 1]
    if kind == "FH":
        jx = jb + h
        bid_x, ask_x = bid[:, jx, 1], ask[:, jx, 1]
        exit_t = t_ns + h * MIN_NS + L_NS
        n_long = (bid_x - ask_e).astype(np.float64) - FEE
        n_short = (bid_e - ask_x).astype(np.float64) - FEE
        y = np.where(n_long > 0, 1, np.where(n_short > 0, -1, 0)).astype(np.int8)
        if np.any((n_long > 0) & (n_short > 0)):
            raise AssertionError("N_long and N_short both positive (P3.3)")
    else:
        mid2_b = bid[:, :, 1] + ask[:, :, 1]
        two_b = 2.0 * TB_KAPPA * path.sigma_zl[oof] * math.sqrt(h)              # 2 b in mid2 units (P3.4)
        if not np.all(two_b > 0):
            raise AssertionError("TB needs sigma_ZL(D) > 0")
        win = np.stack([mid2_b[:, jb + k] for k in range(1, h + 1)], axis=2)    # B_{i+k}, k = 1..h
        d = (win - mid2_b[:, jb][:, :, None]).astype(np.float64)
        up = d >= two_b[:, None, None]
        dn = d <= -two_b[:, None, None]
        if np.any(up & dn):
            raise AssertionError("one update reached both barriers (P3.4)")
        hit = up | dn
        any_hit = hit.any(axis=2)
        k_star = np.where(any_hit, np.argmax(hit, axis=2) + 1, h)
        up_at = np.take_along_axis(up, (k_star - 1)[:, :, None], axis=2)[:, :, 0]
        y = np.where(any_hit, np.where(up_at, 1, -1), 0).astype(np.int8)
        jx = jb[None, :] + k_star
        bid_x = np.take_along_axis(bid[:, :, 2], jx, axis=1)
        ask_x = np.take_along_axis(ask[:, :, 2], jx, axis=1)
        exit_t = t_ns + k_star * MIN_NS + 2 * L_NS                              # tau + L = C_j
        n_long = (bid_x - ask_e).astype(np.float64) - FEE
        n_short = (bid_e - ask_x).astype(np.float64) - FEE
    entry_ok = np.zeros((nd, n), dtype=bool)
    for d in range(nd):
        if cal.excluded[N_BURN + d]:
            continue
        entry_ok[d] = ~release_hit(t_ns[d], t_ns[d] + L_NS + h * MIN_NS, cal.releases[N_BURN + d])
    row_ok = entry_ok.copy()              # the synthetic book: M_ZL(t) always valid, rule 5 never fires
    w = np.full((nd, n), np.nan)
    for d in range(nd):
        r = row_ok[d]
        if r.any():
            w[d, r] = uniqueness(t_ns[d, r], exit_t[d, r], int(cal.t0_ns[N_BURN + d]))
    out = {"i": np.broadcast_to(i.astype(np.int16), (nd, n)), "t_ns": t_ns.astype(np.int64),
           "entry_ok": entry_ok, "row_ok": row_ok,
           "y": np.where(row_ok, y, 0).astype(np.int8),
           "n_long": np.where(row_ok, n_long, np.nan), "n_short": np.where(row_ok, n_short, np.nan),
           "w": w, "span_end_ns": np.where(row_ok, exit_t, -1).astype(np.int64)}
    mid2_e = bid[:, :, 1] + ask[:, :, 1]
    excl = cal.excluded[oof][:, None]
    out["mid_move"] = np.where(excl, np.nan, (mid2_e[:, jb + h] - mid2_e[:, jb]) / 2.0)   # TB: the vertical h
    for side, net in (("long", n_long), ("short", n_short)):
        out[f"{side}_made"] = entry_ok.copy()
        out[f"{side}_net"] = np.where(entry_ok, net, np.nan)
        out[f"{side}_entry_ns"] = np.where(entry_ok, entry_t, -1).astype(np.int64)
        out[f"{side}_exit_ns"] = np.where(entry_ok, exit_t, -1).astype(np.int64)
        out[f"{side}_flags"] = np.zeros((nd, n), dtype=np.int16)
    return out


# ---------------------------------------------------------------- the oracle (P4.2 planted calibration)
def drift_moments(beta: float, h: int, phi: float = PLANT_PHI) -> tuple:
    """Window B_i -> B_{i+h}: E[drift | z_i] = beta g z_i and Var[drift | z_i] = beta^2 vz for the AR(1) plant.
    Drift over minute j is beta z_j; the window covers 59/60 of minute i, minutes i+1..i+h-1 and 1/60 of i+h."""
    c = np.ones(h + 1)
    c[0], c[h] = 59.0 / 60.0, 1.0 / 60.0
    g = float(sum(c[m] * phi ** m for m in range(h + 1)))
    a = [sum(c[m] * phi ** (m - k) for m in range(k, h + 1)) for k in range(1, h + 1)]
    vz = (1.0 - phi * phi) * float(sum(x * x for x in a))
    return beta * g, beta * beta * vz


def _gint(x: np.ndarray) -> np.ndarray:
    """Antiderivative of the standard normal CDF: G(x) = x Phi(x) + phi(x)."""
    from scipy.special import ndtr
    return x * ndtr(x) + np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def _avg_cdf(k: float, m: np.ndarray, s: np.ndarray, u0: float, u1: float) -> np.ndarray:
    """(1/(u1-u0)) int_{u0}^{u1} Phi((k - u - m)/s) du, exactly (closed form)."""
    x0, x1 = (k - u0 - m) / s, (k - u1 - m) / s
    return s * (_gint(x0) - _gint(x1)) / (u1 - u0)


def fh_class_probs_by_entry(m: np.ndarray, v: np.ndarray) -> dict:
    """{s_e: (P(y = +1), P(y = -1))} of the FH label for each entry spread s_e, given Delta = X(B_{i+h}) - X(B_i) ~
    N(m, v), the fractional part u of X(B_i) uniform on [0, 1) and the exit spread s_x ~ pi independent. With
    n = floor(X(B_i)), m_e = s_e // 2, m_x = s_x // 2, U = 1{u >= 1/2}: ask_e - n = m_e + 1 (s_e odd) or m_e + U
    (even); bid_e - n = -m_e (odd) or U - m_e (even). Since 0 < f < 1 and prices are integers, y = +1 iff
    bid_x >= ask_e + 1 iff Delta >= k_up - u with k_up = (ask_e - n) + 1 + m_x - 0.5 [s_x even]; y = -1 iff
    ask_x <= bid_e - 1 iff Delta < k_dn - u with k_dn = (bid_e - n) - 1 - m_x + 0.5 [s_x even]."""
    m, s = np.asarray(m, dtype=np.float64), np.sqrt(np.asarray(v, dtype=np.float64))
    pi = spread_pmf()
    out = {}
    for s_e in SPREAD_SUPPORT:
        me = s_e // 2
        p_up, p_dn = np.zeros_like(m), np.zeros_like(m)
        for u0, u1, upper in ((0.0, 0.5, 0), (0.5, 1.0, 1)):
            a_e = me + 1 if s_e % 2 else me + upper
            b_e = -me if s_e % 2 else upper - me
            for s_x, px in zip(SPREAD_SUPPORT, pi, strict=True):
                mx, even = s_x // 2, 0.5 * (s_x % 2 == 0)
                wgt = px * (u1 - u0)
                p_up += wgt * (1.0 - _avg_cdf(a_e + 1 + mx - even, m, s, u0, u1))
                p_dn += wgt * _avg_cdf(b_e - 1 - mx + even, m, s, u0, u1)
        out[s_e] = (p_up, p_dn)
    return out


def entry_spread_weights(s_a: np.ndarray) -> dict:
    """P(s(B_i) = s_e | s(A_i)) under the keep-or-redraw chain (ProofCoder-2)."""
    pi = spread_pmf()
    return {s_e: KEEP_AB * (s_a == s_e) + (1.0 - KEEP_AB) * p for s_e, p in zip(SPREAD_SUPPORT, pi, strict=True)}


def fh_class_probs(m: np.ndarray, v: np.ndarray, s_a: np.ndarray) -> tuple:
    """The generator's true P(y = +1) and P(y = -1) of the FH label given the time-t state (z_i through m, sigma_D
    through v, and the spread at A_i)."""
    by_e = fh_class_probs_by_entry(m, v)
    wts = entry_spread_weights(s_a)
    p_up = sum(wts[e] * by_e[e][0] for e in SPREAD_SUPPORT)
    p_dn = sum(wts[e] * by_e[e][1] for e in SPREAD_SUPPORT)
    return p_up, p_dn


def class_means(y, w, n_long, n_short) -> tuple:
    """Weighted mu_long_k, mu_short_k (k = -1, 0, +1) over rows (P3.5, P3.7 weights)."""
    mu_l, mu_s = [], []
    for k in (-1, 0, 1):
        sel = y == k
        sw = float(np.sum(w[sel]))
        mu_l.append(float(np.sum(w[sel] * n_long[sel]) / sw))
        mu_s.append(float(np.sum(w[sel] * n_short[sel]) / sw))
    return mu_l, mu_s


def simulate_day(t_ns, entry_ok, ev_long, ev_short, net_long, net_short, exit_long, exit_short,
                 cap: int = 20) -> tuple:
    """P3.8 for one date (independent of search36; cross-checked in tests): returns (sum of nets, trades)."""
    total, trades, pos, n = 0.0, 0, 0, len(t_ns)
    while pos < n and trades < cap:
        if not entry_ok[pos]:
            pos += 1
            continue
        el, es = float(ev_long[pos]), float(ev_short[pos])
        side = 1 if el > max(es, 0.0) else (-1 if es > max(el, 0.0) else 0)
        if side == 0:
            pos += 1
            continue
        total += float(net_long[pos] if side == 1 else net_short[pos])
        trades += 1
        ext = int(exit_long[pos] if side == 1 else exit_short[pos])
        pos = int(np.searchsorted(t_ns, ext, side="left"))
    return total, trades


def oracle_ev(cal: Calendar, path: Path_, lab: dict, beta: float, h: int = 15) -> tuple:
    """EV_long and EV_short of the P4.2 oracle (P3.5 with the true class probabilities and the P3.7-weighted class
    means over all rows of the series)."""
    oof = slice(N_BURN, len(cal.dates))
    n = lab["t_ns"].shape[1]
    zi = path.z[oof][:, PRE:PRE + n]
    g, vz = drift_moments(beta, h)
    v = (path.sigma[oof] ** 2 * h)[:, None] + vz
    p_up, p_dn = fh_class_probs(g * zi, np.broadcast_to(v, zi.shape), path.spread[oof][:, PRE:PRE + n, 0])
    p0 = 1.0 - p_up - p_dn
    ok = lab["row_ok"]
    mu_l, mu_s = class_means(lab["y"][ok], lab["w"][ok], lab["n_long"][ok], lab["n_short"][ok])
    ev_l = p_dn * mu_l[0] + p0 * mu_l[1] + p_up * mu_l[2]
    ev_s = p_dn * mu_s[0] + p0 * mu_s[1] + p_up * mu_s[2]
    return ev_l, ev_s, mu_l, mu_s


def oracle_fh(cal: Calendar, path: Path_, lab: dict, beta: float, h: int = 15) -> dict:
    """[quote removed: 21 words]"""
    from screening.stage_e_verdict import moments
    ev_l, ev_s, mu_l, mu_s = oracle_ev(cal, path, lab, beta, h)
    x, nt = [], []
    for d in range(lab["t_ns"].shape[0]):
        tot, k = simulate_day(lab["t_ns"][d], lab["entry_ok"][d], ev_l[d], ev_s[d], lab["long_net"][d],
                              lab["short_net"][d], lab["long_exit_ns"][d], lab["short_exit_ns"][d])
        x.append(tot)
        nt.append(k)
    mom = moments(x)
    return {"sharpe": mom["sharpe"], "mean": mom["mean"], "sd": mom["sd"], "trades": int(sum(nt)),
            "trades_per_date": sum(nt) / len(x), "mean_net_per_trade": (sum(x) / sum(nt)) if sum(nt) else None,
            "share_dates_with_trade": sum(1 for k in nt if k) / len(x), "mu_long": mu_l, "mu_short": mu_s,
            "beta": beta, "h": h, "x": x, "n_trades": nt}


# ---------------------------------------------------------------- one seed in memory
@dataclass
class SeedData:
    seed: int
    kind: str
    beta: float
    cal: Calendar
    path: Path_
    leaders: Leaders | None
    feats: np.ndarray | None
    labels: dict


def generate(seed: int, kind: str | None = None, n_oof: int | None = None, *, with_features: bool = True,
             labels=tuple(LABELS), beta: float | None = None) -> SeedData:
    kind = kind or kind_of_seed(seed)
    beta = beta_of(kind) if beta is None else beta
    cal = load_calendar(n_oof)
    rng = streams(seed)
    path = make_path(seed, beta, len(cal.dates), rng)
    leaders = make_leaders(rng, len(cal.dates)) if with_features else None
    feats = make_features(seed, cal, path, leaders, rng) if with_features else None
    labs = {lb: make_labels(lb, cal, path) for lb in labels}
    return SeedData(seed, kind, beta, cal, path, leaders, feats, labs)


# ---------------------------------------------------------------- writing (INTERFACE36 3.1 / 3.2 layout)
def generator_sha256() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def _sha12(tag: str, seed: int, kind: str) -> str:
    return hashlib.sha256(f"{generator_sha256()}:{seed}:{kind}:{tag}".encode()).hexdigest()[:12]


def _write_parquet(path: Path, cols: dict) -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq
    tmp = path.with_name(f".{path.name}.tmp")
    pq.write_table(pa.table(cols), tmp)
    os.replace(tmp, path)


def _write_json(path: Path, obj) -> None:
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True))
    os.replace(tmp, path)


def _f(v) -> float | None:
    return float(v) if np.isfinite(v) else None


def write_seed(seed: int, root, kind: str | None = None, n_oof: int | None = None) -> dict:
    """Write DERIVED-like tables for one seed under root (features/<sha12>/, labels/<sha12>/<LABEL>/) and
    synth/{oracle,manifest}.json; synth/DONE last. Resumable: a finished seed is skipped."""
    import pyarrow as pa
    root = Path(root)
    done = root / "synth" / "DONE"
    if done.exists():
        return json.loads(done.read_text())
    t_start = time.perf_counter()
    data = generate(seed, kind, n_oof)
    cal, kind = data.cal, data.kind
    fdir = root / "features" / _sha12("features", seed, kind)
    ldir = root / "labels" / _sha12("labels", seed, kind)
    for p in (fdir / "_day", root / "synth"):
        p.mkdir(parents=True, exist_ok=True)
    fit = l13_fits(cal, mid_a(data.path) * TICK_C_PER_LB, data.leaders.s * TICK_C_PER_BU,
                   data.leaders.m * TICK_USD_PER_ST)
    for d, day in enumerate(cal.dates):
        l13 = None if not np.isfinite(fit["sd_e"][d]) else {
            "a": float(fit["a"][d]), "b_S": float(fit["b_s"][d]), "b_M": float(fit["b_m"][d]),
            "sd_e": float(fit["sd_e"][d]), "n_dates": 10}
        _write_json(fdir / "_day" / f"{day}.json",
                    {"date": day, "fronts": {"ZL": cal.zl_front[d]}, "segment": None, "synthetic": True,
                     "sigma_zl": _f(data.path.sigma_zl[d]), "sigma_zs": _f(data.leaders.sigma_zs[d]),
                     "sigma_zm": _f(data.leaders.sigma_zm[d]), "l13": l13, "n_history": min(d, N_BURN)})
    i = np.arange(N_FEAT_MIN, dtype=np.int16)
    for d, day in enumerate(cal.dates[N_BURN:]):
        cols = {"date": pa.array([day] * N_FEAT_MIN, pa.string()), "i": i,
                "t_ns": cal.t0_ns[N_BURN + d] + i.astype(np.int64) * MIN_NS}
        for k, name in enumerate(FEATURE_COLUMNS):
            cols[name] = data.feats[d, :, k]
        _write_parquet(fdir / f"{day}.parquet", cols)
    for lb, lab in data.labels.items():
        (ldir / lb / "_excl").mkdir(parents=True, exist_ok=True)
        for d, day in enumerate(cal.dates[N_BURN:]):
            _write_parquet(ldir / lb / f"{day}.parquet", {c: lab[c][d] for c in LABEL_COLUMNS})
            excl_date = bool(cal.excluded[N_BURN + d])
            n = lab["t_ns"].shape[1]
            _write_json(ldir / lb / "_excl" / f"{day}.json",
                        {"date": day, "label": lb, "grid_minutes": int(n), "synthetic": True,
                         "entry_ok_minutes": int(lab["entry_ok"][d].sum()),
                         "rows_kept": int(lab["row_ok"][d].sum()), "excluded_date": excl_date,
                         "rows_removed_first_rule": {"r4_roll_calendar": int(n) if excl_date else 0,
                                                     "r3_release": 0 if excl_date else
                                                     int(n - lab["entry_ok"][d].sum())}})
    oracle = oracle_fh(cal, data.path, data.labels["F15"], data.beta) if "F15" in data.labels else None
    if oracle is not None:
        _write_json(root / "synth" / "oracle.json", {k: v for k, v in oracle.items() if k not in ("x", "n_trades")}
                    | {"note": "P4.2 oracle at F15 on this seed's series (P3.5 with the true class probabilities "
                               "given z_i, sigma_D and s(A_i), and the weighted class means; P3.8; f; dead zone)"})
    manifest = {"seed": seed, "kind": kind, "beta": data.beta, "plant_feature": PLANT_FEATURE,
                "plant_phi": PLANT_PHI, "n_oof": cal.n_oof, "labels": list(data.labels),
                "generator_sha256": generator_sha256(), "features_sha12": fdir.name, "labels_sha12": ldir.name,
                "constants": generator_constants(),
                "mean_sigma_zl_oof": float(np.nanmean(data.path.sigma_zl[N_BURN:])),
                "seconds": round(time.perf_counter() - t_start, 2)}
    for p in (fdir, ldir):
        _write_json(p / "manifest.json", manifest)
    _write_json(root / "synth" / "manifest.json", manifest)
    _write_json(done, manifest)
    return manifest


def generator_constants() -> dict:
    return {"SIGMA_15_TARGET": SIGMA_15_TARGET, "LOGVOL_SD": LOGVOL_SD, "LOGVOL_PHI": LOGVOL_PHI, "FEE": FEE,
            "SEED_TAG": SEED_TAG, "PRE": PRE, "SPREAD_SUPPORT": list(SPREAD_SUPPORT),
            "SPREAD_COUNTS": list(SPREAD_COUNTS), "SPREAD_EQ_AB": list(SPREAD_EQ_AB),
            "SPREAD_EQ_BC": list(SPREAD_EQ_BC), "KEEP_AB": KEEP_AB, "KEEP_BC": KEEP_BC,
            "PLANT_FEATURE": PLANT_FEATURE, "PLANT_PHI": PLANT_PHI, "PLANT_BETA": PLANT_BETA,
            "SIGMA_ZS_TICKS": SIGMA_ZS_TICKS, "SIGMA_ZM_TICKS": SIGMA_ZM_TICKS, "VOL_MEAN": VOL_MEAN,
            "SV_KAPPA": SV_KAPPA, "SV_NOISE": SV_NOISE}


# ---------------------------------------------------------------- calibration of PLANT_BETA (ProofCoder-6)
CALIB_SEEDS = tuple(range(70001, 70061))       # never proof seeds
CHECK_SEEDS = tuple(range(80001, 80061))


def oracle_sharpe(seed: int, beta: float) -> float:
    """[quote removed: 17 words]"""
    cal = load_calendar(None)
    path = make_path(seed, beta, len(cal.dates), streams(seed))
    lab = make_labels("F15", cal, path)
    return oracle_fh(cal, path, lab, beta)["sharpe"]


def mean_oracle(seeds, beta: float) -> tuple:
    vals = np.array([oracle_sharpe(s, beta) for s in seeds])
    return float(vals.mean()), float(vals.std(ddof=1) / math.sqrt(len(vals))), vals


def calibrate(seeds=CALIB_SEEDS, check=CHECK_SEEDS, target: float = TARGET_ORACLE_SR, lo: float = 0.1,
              hi: float = 1.5, tol: float = 5e-4, log=None) -> dict:
    """[quote removed: 20 words]"""
    log = log or (lambda msg: print(msg, flush=True))
    t0 = time.perf_counter()
    m_lo, _, _ = mean_oracle(seeds, lo)
    m_hi, _, _ = mean_oracle(seeds, hi)
    log(f"bracket beta {lo}: {m_lo:.4f}; beta {hi}: {m_hi:.4f}")
    if not m_lo < target < m_hi:
        raise RuntimeError("target not bracketed")
    steps = []
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        m_mid, se, _ = mean_oracle(seeds, mid)
        steps.append((mid, m_mid, se))
        log(f"beta {mid:.5f}: mean oracle SR {m_mid:.4f} (se {se:.4f}) [{time.perf_counter() - t0:.0f} s]")
        lo, hi = (mid, hi) if m_mid < target else (lo, mid)
    beta = round(0.5 * (lo + hi), 4)
    m_cal, se_cal, v_cal = mean_oracle(seeds, beta)
    m_chk, se_chk, v_chk = mean_oracle(check, beta)
    slope = (steps[-1][1] - steps[0][1]) / (steps[-1][0] - steps[0][0]) if len(steps) > 1 else float("nan")
    return {"beta": beta, "target": target, "calib_seeds": [seeds[0], seeds[-1]], "check_seeds": [check[0], check[-1]],
            "calib_mean": m_cal, "calib_se": se_cal, "calib_sd": float(np.std(v_cal, ddof=1)),
            "check_mean": m_chk, "check_se": se_chk, "check_sd": float(np.std(v_chk, ddof=1)),
            "check_values": [float(x) for x in v_chk], "bisection": steps, "tol": tol,
            "d_sr_d_beta_approx": slope, "seconds": round(time.perf_counter() - t0, 1),
            "generator_sha256_at_calibration": generator_sha256(), "constants": generator_constants()}


# ---------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    w.add_argument("--seed", type=int, required=True)
    w.add_argument("--root", type=Path, required=True)
    w.add_argument("--kind", choices=("null", "planted"))
    w.add_argument("--n-oof", type=int)
    c = sub.add_parser("calibrate")
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--draws", type=int, default=len(CALIB_SEEDS))
    o = sub.add_parser("oracle")
    o.add_argument("--seed", type=int, required=True)
    o.add_argument("--kind", choices=("null", "planted"))
    o.add_argument("--beta", type=float)
    args = ap.parse_args(argv)
    if os.nice(0) < 10:
        os.nice(10 - os.nice(0))
    if args.cmd == "write":
        print(json.dumps(write_seed(args.seed, args.root, args.kind, args.n_oof), indent=1))
    elif args.cmd == "calibrate":
        res = calibrate(CALIB_SEEDS[:args.draws], CHECK_SEEDS[:args.draws])
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=1))
        print(json.dumps({k: v for k, v in res.items() if k not in ("check_values", "bisection", "constants")},
                         indent=1))
    else:
        data = generate(args.seed, args.kind, with_features=False, labels=("F15",), beta=args.beta)
        res = oracle_fh(data.cal, data.path, data.labels["F15"], data.beta)
        print(json.dumps({k: v for k, v in res.items() if k not in ("x", "n_trades")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
