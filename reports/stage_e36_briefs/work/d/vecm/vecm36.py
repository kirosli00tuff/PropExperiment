"""vecm36: the VECM of protocol v1.1 P6.5 (M2 d), r = 1, on P = (S, nL, nM)'.

S = ZS close in cents/bu; nL = ZL close / 0.01 cents/lb; nM = ZM close / 0.10 USD/short ton.
A report on which leg adjusts. It selects nothing and gates nothing.

Pure functions only: this module reads no file and imports no project data module. run_vecm36.py
feeds it the bars of data36 and the calendar of cal36.

Lead's readings (reports/stage_e36_briefs/briefs/brief_VecmCoder_d.md):
- R-V1: day session 08:30:00-13:20:00 CT, stamps 08:30 to 13:19, at most 290 a date.
- R-V2: a row at stamp t needs a bar of all three roots at t, t-1, ..., t-6 (seven consecutive
  minutes of one day session, one instrument_id per root across the stack), skipped never filled.
  A row is dropped if any of its stamps is release-marked: m in [R - 2 min, R + 30 min].
- R-V3: 5 lagged differences.
- R-V4: one unrestricted constant per segment of W(D), partialled out with the lagged differences.
- R-V5: LR test of alpha_L = 0 by Johansen's alpha = A psi reduced eigenproblem, chi-square 1 df;
  beside it the t of alpha_L in the ZL equation with session-clustered CR1 standard errors.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

ROOTS = ("ZS", "ZL", "ZM")  # the order of P
UNIT_1E9 = {"ZS": 1_000_000_000, "ZL": 10_000_000, "ZM": 100_000_000}  # one unit of P, 1e-9 prices
TICK_1E9 = {"ZS": 250_000_000, "ZL": 10_000_000, "ZM": 100_000_000}
UNDEF_PRICE = 2**63 - 1
BAR_FIELDS = np.dtype(  # mirrors data36.BAR_DTYPE
    [
        ("ts_event", "<i8"),
        ("instrument_id", "<u4"),
        ("open", "<i8"),
        ("high", "<i8"),
        ("low", "<i8"),
        ("close", "<i8"),
        ("volume", "<i8"),
    ]
)
MIN_NS = 60 * 10**9
N_STAMPS = 290  # 08:30 .. 13:19 (R-V1)
LAG = 5  # lagged differences (R-V3)
WINDOW_DATES = 20  # W(D), P6.5
MIN_SEGMENT_DATES = 3  # sensitivity (c), M2's "at least 3 dates or undefined"
MARK_BEFORE_NS = 2 * MIN_NS  # L1.3: [R - 2, R + 30] min
MARK_AFTER_NS = 30 * MIN_NS
OFF_TICK_TOL = 1e-6  # "integers within float tolerance", in ticks
BETA_PHYS = np.array([-1.0 / 0.11, 1.0, 2.0])  # physical crush normalised on ZL
ZL = 1  # the index of ZL in P
CHI2_1_95 = 3.841458820694124
T_19_975 = 2.093024054408263  # t(19) two-sided 5%, G = 20 sessions
COST_TICKS = 2.38  # M2: c_f, ZL ticks
ZL_TICK_IN_CRUSH = 0.11  # c/bu of crush per ZL tick


class UndefinedFit(ValueError):
    """[quote removed: 18 words]"""


# ------------------------------------------------------------------ share arithmetic (M2 d)
def half_life(phi: float) -> float:
    """[quote removed: 18 words]"""
    if not 0.0 < phi < 1.0:
        return float("nan")
    return -math.log(2.0) / math.log(phi)


def adjustment(
    alpha: np.ndarray, beta: np.ndarray, sum_gamma: np.ndarray, t_rows: int
) -> dict[str, object]:
    """M2 lines 948-958: shares, alpha~ = (I - sum Gamma_j)^-1 alpha, phi, hl, phi_c, hl_c."""
    beta_alpha = float(beta @ alpha)
    alpha_t = np.linalg.solve(np.eye(3) - sum_gamma, alpha)
    beta_alpha_t = float(beta @ alpha_t)
    phi = 1.0 + beta_alpha
    phi_c = (t_rows * phi + 1.0) / (t_rows - 3.0)
    return {
        "beta_alpha": beta_alpha,
        "s": beta * alpha / beta_alpha,
        "alpha_t": alpha_t,
        "beta_alpha_t": beta_alpha_t,
        "st": beta * alpha_t / beta_alpha_t,
        "phi": phi,
        "hl": half_life(phi),
        "phi_c": phi_c,
        "hl_c": half_life(phi_c),
    }


def physical_z(s: float, n_l: float, n_m: float) -> float:
    """[quote removed: 20 words]"""
    return -s + 0.11 * n_l + 0.22 * n_m


def break_even_share(dislocation: float, half_lives: float | None) -> float:
    """[quote removed: 18 words]"""
    reach = 1.0 if half_lives is None else 1.0 - 2.0 ** (-half_lives)
    return COST_TICKS * ZL_TICK_IN_CRUSH / (dislocation * reach)


# ------------------------------------------------------------------ bars to a session grid
@dataclass(frozen=True, eq=False)
class SessionGrid:
    """One date's day session on the minute grid. Missing bars stay NaN; nothing is filled."""

    date: str
    stamps: np.ndarray  # (N_STAMPS,) int64 UTC ns
    levels: np.ndarray  # (N_STAMPS, 3) P in S c, nL, nM; NaN where a root has no usable bar
    ids: np.ndarray  # (N_STAMPS, 3) int64 instrument_id; -1 where a root has no usable bar
    marked: np.ndarray  # (N_STAMPS,) bool release mark
    counts: Mapping[str, int]


