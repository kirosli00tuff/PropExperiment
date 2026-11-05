"""Stage E.36 D3 figure from fig/fig_data.json (written by run_dstats.py).

matplotlib is not in the project environment; run with the system interpreter, isolated:
    nice -n 10 python3 -I plot_dstats.py <fig_data.json> <out.png>
Palette: categorical slots 1 and 2 of the dataviz reference palette, validated with its script (light mode, all pass).
"""
from __future__ import annotations

import json
import math
import random
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

NULL_COLOR, REAL_COLOR = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
BIN_WIDTH = 0.01
LINE_STYLE = {"SR0": ("--", "SR0 at N 1038"), "G3": ("-.", "G3 (DSR > 0.95)"), "binding": ("-", "binding (G4)")}
JITTER_SEED = 20261105


def bins(lo: float, hi: float, w: float) -> list:
    n = int(round((hi - lo) / w))
    return [lo + k * w for k in range(n + 1)]


def style(ax) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)


def threshold_lines(ax, lines: dict, label_ys=None) -> None:
    """Vertical threshold lines; labels stepped down so neighbouring lines' labels do not collide."""
    for j, (k, (ls, lab)) in enumerate(LINE_STYLE.items()):
        ax.axvline(lines[k], color=INK, linestyle=ls, linewidth=1.2)
        if label_ys is not None:
            ax.text(lines[k] + 0.002, label_ys[j], f"{lab}\n{lines[k]:.4f}", fontsize=8.5, color=INK, va="top")


def main(src: str, out: str) -> int:
    d = json.loads(open(src).read())
    real, null, maxima = d["real_sharpe"], d["null_sharpe"], d["null_seed_maxima"]
    n_real_const = sum(1 for v in d["real_constant"] if v)
    lines = d["lines"]
    lo = math.floor(min(min(real), min(null)) / BIN_WIDTH - 1) * BIN_WIDTH
    hi = math.ceil(max(lines.values()) / BIN_WIDTH + 3) * BIN_WIDTH
    b = bins(lo, hi, BIN_WIDTH)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 8.2), sharex=True, gridspec_kw={"height_ratios": [3, 1.25]})
    ax1.hist(null, bins=b, weights=[1 / len(null)] * len(null), histtype="stepfilled", alpha=0.30, color=NULL_COLOR,
             edgecolor=NULL_COLOR, linewidth=0.8,
             label=f"null per-configuration SR_d (B5: 20 seeds x 20 configurations, n = {len(null)}; "
                   f"{d['null_n_constant']} no-trade series at 0)")
    ax1.hist(real, bins=b, weights=[1 / len(real)] * len(real), histtype="step", linewidth=2.0, color=REAL_COLOR,
             label=f"real OOF SR_d (E.36, n = {len(real)}; {n_real_const} no-trade series at 0)")
    top = ax1.get_ylim()[1]
    threshold_lines(ax1, lines, label_ys=(top * 0.72, top * 0.60, top * 0.48))
    ax1.set_ylabel("share of configurations per 0.01 bin", color=MUTED, fontsize=10)
    ax1.set_title("[quote removed: 19 words]",
                  color=INK, fontsize=12, loc="left")
    ax1.legend(fontsize=9, loc="upper left", frameon=False)
    style(ax1)

    rng = random.Random(JITTER_SEED)
    ys = [rng.uniform(-0.28, 0.28) for _ in maxima]
    ax2.scatter(maxima, ys, s=46, color=NULL_COLOR, edgecolor="#fcfcfb", linewidth=0.8, zorder=3,
                label="[quote removed: 16 words]")
    real_max = max(real)
    ax2.axvline(real_max, color=REAL_COLOR, linewidth=2.0, label=f"real max over 200: {real_max:.4f}")
    ax2.axvline(d["e_max_200_costed_df"], color=NULL_COLOR, linestyle=":", linewidth=1.5,
                label=f"report: E[max over 200], costed null, independent errors: {d['e_max_200_costed_df']:.4f}")
    ax2.axvline(d["e_max_200_zero_edge_df"], color=NULL_COLOR, linestyle="--", linewidth=1.5,
                label=f"report: E[max over 200], zero edge, independent errors: {d['e_max_200_zero_edge_df']:.4f}")
    threshold_lines(ax2, lines)
    ax2.set_ylim(-0.5, 2.1)
    ax2.set_yticks([])
    ax2.set_xlim(b[0], b[-1])
    ax2.set_xlabel("daily Sharpe SR_d = mean / population SD", color=MUTED, fontsize=10)
    ax2.legend(fontsize=8.5, loc="upper left", frameon=False)
    style(ax2)
    ax2.grid(False)
    ax2.spines["left"].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=140, facecolor="#fcfcfb")
    print(f"wrote {out}: real {len(real)}, null {len(null)}, maxima {len(maxima)}, x {b[0]:.2f}..{b[-1]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
