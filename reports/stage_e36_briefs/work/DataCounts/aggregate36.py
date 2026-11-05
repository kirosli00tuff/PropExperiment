"""Aggregate per_date/*.json into DC_counts.md tables (counts and shares only)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT_MD = HERE.parent / "DC_counts.md"
CATS = ("cat_a_on_T", "cat_b_later_CM", "cat_c_later_other", "cat_d_later_batch", "cat_e_pre_T")


def load() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted((HERE / "per_date").glob("*.json"))]


def stats(vals: list[float]) -> tuple[float, float, float]:
    a = np.asarray(vals, dtype=float)
    return float(np.median(a)), float(np.percentile(a, 5)), float(np.percentile(a, 95))


def row(label: str, num: list[int], den: list[int], pooled_n: int | None = None) -> str:
    keep = [(n, d) for n, d in zip(num, den, strict=True) if d > 0]
    med, p5, p95 = stats([n / d for n, d in keep])
    tn, td = sum(num), sum(den)
    return (f"[quote removed: 19 words]")


HEAD = ("[quote removed: 18 words]"
        "per-date p95 | dates used |\n|---|---|---|---|---|---|---|---|")


def main() -> None:
    rows = load()
    assert len(rows) == 816, len(rows)
    now = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True, check=True).stdout.strip()
    g = lambda k, f: [r[k][f] for r in rows]  # noqa: E731
    lines = [f"# DC counts (Stage E.36 P4.1), DataCounts-SonnetHigh", f"Generated {now} (America/Vancouver). 816 trade dates, "
             "ZL records after the P1.2 drops (data36.load_zl). Counts only. Scripts: work/DataCounts/.", ""]
    lines += ["Total kept records: " + f"{sum(r['kept_after_drops'] for r in rows):,}", ""]
    lines += ["## DC1 day-session share (ts_recv CT in [08:30:00, 13:20:00))", HEAD,
              row("ZL records in day session", g("dc1", "records_session"), g("dc1", "records")),
              row("T records in day session", g("dc1", "t_records_session"), g("dc1", "t_records")), ""]
    # DC2
    at = g("dc2", "t_at_touch")
    lines += ["## DC2 trades at the touch and where the touch first gives way",
              "[quote removed: 18 words]"
              "[quote removed: 20 words]"
              "batches containing a T at the touch {:,}.".format(
                  sum(g("dc2", "batches")), sum(g("dc2", "trailing_records")), sum(g("dc2", "first_batch_trades")),
                  sum(g("dc2", "t_records_in_complete_batches")), sum(at), sum(g("dc2", "batches_with_t_at_touch"))),
              "", "Shares are of T records at the touch.", HEAD]
    labels = {"cat_a_on_T": "(a) on the T record itself", "cat_b_later_CM": "(b) on a later C or M record of the batch",
              "cat_c_later_other": "(c) on another later record of the batch",
              "cat_d_later_batch": "(d) only in a later batch", "cat_e_pre_T": "(e) before the T record in the same batch "
              "(outside the brief's four; READING R3)"}
    lines += [row(labels[c], g("dc2", c), at) for c in CATS]
    lines += [row("memo: (d) never within the day", g("dc2", "cat_d_of_which_never_in_day"), at),
              row("memo: first event is a better touch price (R4)", g("dc2", "first_dev_better"), at)]
    chk = sum(sum(g("dc2", c)) for c in CATS) == sum(at)
    lines += ["", f"Check: (a)+(b)+(c)+(d)+(e) equals T at the touch: {chk}.", ""]
    ab = at  # shares over a-d only
    ad_den = [a - e for a, e in zip(at, g("dc2", "cat_e_pre_T"), strict=True)]
    lines += ["Shares of (a)-(d) only (excluding (e)):", HEAD]
    lines += [row(labels[c], g("dc2", c), ad_den) for c in CATS[:4]] + [""]
    del ab
    # DC4
    lines += ["## DC4 side N among T records in [08:30:00, 08:30:05) CT",
              "Per-date columns use only dates with at least one T record in the window.", HEAD,
              row("T with side N", g("dc4", "t_side_N"), g("dc4", "t_records")), ""]
    # DC5
    secs = g("dc5", "session_seconds")
    lines += ["## DC5 day-session seconds with a touch move",
              "[quote removed: 20 words]"
              "record's. Pairs with an undefined or non-positive price skipped: bid {:,}, ask {:,} (READING R5).".format(
                  sum(g("dc5", "skipped_pairs_bid")), sum(g("dc5", "skipped_pairs_ask"))), HEAD,
              row("seconds with a bid-touch fall", g("dc5", "bid_fall_seconds"), secs),
              row("seconds with an ask-touch rise", g("dc5", "ask_rise_seconds"), secs), ""]
    lines += ["## DC3", "pending: lead follow-up (feat36.py F10.10/F10.11 not final at launch).", ""]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written", OUT_MD)


if __name__ == "__main__":
    main()