def _root_counts(root: str, part: np.ndarray, idx: np.ndarray) -> dict[str, int]:
    close = part["close"]
    defined = close != UNDEF_PRICE
    ticks = close[defined] / TICK_1E9[root]
    return {
        f"bars_{root}": int(len(part)),
        f"off_tick_{root}": int(np.count_nonzero(np.abs(ticks - np.rint(ticks)) > OFF_TICK_TOL)),
        f"off_tick_exact_{root}": int(np.count_nonzero(close[defined] % TICK_1E9[root])),
        f"undef_close_{root}": int(np.count_nonzero(~defined)),
        f"zero_volume_{root}": int(np.count_nonzero(part["volume"] == 0)),
        f"dup_stamps_{root}": int(len(idx) - len(np.unique(idx))),
    }


def make_grid(
    date: str,
    bars: Mapping[str, np.ndarray],
    open_ns: int,
    releases_ns: Sequence[int],
    n_stamps: int = N_STAMPS,
) -> SessionGrid:
    """Place each root's bars on the session's minute grid (a bar stamped m covers [m, m + 1 min)).
    A stamp with two bars of one root is unusable and counted; it is never chosen between."""
    stamps = int(open_ns) + np.arange(n_stamps, dtype=np.int64) * np.int64(MIN_NS)
    levels = np.full((n_stamps, 3), np.nan)
    ids = np.full((n_stamps, 3), -1, dtype=np.int64)
    counts: dict[str, int] = {}
    for j, root in enumerate(ROOTS):
        arr = bars[root]
        rel = arr["ts_event"] - int(open_ns)
        inside = (rel >= 0) & (rel < n_stamps * MIN_NS)
        part = arr[inside]
        idx, rem = np.divmod(rel[inside], MIN_NS)
        if rem.any():
            raise ValueError(f"{date} {root}: a bar stamp off the minute grid")
        uniq, n_at = np.unique(idx, return_counts=True)
        usable = (part["close"] != UNDEF_PRICE) & ~np.isin(idx, uniq[n_at > 1])
        levels[idx[usable], j] = part["close"][usable] / UNIT_1E9[root]
        ids[idx[usable], j] = part["instrument_id"][usable]
        counts.update(_root_counts(root, part, idx))
    counts["dup_stamps"] = sum(counts[f"dup_stamps_{r}"] for r in ROOTS)
    marked = np.zeros(n_stamps, dtype=bool)
    for r_ns in releases_ns:
        marked |= (stamps >= int(r_ns) - MARK_BEFORE_NS) & (stamps <= int(r_ns) + MARK_AFTER_NS)
    return SessionGrid(date, stamps, levels, ids, marked, counts)


