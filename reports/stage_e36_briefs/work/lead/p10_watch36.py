"""P10.3 compute stop for the E.36 ZL search (lead ruling R-S3-E44; WatchCoder-OpusHigh).

Measured search wall time = B + fit wall time.
  B         the production feature build, first to last DONE (--build-seconds; the lead measures it).
  fit time  from the first real-outcome fold start in the runner logs ("INFO start <cid> fold <k>") to now, minus
            (a) every span the runner logs as a collector-window pause, from "pausing submissions" to
                "collector window over: resuming" (run_search36.wait_for_window), and
            (b) dead time: the gap between a runner session's last log line and the next session's first line when
                the runner was restarted (no runner alive).
            Everything is re-parsed from the logs at every check; nothing relies on this watchdog having run
            continuously.
Stop when measured > 3 x R_ZL (P10.3: "stops when its measured wall time exceeds 3 x R_ZL"): SIGTERM to the
runner's process group, wait up to --term-wait (30 s), then SIGKILL; write the STOP json (--out). The watchdog exits
by itself, without a STOP, when the runner's rc line appears or its process group is gone. Checks every 10 s.
Printed times are America/Vancouver.

R_ZL (r_zl below) is the frozen formula of reports/stage_e34_briefs/P10_compute_ref.md sections 2-3, taken
literally from its script work/ComputeRef-OpusHigh/ref_zl.py (sha256 57de4f8b...), central scenario:
  R_ZL = B_ZL + eta*kappa*phi * [ sum_s 180 * t_L(n_s) / P_L  +  sum_s 120 * t_G(n_s) / P_G ]
  t_m(n) = t5_m * (a_m + n) / (a_m + 59),  a_m = (59*rho_m - 23) / (1 - rho_m)      (A1, affine form)
Inputs it takes: the process counts P_L (LOGIT processes) and P_G (LGBM fits at a time) and the four set sizes n_s
(defaults 22, 23, 26, 43: S_crush, S_prop, S_book, S_pool). Fixed at the reference's central values: B_ZL = 1,200 s
(A6; the measured B enters the measured side only, never the threshold), phi 0.98 (A3), kappa 1.0 (A4), eta 1.06
(A5), E.33's anchors from ref_v03.json (sha256 f0f7d76a...): S5 LOGIT 23,602.7 s over 216 folds, rho 0.492659;
S5 LGBM 721.8 s over 144 folds, rho 0.707670; 180 LOGIT and 120 LGBM folds a set (6 and 4 settings x 5 labels x 6
folds). At P_L 8, P_G 2: R_ZL = 7,965 s, stop 23,895 s. --r-zl overrides R_ZL (the stop is still 3 x).

  uv run python reports/stage_e36_briefs/work/lead/p10_watch36.py --pgid PGID --build-seconds B \
      --log '<root>/search/_logs/run_*.log' --log <runner stdout file with the rc line> \
      --done-dir <root>/search --out <STOP json> [--status <status json>] [--p-l 8 --p-g 2] [--r-zl S]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import signal
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Vancouver")

# ---- frozen reference (P10_compute_ref.md sections 1-3; ref_zl.py central) ----
N1, N5 = 23, 59
ANCHORS = {  # ref_v03.json: per_set_model."S5 <m>" measured_s / measured_folds, rho.<m>
    "LOGIT": {"s5_measured_s": 23602.7, "s5_folds": 216, "rho": 0.492659},
    "LGBM": {"s5_measured_s": 721.8, "s5_folds": 144, "rho": 0.707670},
}
FOLDS_PER_SET = {"LOGIT": 6 * 5 * 6, "LGBM": 4 * 5 * 6}
PHI, KAPPA, ETA = 0.98, 1.0, 1.06
B_ZL = 1200.0
DEFAULT_SETS = (22, 23, 26, 43)
STOP_MULTIPLE = 3.0
KILL_SETTLE_S = 5.0  # wait for the kernel to remove the group after SIGKILL

# ---- run_search36 / wrapper log formats ----
TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)(?:,(\d{3}))?(?=\s|$)")
TS_LIKE = re.compile(r"^\d{4}-\d")
RC = re.compile(r"^rc=(-?\d+)\b\s*(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)?")
FOLD_START = re.compile(r" INFO start (\S+) fold (\d+) ")
PAUSE_ON = "collector window 15:30-16:00 PT: pausing submissions"
PAUSE_OFF = "collector window over: resuming"
SESSION_REG = "INFO registration checked for "
SESSION_MANIFEST = "INFO manifest {"


def r_zl_parts(p_l: int = 8, p_g: int = 2, set_sizes=DEFAULT_SETS) -> dict:
    """[quote removed: 16 words]"""
    if p_l < 1 or p_g < 1:
        raise ValueError("process counts must be >= 1")
    sizes = tuple(int(n) for n in set_sizes)
    if len(sizes) != 4 or min(sizes) < 1:
        raise ValueError("four positive set sizes expected")
    walls = {}
    for m, procs in (("LOGIT", p_l), ("LGBM", p_g)):
        anc = ANCHORS[m]
        t5 = anc["s5_measured_s"] / anc["s5_folds"]
        a = (N5 * anc["rho"] - N1) / (1.0 - anc["rho"])
        fold_cpu = sum(FOLDS_PER_SET[m] * t5 * (a + n) / (a + N5) for n in sizes)
        walls[m] = ETA * KAPPA * PHI * fold_cpu / procs
    return {"build_s": B_ZL, "logit_wall_s": walls["LOGIT"], "lgbm_wall_s": walls["LGBM"],
            "R_s": B_ZL + walls["LOGIT"] + walls["LGBM"], "p_l": p_l, "p_g": p_g, "set_sizes": list(sizes)}


def r_zl(p_l: int = 8, p_g: int = 2, set_sizes=DEFAULT_SETS) -> float:
    return r_zl_parts(p_l, p_g, set_sizes)["R_s"]


def fmt(t: float | None) -> str | None:
    return None if t is None else datetime.fromtimestamp(t, PT).strftime("%Y-%m-%d %H:%M:%S %Z")


def local_epoch(text: str, prev: float | None) -> float:
    """Naive America/Vancouver wall time -> epoch. In the repeated fall-back hour, take the later instant when the
    earlier one would run backwards against the previous line of the same file (lines in a file are in order)."""
    naive = datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
    e0 = naive.replace(tzinfo=PT, fold=0).timestamp()
    e1 = naive.replace(tzinfo=PT, fold=1).timestamp()
    if e0 != e1 and prev is not None and e0 < prev <= e1 + 1.0:
        return e1
    return e0


@dataclass
class Parsed:
    events: list = field(default_factory=list)   # (epoch, kind, text); kind: line | rc
    files: list = field(default_factory=list)
    untimed: int = 0      # non-empty lines with no timestamp (traceback continuations, stray output)
    malformed: int = 0    # timestamp-like prefix that does not parse
    unreadable: list = field(default_factory=list)


def parse_file(path: Path) -> tuple:
    """Events of one file in order, plus its untimed and malformed counts. An rc line without a time takes the
    time of the timed line before it."""
    events, untimed, malformed, prev = [], 0, 0, None
    text = path.read_text(errors="replace")
    for raw in text.splitlines():
        line = raw.rstrip("\r")
        if not line.strip():
            continue
        m_rc = RC.match(line)
        if m_rc:
            t = prev
            if m_rc.group(2):
                try:
                    t = local_epoch(m_rc.group(2), prev)
                except ValueError:
                    malformed += 1
            if t is not None:
                events.append((t, "rc", line))
            continue
        m = TS.match(line)
        if not m:
            if TS_LIKE.match(line):
                malformed += 1
            else:
                untimed += 1
            continue
        try:
            t = local_epoch(m.group(1), prev) + (int(m.group(2)) / 1000 if m.group(2) else 0.0)
        except ValueError:
            malformed += 1
            continue
        prev = t
        events.append((t, "line", line))
    return events, untimed, malformed


def read_logs(patterns: list) -> Parsed:
    """All files matching the patterns (re-globbed at every check). A line logged to two files (the runner's
    run_*.log and its stderr copy in the stdout file) is one event: the multiset union keeps the larger count."""
    out = Parsed()
    paths = []
    for pat in patterns:
        hits = sorted(glob.glob(pat)) if any(ch in pat for ch in "*?[") else ([pat] if Path(pat).exists() else [])
        paths.extend(p for p in hits if p not in paths)
    merged: Counter = Counter()
    for p in paths:
        try:
            evs, untimed, malformed = parse_file(Path(p))
        except OSError as exc:
            out.unreadable.append(f"{p}: {exc}")
            continue
        out.files.append(p)
        out.untimed += untimed
        out.malformed += malformed
        merged |= Counter(evs)
    out.events = sorted(merged.elements(), key=lambda e: e[0])
    return out


def _merge(intervals: list) -> list:
    res = []
    for a, b in sorted(i for i in intervals if i[1] > i[0]):
        if res and a <= res[-1][1]:
            res[-1][1] = max(res[-1][1], b)
        else:
            res.append([a, b])
    return res


def _clip(intervals: list, lo: float, hi: float) -> list:
    return [(max(a, lo), min(b, hi)) for a, b in intervals if min(b, hi) > max(a, lo)]


def analyse(parsed: Parsed, now: float) -> dict:
    """Sessions, pauses, dead spans, first fit and fit time net of exclusions, at time now."""
    first_fit = first_fit_line = None
    sessions, pauses, deads = [], [], []
    open_pause, prev_t, prev_text, manifests = None, None, "", []
    rc_events = []
    for t, kind, text in parsed.events:
        if kind == "rc":
            rc_events.append((t, text))
            continue
        is_start = SESSION_REG in text or (SESSION_MANIFEST in text and SESSION_REG not in prev_text)
        if is_start:
            if prev_t is not None:
                if open_pause is not None:
                    pauses.append((open_pause, prev_t))
                    open_pause = None
                deads.append((prev_t, t))
            sessions.append(t)
        if SESSION_MANIFEST in text:
            manifests.append(text.split("INFO manifest ", 1)[1])
        if first_fit is None and FOLD_START.search(text):
            first_fit, first_fit_line = t, text
        if PAUSE_ON in text and open_pause is None:
            open_pause = t
        elif PAUSE_OFF in text and open_pause is not None:
            pauses.append((open_pause, t))
            open_pause = None
        prev_t, prev_text = t, text
    if open_pause is not None:
        pauses.append((open_pause, max(now, open_pause)))
    latest_start = sessions[-1] if sessions else None
    rc_line = next((txt for t, txt in rc_events if latest_start is None or t >= latest_start), None)
    res = {"first_fit": first_fit, "first_fit_line": first_fit_line, "sessions": sessions, "pauses": pauses,
           "deads": deads, "last_line": prev_t, "rc_line": rc_line, "pause_s": 0.0, "dead_s": 0.0,
           "excluded_s": 0.0, "fits_gross_s": 0.0, "fits_net_s": 0.0, "manifest_counts": _manifest_counts(manifests)}
    if first_fit is None or now <= first_fit:
        return res
    cp, cd = _clip(pauses, first_fit, now), _clip(deads, first_fit, now)
    res["pause_s"] = sum(b - a for a, b in cp)
    res["dead_s"] = sum(b - a for a, b in cd)
    res["excluded_s"] = sum(b - a for a, b in _merge(cp + cd))
    res["fits_gross_s"] = now - first_fit
    res["fits_net_s"] = res["fits_gross_s"] - res["excluded_s"]
    return res


def _manifest_counts(manifests: list) -> list:
    """Process counts each session logged before its fits (manifest max_procs, lgbm_threads), for the lead's check
    against --p-l / --p-g. P_G = LGBM fits at a time = min(max_procs, 8 // lgbm_threads) (run_search36 docstring)."""
    out = []
    for text in manifests:
        try:
            m = json.loads(text)
            mp_, lt = int(m["max_procs"]), int(m["lgbm_threads"])
            out.append({"pid": m.get("pid"), "start": m.get("start"), "p_l": mp_, "p_g": min(mp_, 8 // lt)})
        except (ValueError, KeyError, TypeError):
            out.append({"unparsed": text[:120]})
    return out


def done_configs(done_dir: Path) -> list:
    if not done_dir.is_dir():
        return []
    return sorted(d.name for d in done_dir.iterdir() if d.is_dir() and (d / "DONE").exists())


def pg_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def atomic_write(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1) + "\n")
    os.replace(tmp, path)


@dataclass
class Config:
    pgid: int
    build_s: float
    logs: list
    done_dir: Path
    out: Path
    status: Path | None = None
    p_l: int = 8
    p_g: int = 2
    set_sizes: tuple = DEFAULT_SETS
    r_zl_override: float | None = None
    interval: float = 10.0
    term_wait: float = 30.0

    def r_zl(self) -> float:
        return self.r_zl_override if self.r_zl_override is not None else r_zl(self.p_l, self.p_g, self.set_sizes)

    def threshold(self) -> float:
        return STOP_MULTIPLE * self.r_zl()


def snapshot(cfg: Config, parsed: Parsed, a: dict, now: float) -> dict:
    measured = cfg.build_s + a["fits_net_s"]
    mc = [m for m in a["manifest_counts"] if "p_l" in m]
    return {
        "time": fmt(now), "first_fit": fmt(a["first_fit"]), "first_fit_line": a["first_fit_line"],
        "sessions": [fmt(t) for t in a["sessions"]],
        "pauses": [{"start": fmt(p), "end": fmt(q), "s": round(q - p, 1)} for p, q in a["pauses"]],
        "dead_spans": [{"start": fmt(p), "end": fmt(q), "s": round(q - p, 1)} for p, q in a["deads"]],
        "pause_s": round(a["pause_s"], 1), "dead_s": round(a["dead_s"], 1), "excluded_s": round(a["excluded_s"], 1),
        "fits_gross_s": round(a["fits_gross_s"], 1), "fits_net_s": round(a["fits_net_s"], 1),
        "build_s": cfg.build_s, "measured_s": round(measured, 1),
        "r_zl_s": round(cfg.r_zl(), 1), "r_zl_override": cfg.r_zl_override is not None,
        "r_zl_inputs": {"p_l": cfg.p_l, "p_g": cfg.p_g, "set_sizes": list(cfg.set_sizes), "B_ZL_s": B_ZL,
                        "phi": PHI, "kappa": KAPPA, "eta": ETA},
        "threshold_s": round(cfg.threshold(), 1),
        "manifest_counts": a["manifest_counts"],
        "process_counts_match": (all(m["p_l"] == cfg.p_l and m["p_g"] == cfg.p_g for m in mc) if mc else None),
        "log_files": parsed.files, "unreadable": parsed.unreadable,
        "untimed_lines": parsed.untimed, "malformed_lines": parsed.malformed,
    }


def stop(cfg: Config, rec: dict, clock, sleep, alive, kill) -> dict:
    rec = dict(rec, event="P10.3 3x stop", signal="pending")
    atomic_write(cfg.out, rec)  # a trace even if the watchdog dies during the wait
    sig = "none (process group already gone)"
    try:
        kill(cfg.pgid, signal.SIGTERM)
        sig = "SIGTERM"
        deadline = clock() + cfg.term_wait
        while alive(cfg.pgid) and clock() < deadline:
            sleep(1.0)
        if alive(cfg.pgid):
            kill(cfg.pgid, signal.SIGKILL)
            sig = "SIGKILL"
            deadline = clock() + KILL_SETTLE_S
            while alive(cfg.pgid) and clock() < deadline:
                sleep(0.2)
    except ProcessLookupError:
        pass  # the group ended between the check and the signal: sig keeps the last signal that reached it
    except PermissionError as exc:
        sig = f"failed: {exc}"
    rec.update(signal=sig, signal_done_time=fmt(clock()), group_alive_after=alive(cfg.pgid),
               done_configs=done_configs(cfg.done_dir))
    rec["n_done_configs"] = len(rec["done_configs"])
    atomic_write(cfg.out, rec)
    return rec


def watch(cfg: Config, clock=time.time, sleep=time.sleep, alive=pg_alive, kill=os.killpg, emit=print,
          max_checks: int | None = None) -> dict:
    checks = 0
    while True:
        now = clock()
        parsed = read_logs(cfg.logs)
        a = analyse(parsed, now)
        snap = snapshot(cfg, parsed, a, now)
        if a["rc_line"] is not None or not alive(cfg.pgid):
            end = dict(snap, event="search ended by itself",
                       reason="rc line" if a["rc_line"] is not None else "process group gone",
                       rc_line=a["rc_line"])
            if cfg.status:
                atomic_write(cfg.status, end)
            emit(json.dumps({k: end[k] for k in ("event", "reason", "time", "measured_s", "threshold_s")}))
            return end
        if cfg.build_s + a["fits_net_s"] > cfg.threshold():
            rec = stop(cfg, snap, clock, sleep, alive, kill)
            if cfg.status:
                atomic_write(cfg.status, rec)
            emit(json.dumps({k: rec[k] for k in ("event", "time", "measured_s", "threshold_s", "signal",
                                                 "n_done_configs")}))
            return rec
        if cfg.status:
            atomic_write(cfg.status, dict(snap, event="watching"))
        checks += 1
        if max_checks is not None and checks >= max_checks:
            return dict(snap, event="max checks reached")
        sleep(cfg.interval)


def parse_args(argv) -> Config:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pgid", type=int, required=True, help="the runner's process group id")
    ap.add_argument("--build-seconds", type=float, required=True, help="measured B, first to last DONE")
    ap.add_argument("--log", action="append", required=True,
                    help="runner log file or glob (repeatable; re-globbed at every check)")
    ap.add_argument("--done-dir", type=Path, required=True, help="<root>/search (one dir per config, DONE inside)")
    ap.add_argument("--out", type=Path, required=True, help="STOP json")
    ap.add_argument("--status", type=Path, default=None, help="status json rewritten at every check")
    ap.add_argument("--p-l", type=int, default=8)
    ap.add_argument("--p-g", type=int, default=2)
    ap.add_argument("--sets", type=int, nargs=4, default=list(DEFAULT_SETS), metavar="N")
    ap.add_argument("--r-zl", type=float, default=None, help="lead override of R_ZL in seconds (stop = 3 x)")
    ap.add_argument("--interval", type=float, default=10.0)
    ap.add_argument("--term-wait", type=float, default=30.0)
    args = ap.parse_args(argv)
    if args.pgid <= 1 or args.pgid == os.getpgrp():
        ap.error("--pgid must be the runner's group: > 1 and not this watchdog's own group")
    if args.build_seconds < 0 or (args.r_zl is not None and args.r_zl <= 0):
        ap.error("--build-seconds must be >= 0 and --r-zl > 0")
    if args.p_l < 1 or args.p_g < 1 or min(args.sets) < 1:
        ap.error("process counts and set sizes must be >= 1")
    return Config(pgid=args.pgid, build_s=args.build_seconds, logs=args.log, done_dir=args.done_dir, out=args.out,
                  status=args.status, p_l=args.p_l, p_g=args.p_g, set_sizes=tuple(args.sets),
                  r_zl_override=args.r_zl, interval=args.interval, term_wait=args.term_wait)


def main(argv=None) -> int:
    cfg = parse_args(argv)
    tz_ok = datetime.now().astimezone().utcoffset() == datetime.now(PT).utcoffset()
    print(json.dumps({"event": "watch start", "time": fmt(time.time()), "pgid": cfg.pgid, "build_s": cfg.build_s,
                      "r_zl_s": round(cfg.r_zl(), 1), "threshold_s": round(cfg.threshold(), 1),
                      "system_tz_is_vancouver": tz_ok}), flush=True)
    rec = watch(cfg, emit=lambda s: print(s, flush=True))
    return 0 if rec.get("event") != "P10.3 3x stop" or rec.get("signal") in ("SIGTERM", "SIGKILL") else 1


if __name__ == "__main__":
    sys.exit(main())
