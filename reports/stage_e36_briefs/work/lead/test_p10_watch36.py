"""Tests for p10_watch36 (synthetic logs, a fake clock, dummy process groups). No real data."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p10_watch36 as w  # noqa: E402

BASE = datetime(2026, 11, 10, 9, 0, 0, tzinfo=w.PT).timestamp()  # a weekday, no DST change
THRESH = 3 * w.r_zl()


def stamp(t: float) -> str:
    d = datetime.fromtimestamp(t, w.PT)
    return d.strftime("%Y-%m-%d %H:%M:%S") + f",{int(round((t % 1) * 1000)) % 1000:03d}"


def line(t: float, msg: str, level: str = "INFO") -> str:
    return f"{stamp(t)} {level} {msg}"


def session_head(t: float, pid: int, max_procs: int = 8, lgbm_threads: int = 4) -> list:
    man = {"max_procs": max_procs, "lgbm_threads": lgbm_threads, "pid": pid, "start": "x"}
    return [line(t, "registration checked for 200 ids"), line(t + 0.01, "manifest " + json.dumps(man)),
            line(t + 0.02, "1200 fold tasks to run (200 configs)")]


def fold_start(t: float, cid: str = "E36-LF15L001A", k: int = 1) -> str:
    return line(t, f"start {cid} fold {k} (1 thr; pid 123; 11000 MB available)")


def write(path: Path, lines: list) -> Path:
    path.write_text("\n".join(lines) + "\n")
    return path


class FakeClock:
    def __init__(self, t0: float, step: float = 10.0):
        self.t, self.step = t0, step

    def __call__(self) -> float:
        return self.t

    def sleep(self, s: float) -> None:
        self.t += s


class FakeGroup:
    """A process group that dies on SIGTERM (or ignores it and dies on SIGKILL)."""

    def __init__(self, ignore_term: bool = False):
        self.is_alive, self.ignore_term, self.signals = True, ignore_term, []

    def alive(self, pgid: int) -> bool:
        return self.is_alive

    def kill(self, pgid: int, sig: int) -> None:
        self.signals.append(sig)
        if sig == signal.SIGKILL or not self.ignore_term:
            self.is_alive = False


def make_cfg(tmp_path: Path, build_s: float = 1000.0, **kw) -> w.Config:
    done = tmp_path / "search"
    (done / "E36-LF15L001A").mkdir(parents=True)
    (done / "E36-LF15L001A" / "DONE").write_text("{}")
    (done / "E36-LF15L001E").mkdir()  # no DONE marker
    return w.Config(pgid=99999, build_s=build_s, logs=[str(tmp_path / "run_*.log")], done_dir=done,
                    out=tmp_path / "p10_stop36.json", status=tmp_path / "status.json", **kw)


# ---- R_ZL reproduction ----

def test_r_zl_reproduces_reference_at_8_logit_2_lgbm():
    parts = w.r_zl_parts(8, 2, (22, 23, 26, 43))
    assert parts["R_s"] == pytest.approx(7965.04199427911, abs=1e-6)  # ref_zl.json scenarios.central.R_s
    assert round(parts["R_s"]) == 7965
    assert round(3 * parts["R_s"]) == 23895
    assert parts["logit_wall_s"] == pytest.approx(5824.871039039277, abs=1e-6)
    assert parts["lgbm_wall_s"] == pytest.approx(940.1709552398332, abs=1e-6)
    assert parts["build_s"] == 1200.0


def test_r_zl_rescales_with_process_counts_like_the_reference():
    assert round(w.r_zl(5, 2), 1) == 11460.0  # ref_zl.json PL5_R_s.central
    assert round(w.r_zl(14, 2), 1) == 5468.7  # ref_zl.json overnight_PL14_R_s.central
    # section 3 linear form: R = B + 2,372.6 + 38.53 x sum n_s at P_L 8, P_G 2
    assert w.r_zl() == pytest.approx(1200 + 2372.6 + 38.53 * 114, abs=1.0)


def test_r_zl_override_sets_threshold_to_three_times(tmp_path):
    cfg = make_cfg(tmp_path, r_zl_override=5000.0)
    assert cfg.threshold() == 15000.0


# ---- stop decision ----

def test_no_stop_below_threshold(tmp_path):
    cfg = make_cfg(tmp_path, build_s=1000.0)
    t_fit = BASE + 60
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [fold_start(t_fit)])
    clock, grp = FakeClock(t_fit + THRESH - 1000.0 - 100.0), FakeGroup()
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None,
                  max_checks=5)
    assert rec["event"] == "max checks reached"
    assert grp.signals == []
    assert not cfg.out.exists()
    assert rec["measured_s"] < rec["threshold_s"]
    assert json.loads(cfg.status.read_text())["event"] == "watching"


def test_stop_at_threshold_sends_sigterm_and_writes_stop_json(tmp_path):
    cfg = make_cfg(tmp_path, build_s=1000.0)
    t_fit = BASE + 60
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [fold_start(t_fit)])
    # first check 5 s below the threshold, second 5 s above it
    clock, grp = FakeClock(t_fit + THRESH - 1000.0 - 5.0), FakeGroup()
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None,
                  max_checks=5)
    assert rec["event"] == "P10.3 3x stop"
    assert grp.signals == [signal.SIGTERM]
    assert rec["signal"] == "SIGTERM"
    stop = json.loads(cfg.out.read_text())
    assert stop["measured_s"] == pytest.approx(THRESH + 5.0, abs=0.2)
    assert stop["threshold_s"] == round(THRESH, 1) == 23895.1
    assert stop["build_s"] == 1000.0 and stop["fits_net_s"] == pytest.approx(THRESH - 1000.0 + 5.0, abs=0.2)
    assert stop["first_fit"] == w.fmt(t_fit)
    assert stop["done_configs"] == ["E36-LF15L001A"] and stop["n_done_configs"] == 1
    assert stop["process_counts_match"] is True
    for key in ("pauses", "dead_spans", "pause_s", "dead_s", "time", "signal_done_time", "r_zl_s"):
        assert key in stop


def test_stop_escalates_to_sigkill_when_term_is_ignored(tmp_path):
    cfg = make_cfg(tmp_path, build_s=0.0, term_wait=30.0)
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [fold_start(BASE + 1)])
    clock, grp = FakeClock(BASE + THRESH + 100), FakeGroup(ignore_term=True)
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None)
    assert grp.signals == [signal.SIGTERM, signal.SIGKILL]
    assert rec["signal"] == "SIGKILL"
    assert clock.t - (BASE + THRESH + 100) == pytest.approx(30.0)


def test_collector_pause_is_excluded(tmp_path):
    cfg = make_cfg(tmp_path, build_s=0.0)
    t_fit = BASE + 60
    p0, p1 = t_fit + 3600, t_fit + 3600 + 1800
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [
        fold_start(t_fit), line(p0 - 5, "E36-LF15L001A fold 1 done 50.0 s"),
        line(p0, "collector window 15:30-16:00 PT: pausing submissions"),
        line(p1, "collector window over: resuming"), fold_start(p1 + 1, k=2)])
    # gross time is past the threshold, net of the 1,800 s pause it is below
    now = t_fit + THRESH + 1000
    clock, grp = FakeClock(now), FakeGroup()
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None,
                  max_checks=1)
    assert rec["event"] == "max checks reached" and grp.signals == []
    assert rec["pause_s"] == pytest.approx(1800.0, abs=0.01)
    assert rec["fits_net_s"] == pytest.approx(THRESH + 1000 - 1800, abs=0.1)
    assert len(rec["pauses"]) == 1


def test_open_pause_runs_to_now(tmp_path):
    t_fit = BASE + 60
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [
        fold_start(t_fit), line(t_fit + 100, "collector window 15:30-16:00 PT: pausing submissions")])
    a = w.analyse(w.read_logs([str(tmp_path / "run_*.log")]), t_fit + 400)
    assert a["pause_s"] == pytest.approx(300.0, abs=0.01)
    assert a["fits_net_s"] == pytest.approx(100.0, abs=0.01)


def test_restart_gap_is_excluded(tmp_path):
    cfg = make_cfg(tmp_path, build_s=0.0)
    t_fit = BASE + 60
    last_old = t_fit + 5000
    restart = last_old + 7200  # runner dead for 2 h
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [fold_start(t_fit),
                                                           line(last_old, "E36-LF15L001A fold 1 done 9.0 s")])
    write(tmp_path / "run_b.log", session_head(restart, 2) + [fold_start(restart + 1, k=2)])
    now = restart + 1000
    clock, grp = FakeClock(now), FakeGroup()
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None,
                  max_checks=1)
    assert rec["dead_s"] == pytest.approx(7200.0, abs=0.01)
    assert rec["fits_net_s"] == pytest.approx(5000 + 1000, abs=0.1)
    assert rec["first_fit"] == w.fmt(t_fit)
    assert len(rec["sessions"]) == 2 and len(rec["dead_spans"]) == 1


def test_pause_cut_by_a_crash_ends_at_the_sessions_last_line(tmp_path):
    t_fit = BASE + 60
    p0 = t_fit + 1000
    restart = p0 + 5000
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [
        fold_start(t_fit), line(p0, "collector window 15:30-16:00 PT: pausing submissions")])
    write(tmp_path / "run_b.log", session_head(restart, 2) + [fold_start(restart + 1, k=2)])
    a = w.analyse(w.read_logs([str(tmp_path / "run_*.log")]), restart + 500)
    assert a["pause_s"] == 0.0 and a["dead_s"] == pytest.approx(5000.0, abs=0.01)
    assert a["fits_net_s"] == pytest.approx(1500.0, abs=0.1)


def test_same_lines_in_two_files_count_once(tmp_path):
    t_fit = BASE + 60
    body = session_head(BASE, 1) + [
        fold_start(t_fit), line(t_fit + 100, "collector window 15:30-16:00 PT: pausing submissions"),
        line(t_fit + 400, "collector window over: resuming")]
    write(tmp_path / "run_a.log", body)
    write(tmp_path / "stdout.log", body + ["rc=0 " + datetime.fromtimestamp(t_fit + 900, w.PT)
                                           .strftime("%Y-%m-%d %H:%M:%S %Z")])
    parsed = w.read_logs([str(tmp_path / "run_*.log"), str(tmp_path / "stdout.log")])
    a = w.analyse(parsed, t_fit + 1000)
    assert len(a["sessions"]) == 1 and a["pause_s"] == pytest.approx(300.0, abs=0.01)
    assert a["rc_line"].startswith("rc=0")


# ---- end conditions ----

def test_rc_line_ends_the_watch(tmp_path):
    cfg = make_cfg(tmp_path, build_s=0.0)
    cfg.logs.append(str(tmp_path / "stdout.log"))
    t_fit = BASE + 60
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [fold_start(t_fit)])
    write(tmp_path / "stdout.log", [line(t_fit + 50, "finished: 200/200 configs DONE (0 failed: []); not done: []"),
                                    "rc=0 " + datetime.fromtimestamp(t_fit + 51, w.PT).strftime("%Y-%m-%d %H:%M:%S %Z")])
    clock, grp = FakeClock(t_fit + THRESH + 500), FakeGroup()  # past the threshold, but the search has ended
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None)
    assert rec["event"] == "search ended by itself" and rec["reason"] == "rc line"
    assert grp.signals == [] and not cfg.out.exists()


def test_rc_line_of_an_earlier_session_does_not_end_the_watch(tmp_path):
    t_fit = BASE + 60
    write(tmp_path / "out_a.log", session_head(BASE, 1) + [fold_start(t_fit), line(t_fit + 10, "x"),
                                                           "rc=1"])  # untimed rc: takes the time before it
    write(tmp_path / "out_b.log", session_head(t_fit + 600, 2) + [fold_start(t_fit + 601, k=2)])
    a = w.analyse(w.read_logs([str(tmp_path / "out_*.log")]), t_fit + 700)
    assert a["rc_line"] is None


def test_gone_process_group_ends_the_watch(tmp_path):
    cfg = make_cfg(tmp_path)
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [fold_start(BASE + 1)])
    clock, grp = FakeClock(BASE + 100), FakeGroup()
    grp.is_alive = False
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None)
    assert rec["reason"] == "process group gone" and grp.signals == []


def test_malformed_lines_are_counted_and_do_not_crash(tmp_path):
    cfg = make_cfg(tmp_path, build_s=0.0)
    t_fit = BASE + 60
    write(tmp_path / "run_a.log", session_head(BASE, 1) + [
        "2026-13-45 99:99:99,123 INFO bad date", "garbage \x00\x01 line", "Traceback (most recent call last):",
        '  File "x.py", line 1', fold_start(t_fit), "2026-11-1"])
    (tmp_path / "run_b.log").write_bytes(b"\xff\xfe\xfa binary\n")
    clock, grp = FakeClock(t_fit + 100), FakeGroup()
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None,
                  max_checks=1)
    assert rec["malformed_lines"] == 2  # the bad date and the cut-off timestamp
    assert rec["untimed_lines"] == 4    # garbage, two traceback lines, the binary line
    assert rec["fits_net_s"] == pytest.approx(100.0, abs=0.01)


def test_missing_log_is_not_an_error(tmp_path):
    cfg = make_cfg(tmp_path, build_s=10.0)
    clock, grp = FakeClock(BASE), FakeGroup()
    rec = w.watch(cfg, clock=clock, sleep=clock.sleep, alive=grp.alive, kill=grp.kill, emit=lambda s: None,
                  max_checks=1)
    assert rec["first_fit"] is None and rec["measured_s"] == 10.0


def test_fall_back_hour_is_monotonic(tmp_path):
    # 2025-11-02: 01:00-02:00 Vancouver happened twice (PDT, then PST); since 2026-11-01 tzdata has [location removed] on
    # permanent UTC-7 (MST), so no repeated hour remains, but the logic is kept for old logs
    write(tmp_path / "run_a.log", ["2025-11-02 01:50:00,000 INFO start E36-LF15L001A fold 1 (x)",
                                   "2025-11-02 01:10:00,000 INFO later line in PST"])
    ev = w.read_logs([str(tmp_path / "run_a.log")]).events
    assert ev[1][0] - ev[0][0] == pytest.approx(20 * 60, abs=0.01)


def test_process_count_mismatch_is_flagged(tmp_path):
    cfg = make_cfg(tmp_path)
    write(tmp_path / "run_a.log", session_head(BASE, 1, max_procs=5) + [fold_start(BASE + 1)])
    a = w.analyse(w.read_logs(cfg.logs), BASE + 10)
    snap = w.snapshot(cfg, w.read_logs(cfg.logs), a, BASE + 10)
    assert snap["manifest_counts"][0]["p_l"] == 5 and snap["process_counts_match"] is False


def test_parse_args_refuses_own_group_and_low_pgid(tmp_path):
    base = ["--build-seconds", "1", "--log", "x", "--done-dir", str(tmp_path), "--out", str(tmp_path / "o")]
    for pg in ("1", "0", str(os.getpgrp())):
        with pytest.raises(SystemExit):
            w.parse_args(["--pgid", pg] + base)
    cfg = w.parse_args(["--pgid", "424242"] + base)
    assert cfg.threshold() == pytest.approx(3 * 7965.04199427911)


# ---- real signals on dummy process groups ----

def _reap(proc: subprocess.Popen) -> None:
    threading.Thread(target=proc.wait, daemon=True).start()


def test_real_sleep_group_is_stopped_with_sigterm(tmp_path):
    proc = subprocess.Popen(["sleep", "120"], start_new_session=True)
    _reap(proc)
    try:
        cfg = make_cfg(tmp_path, build_s=THRESH + 1.0)  # over the threshold at the first check
        cfg.pgid = os.getpgid(proc.pid)
        rec = w.watch(cfg, emit=lambda s: None, max_checks=1)
        assert rec["signal"] == "SIGTERM" and rec["group_alive_after"] is False
        assert proc.wait(timeout=5) == -signal.SIGTERM
    finally:
        if proc.poll() is None:
            proc.kill()


def test_real_group_ignoring_sigterm_gets_sigkill(tmp_path):
    code = "import signal,sys,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); print('ready', flush=True); " \
           "time.sleep(120)"
    proc = subprocess.Popen([sys.executable, "-c", code], start_new_session=True, stdout=subprocess.PIPE, text=True)
    assert proc.stdout.readline().strip() == "ready"
    _reap(proc)
    try:
        cfg = make_cfg(tmp_path, build_s=THRESH + 1.0, term_wait=1.5)
        cfg.pgid = os.getpgid(proc.pid)
        t0 = time.time()
        rec = w.watch(cfg, emit=lambda s: None, max_checks=1)
        assert rec["signal"] == "SIGKILL" and rec["group_alive_after"] is False
        assert 1.0 <= time.time() - t0 < 10
        assert proc.wait(timeout=5) == -signal.SIGKILL
    finally:
        if proc.poll() is None:
            proc.kill()