# ------------------------------------------------------------------ the row rule (R-V2)
@dataclass(frozen=True, eq=False)
class RowBlock:
    """[quote removed: 18 words]"""

    date: str
    stamps: np.ndarray  # (m,) stamp t of each row
    dP: np.ndarray  # (m, 3)
    P1: np.ndarray  # (m, 3)
    lags: np.ndarray  # (m, 3 lag), the block of dP_{t-j} is columns 3(j-1) .. 3j - 1
    ids: np.ndarray  # (m, 3) instrument_id of each root across the row's stack
    counts: Mapping[str, int]


def _id_change_in_stack(ids: np.ndarray, width: int) -> np.ndarray:
    """[quote removed: 17 words]"""
    hi = np.where(ids < 0, -1, ids)
    lo = np.where(ids < 0, np.iinfo(np.int64).max, ids)
    top = sliding_window_view(hi, width, axis=0).max(axis=2)
    bottom = sliding_window_view(lo, width, axis=0).min(axis=2)
    return ((top >= 0) & (top != bottom)).any(axis=1)


def rows_from_grid(grid: SessionGrid, lag: int = LAG) -> RowBlock:
    """Rows of stack lag + 2 stamps (7 at lag 5). Counts name every reason a row meets, as data36's
    drop counts do, so a row may count under several reasons; no_stack is the session's first
    lag + 1 stamps, which have no full stack."""
    n = len(grid.stamps)
    width = lag + 2
    older = lag + 1
    has_bar = np.isfinite(grid.levels).all(axis=1)
    missing = sliding_window_view(~has_bar, width).any(axis=1)
    marked = sliding_window_view(grid.marked, width).any(axis=1)
    id_change = _id_change_in_stack(grid.ids, width)
    keep = ~(missing | marked | id_change)
    rows_i = np.flatnonzero(keep) + older
    p = grid.levels
    d_p = p[rows_i] - p[rows_i - 1]
    lagged = (
        np.hstack([p[rows_i - j] - p[rows_i - j - 1] for j in range(1, lag + 1)])
        if len(rows_i)
        else np.empty((0, 3 * lag))
    )
    counts = {
        "candidates": int(n),
        "kept": int(len(rows_i)),
        "dropped": int(n - len(rows_i)),
        "no_stack": int(older),
        "missing": int(np.count_nonzero(missing)),
        "marked": int(np.count_nonzero(marked)),
        "id_change": int(np.count_nonzero(id_change)),
    }
    return RowBlock(grid.date, grid.stamps[rows_i], d_p, p[rows_i - 1], lagged, grid.ids[rows_i], counts)


# ------------------------------------------------------------------ the design (R-V4)
@dataclass(frozen=True, eq=False)
class Design:
    dP: np.ndarray  # (T, 3)
    P1: np.ndarray  # (T, 3)
    lags: np.ndarray  # (T, 3 lag)
    groups: np.ndarray  # (T,) constant group of each row, 0 .. n_groups - 1
    clusters: np.ndarray  # (T,) position of the row's session in the block list
    stamps: np.ndarray  # (T,)
    lag: int
    n_groups: int


def design_from_blocks(
    blocks: Sequence[RowBlock], seg_ids: Sequence[int], mode: str = "segment"
) -> Design:
    """Stack the blocks. A row's constant group is (segment, the row's three ids): the segment
    number follows cal36.segment_id, and the ids make a date whose bars carry two ids break where
    they change (protocol line 366-367). mode "session": (session, the row's three ids)."""
    if mode not in ("segment", "session"):
        raise ValueError(f"mode must be segment or session, not {mode!r}")
    if len(blocks) != len(seg_ids):
        raise ValueError("one segment id per block")
    if not blocks:
        raise UndefinedFit("no session")
    lag = blocks[0].lags.shape[1] // 3
    sizes = np.array([len(b.stamps) for b in blocks])
    clusters = np.repeat(np.arange(len(blocks)), sizes)
    labels = np.asarray(seg_ids if mode == "segment" else np.arange(len(blocks)), dtype=np.int64)
    ids = np.concatenate([b.ids for b in blocks])
    key = np.column_stack([labels[clusters], ids])
    if len(key):
        uniq, groups = np.unique(key, axis=0, return_inverse=True)
        groups, n_groups = groups.ravel(), len(uniq)
    else:
        groups, n_groups = np.empty(0, dtype=np.int64), 0
    return Design(
        np.concatenate([b.dP for b in blocks]),
        np.concatenate([b.P1 for b in blocks]),
        np.concatenate([b.lags for b in blocks]),
        groups,
        clusters,
        np.concatenate([b.stamps for b in blocks]),
        lag,
        n_groups,
    )


# ------------------------------------------------------------------ concentration
def _group_means(x: np.ndarray, groups: np.ndarray, n_groups: int) -> np.ndarray:
    sizes = np.bincount(groups, minlength=n_groups).astype(float)
    return np.column_stack(
        [np.bincount(groups, weights=x[:, c], minlength=n_groups) / sizes for c in range(x.shape[1])]
    )


@dataclass(frozen=True, eq=False)
class _Concentrated:
    r0: np.ndarray
    r1: np.ndarray
    x_q: np.ndarray  # orthonormal basis of the demeaned lags
    x_r: np.ndarray  # its triangular factor
    z0_dm: np.ndarray  # dP within groups
    means_dp: np.ndarray
    means_p1: np.ndarray
    means_x: np.ndarray


def _concentrate(d: Design) -> _Concentrated:
    """R0, R1 = dP_t and P_{t-1} net of the lagged differences and the constants (R-V4). The
    constants go first by group means, then a QR of the demeaned lags: equal to the joint OLS."""
    t_rows = len(d.dP)
    if t_rows <= 3 * d.lag + d.n_groups + 3:
        raise UndefinedFit(f"{t_rows} rows for {3 * d.lag + d.n_groups + 1} regressors")
    m_dp = _group_means(d.dP, d.groups, d.n_groups)
    m_p1 = _group_means(d.P1, d.groups, d.n_groups)
    m_x = _group_means(d.lags, d.groups, d.n_groups)
    z0 = d.dP - m_dp[d.groups]
    z1 = d.P1 - m_p1[d.groups]
    x = d.lags - m_x[d.groups]
    q, r = np.linalg.qr(x)
    diag = np.abs(np.diag(r))
    if diag.min() <= 1e-10 * diag.max():
        raise UndefinedFit("the lagged differences are rank deficient")
    return _Concentrated(
        z0 - q @ (q.T @ z0), z1 - q @ (q.T @ z1), q, r, z0, m_dp, m_p1, m_x
    )


def _rho(c: np.ndarray, s_aa: np.ndarray, s_11: np.ndarray, b: np.ndarray) -> float:
    """b'S1a Saa^-1 Sa1 b / b'S11 b, with c = Sa1."""
    cb = c @ b
    return float(cb @ np.linalg.solve(s_aa, cb) / (b @ s_11 @ b))


def _largest_root(
    s_a1: np.ndarray, s_aa: np.ndarray, s_11: np.ndarray
) -> tuple[float, np.ndarray]:
    """The largest root of |lambda S11 - S1a Saa^-1 Sa1| = 0 and its eigenvector, by the symmetric
    form L^-1 S1a Saa^-1 Sa1 L^-T with S11 = L L'."""
    low = np.linalg.cholesky(s_11)
    half = np.linalg.solve(low, s_a1.T)
    m = half @ np.linalg.solve(s_aa, half.T)
    w, u = np.linalg.eigh((m + m.T) / 2.0)
    return float(w[-1]), np.linalg.solve(low.T, u[:, -1])


def residual_matrices(d: Design) -> tuple[np.ndarray, np.ndarray]:
    c = _concentrate(d)
    return c.r0, c.r1


def moment_matrices(d: Design) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """S00, S01, S11 with S_ij = R_i'R_j / T."""
    r0, r1 = residual_matrices(d)
    t_rows = len(r0)
    return r0.T @ r0 / t_rows, r0.T @ r1 / t_rows, r1.T @ r1 / t_rows


def _restricted_moments(
    r0: np.ndarray, r1: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """[quote removed: 20 words]"""
    t_rows = len(r0)
    rb = r0[:, ZL]
    sbb = float(rb @ rb)
    ra = r0[:, [0, 2]]
    ra_b = ra - np.outer(rb, rb @ ra / sbb)
    r1_b = r1 - np.outer(rb, rb @ r1 / sbb)
    return ra_b.T @ r1_b / t_rows, ra_b.T @ ra_b / t_rows, r1_b.T @ r1_b / t_rows


def _cr1_alpha_l(
    z: np.ndarray, y: np.ndarray, clusters: np.ndarray, n_regressors: int
) -> tuple[float, float]:
    """t and CR1 SE of alpha_L in the ZL equation given beta. z and y are net of the other
    regressors, so by partitioned regression the alpha row of the sandwich is z'/z'z:
    V = c sum_g (z_g'e_g)^2 / (z'z)^2, c = G/(G - 1) (N - 1)/(N - K)."""
    zz = float(z @ z)
    a_l = float(z @ y) / zz
    e = y - a_l * z
    uniq, inv = np.unique(clusters, return_inverse=True)
    score = np.bincount(inv.ravel(), weights=z * e, minlength=len(uniq))
    g, n = len(uniq), len(z)
    if g < 2 or n <= n_regressors:
        return float("nan"), float("nan")
    c = g / (g - 1) * (n - 1) / (n - n_regressors)
    se = math.sqrt(c * float(score @ score)) / zz
    return a_l / se, se


# ------------------------------------------------------------------ the fit
@dataclass(frozen=True, eq=False)
class VecmFit:
    T: int
    n_dates: int
    n_groups: int
    lam1: float
    lam_star: float
    beta: np.ndarray  # (3,) normalised on ZL
    alpha: np.ndarray  # (3,)
    gammas: np.ndarray  # (lag, 3, 3)
    const: np.ndarray  # (n_groups, 3)
    lr: float
    lr_p: float
    t_alpha_l: float
    se_alpha_l: float
    adj: Mapping[str, object]
    first_row_ns: int
    last_row_ns: int


def _core(d: Design, beta_fixed: np.ndarray | None) -> tuple:
    """Beta, alpha and Gamma, without the tests: the part the bootstrap repeats."""
    c = _concentrate(d)
    t_rows = len(c.r0)
    s00 = c.r0.T @ c.r0 / t_rows
    s01 = c.r0.T @ c.r1 / t_rows
    s11 = c.r1.T @ c.r1 / t_rows
    if beta_fixed is None:
        lam1, v = _largest_root(s01, s00, s11)
        beta = v / v[ZL]
    else:
        beta = np.asarray(beta_fixed, dtype=float)
        lam1 = _rho(s01, s00, s11, beta)
    alpha = s01 @ beta / float(beta @ s11 @ beta)
    z1_dm = d.P1 - c.means_p1[d.groups]
    z_dm = z1_dm @ beta
    # Gamma by OLS given beta: the partialled regression of dP - alpha z on the lags
    g_all = np.linalg.solve(c.x_r, c.x_q.T @ (c.z0_dm - np.outer(z_dm, alpha))).T  # (3, 3 lag)
    gammas = g_all.reshape(3, d.lag, 3).transpose(1, 0, 2)
    return c, s00, s01, s11, lam1, beta, alpha, g_all, gammas


def fit_vecm(d: Design, beta_fixed: np.ndarray | None = None) -> VecmFit:
    """[quote removed: 16 words]"""
    try:
        c, s00, s01, s11, lam1, beta, alpha, g_all, gammas = _core(d, beta_fixed)
        s_a1, s_aa, s_11b = _restricted_moments(c.r0, c.r1)
        if beta_fixed is None:
            lam_star, _ = _largest_root(s_a1, s_aa, s_11b)
        else:
            lam_star = _rho(s_a1, s_aa, s_11b, beta)
    except np.linalg.LinAlgError as exc:
        raise UndefinedFit(f"singular moment matrix: {exc}") from exc
    t_rows = len(c.r0)
    means_z = c.means_p1 @ beta
    const = c.means_dp - np.outer(means_z, alpha) - c.means_x @ g_all.T
    lr = t_rows * (math.log(1.0 - lam_star) - math.log(1.0 - lam1))
    t_a, se_a = _cr1_alpha_l(
        c.r1 @ beta, c.r0[:, ZL], d.clusters, 1 + 3 * d.lag + d.n_groups
    )
    return VecmFit(
        T=t_rows,
        n_dates=len(np.unique(d.clusters)),
        n_groups=d.n_groups,
        lam1=lam1,
        lam_star=lam_star,
        beta=beta,
        alpha=alpha,
        gammas=gammas,
        const=const,
        lr=lr,
        lr_p=math.erfc(math.sqrt(max(lr, 0.0) / 2.0)),
        t_alpha_l=t_a,
        se_alpha_l=se_a,
        adj=adjustment(alpha, beta, gammas.sum(axis=0), t_rows),
        first_row_ns=int(d.stamps.min()),
        last_row_ns=int(d.stamps.max()),
    )


def fit_for_date(
    day: str,
    trade_dates: Sequence[str],
    get_grid: Callable[[str], SessionGrid],
    seg_of: Callable[[str], int],
    lag: int = LAG,
    mode: str = "segment",
    beta_fixed: np.ndarray | None = None,
    last_segment_only: bool = False,
) -> VecmFit:
    """D's fit on W(D), the WINDOW_DATES trade dates immediately before D. Nothing of D or later is
    asked for. last_segment_only: sensitivity (c)."""
    pos = list(trade_dates).index(day)
    if pos < WINDOW_DATES:
        raise UndefinedFit(f"{day} has only {pos} dates before it")
    window = list(trade_dates)[pos - WINDOW_DATES : pos]
    blocks = [rows_from_grid(get_grid(d), lag) for d in window]
    segs = [seg_of(d) for d in window]
    if last_segment_only:
        keep = [i for i, s in enumerate(segs) if s == segs[-1] and len(blocks[i].stamps)]
        if len(keep) < MIN_SEGMENT_DATES:
            raise UndefinedFit(f"{len(keep)} dates in the last segment of W({day})")
        blocks, segs = [blocks[i] for i in keep], [segs[i] for i in keep]
    return fit_vecm(design_from_blocks(blocks, segs, mode=mode), beta_fixed=beta_fixed)


# ------------------------------------------------------------------ session-block bootstrap
def st_l_of_draw(blocks: Sequence[RowBlock], seg_ids: Sequence[int], draw: np.ndarray) -> float:
    """[quote removed: 17 words]"""
    d = design_from_blocks([blocks[i] for i in draw], [seg_ids[i] for i in draw])
    _, _, _, _, _, beta, alpha, _, gammas = _core(d, None)
    alpha_t = np.linalg.solve(np.eye(3) - gammas.sum(axis=0), alpha)
    return float(beta[ZL] * alpha_t[ZL] / (beta @ alpha_t))


def bootstrap_st_l(
    blocks: Sequence[RowBlock], seg_ids: Sequence[int], seed: int, n_boot: int
) -> dict[str, object]:
    """Percentile 95% CI of s~_L, resampling the window's sessions with replacement."""
    n = len(blocks)
    draws = np.random.default_rng(seed).integers(0, n, size=(n_boot, n))
    values = []
    for draw in draws:
        try:
            values.append(st_l_of_draw(blocks, seg_ids, draw))
        except (UndefinedFit, np.linalg.LinAlgError):
            values.append(float("nan"))
    x = np.array(values)
    ok = x[np.isfinite(x)]
    lo, hi = np.quantile(ok, [0.025, 0.975]) if len(ok) else (float("nan"), float("nan"))
    return {
        "seed": int(seed),
        "n_boot": int(n_boot),
        "n_defined": int(len(ok)),
        "q025": float(lo),
        "q975": float(hi),
        "boot_median": float(np.median(ok)) if len(ok) else float("nan"),
        "boot_mean": float(np.mean(ok)) if len(ok) else float("nan"),
        "excludes_zero": bool(lo > 0.0 or hi < 0.0),
    }


# ------------------------------------------------------------------ summaries
def summarise(x: np.ndarray) -> dict[str, float]:
    """Quantiles (numpy's linear rule), mean and counts over the defined values."""
    x = np.asarray(x, dtype=float)
    ok = x[np.isfinite(x)]
    out: dict[str, float] = {
        "n": int(len(x)),
        "n_defined": int(len(ok)),
        "n_undefined": int(len(x) - len(ok)),
    }
    names = ("q05", "q25", "median", "q75", "q95")
    probs = (0.05, 0.25, 0.5, 0.75, 0.95)
    vals = np.quantile(ok, probs) if len(ok) else [float("nan")] * 5
    out.update({k: float(q) for k, q in zip(names, vals)})
    out["mean"] = float(ok.mean()) if len(ok) else float("nan")
    return out


def t_ci(x: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    """[quote removed: 16 words]"""
    from scipy import stats

    x = np.asarray(x, dtype=float)
    ok = x[np.isfinite(x)]
    if len(ok) < 2:
        return float("nan"), float("nan")
    half = float(stats.t.ppf(0.5 + level / 2, len(ok) - 1)) * float(ok.std(ddof=1)) / math.sqrt(len(ok))
    return float(ok.mean()) - half, float(ok.mean()) + half


def non_overlap_indices(n_oof: int = 796, width: int = WINDOW_DATES) -> list[int]:
    """[quote removed: 22 words]"""
    return list(range(0, n_oof, width))


# ------------------------------------------------------------------ synthetic generator (tests)
def simulate_batch(
    seeds: Sequence[int],
    n_steps: int,
    alpha: np.ndarray,
    beta: np.ndarray,
    gammas: np.ndarray,
    const: np.ndarray,
    chol: np.ndarray,
    p0: np.ndarray,
) -> np.ndarray:
    """(n_seeds, n_steps, 3) levels of dP_t = alpha beta'P_{t-1} + sum Gamma_j dP_{t-j} + const + u_t,
    one independent innovation stream per seed."""
    lag = gammas.shape[0]
    u = np.stack([np.random.default_rng(s).standard_normal((n_steps, 3)) for s in seeds]) @ chol.T
    level = np.empty_like(u)
    diff = np.zeros_like(u)
    level[:, 0, :] = p0
    for t in range(1, n_steps):
        d = np.outer(level[:, t - 1, :] @ beta, alpha) + const + u[:, t, :]
        for j in range(min(lag, t - 1)):
            d += diff[:, t - 1 - j, :] @ gammas[j].T
        diff[:, t, :] = d
        level[:, t, :] = level[:, t - 1, :] + d
    return level
