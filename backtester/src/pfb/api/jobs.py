"""One job slot and cancel.

A job is one dashboard action in a background thread: a check, the trials of a confirmed preview, or an
engine check. The slot holds one job at a time; a second start is refused at once (Busy), never queued, and
the machine lock of pfb.dash.actions is probed first so a running Streamlit dashboard also makes it Busy.

Cancel: the running child was started by pfb.dash.actions.run_capped in its own session, so it is a
session leader among this process's children (/proc/<pid>/task/*/children). Only the job's own children are
signalled: a session-leader child that was not there when the job started and whose argv
begins with what actions.cli_argv builds (this interpreter, -P, -c and the pfb bootstrap). Any other child
of the server (the browser `pfb app` opened, which webbrowser also starts in a new session) is never touched.
Its process group gets SIGTERM, then SIGKILL after actions.TERM_GRACE_S, the same sequence as
actions._kill_group. A child that starts after the cancel is stopped the same way, and a trial job's on_step
raises JobCancelled before the next trial child starts, so no trial begins after a cancel. No ledger record
is written here: a trial that had begun keeps its begin record with no result ("open or crashed", counted at
begin, exactly as a crash).
"""

from __future__ import annotations

import contextlib
import os
import secrets
import signal
import threading
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pfb.api.errors import ApiError, busy, not_found
from pfb.dash import actions

STATE_RUNNING, STATE_DONE, STATE_FAILED = "running", "done", "failed"
STATE_TIMEOUT, STATE_CANCELLED = "timeout", "cancelled"
FINISHED = frozenset({STATE_DONE, STATE_FAILED, STATE_TIMEOUT, STATE_CANCELLED})
REAP_POLL_S = 0.1
WATCH_POLL_S = 0.25
KEPT_JOBS = 20
CANCEL_WAIT_S = 2.0
CLOSING_TEXT = "the server is shutting down; no new job starts"
TIMEOUT_MARK = "timeout: the run passed"


class JobCancelled(Exception):
    """Raised from a job's on_step after a cancel: the next child is not started."""


class JobStopped(Exception):
    """Raised from a job's on_step when a guard fails (N moved; a file changed): the next child
    is not started and the job fails with code and reason."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(f"{code}: {reason}")
        self.code = code
        self.reason = reason


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------- the children ----
def _children_files(pid: int) -> list[Path]:
    task_dir = Path(f"/proc/{pid}/task")
    try:
        return [task / "children" for task in task_dir.iterdir()]
    except OSError:
        return []


def _direct_children(pid: int) -> set[int]:
    """This process's children from /proc/<pid>/task/*/children, else a scan of /proc/*/stat."""
    found: set[int] = set()
    files = _children_files(pid)
    readable = False
    for path in files:
        try:
            text = path.read_text()
        except OSError:
            continue
        readable = True
        found.update(int(tok) for tok in text.split())
    if readable:
        return found
    for stat in Path("/proc").glob("[0-9]*/stat"):
        with contextlib.suppress(OSError, ValueError, IndexError):
            fields = stat.read_text().rsplit(")", 1)[1].split()
            if int(fields[1]) == pid:
                found.add(int(stat.parent.name))
    return found


def _is_session_leader(pid: int) -> bool:
    try:
        return os.getsid(pid) == pid
    except (ProcessLookupError, PermissionError):
        return False


def session_children(pid: int | None = None) -> list[int]:
    """The children of pid (default: this process) that lead their own session: run_capped's children."""
    return sorted(c for c in _direct_children(pid or os.getpid()) if _is_session_leader(c))


def _argv(pid: int) -> list[str]:
    """pid's argv from /proc/<pid>/cmdline (empty when unreadable)."""
    try:
        raw = Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return []
    words = raw.split(b"\0")
    if words and words[-1] == b"":
        words = words[:-1]
    return [w.decode("utf-8", errors="replace") for w in words]


def is_pfb_child(pid: int) -> bool:
    """pid's argv begins with what actions.cli_argv builds: this interpreter, -P, -c, the bootstrap."""
    prefix = actions.cli_argv([])
    argv = _argv(pid)
    return bool(prefix) and argv[: len(prefix)] == prefix


def child_args(pid: int) -> list[str]:
    """The pfb arguments of a run_capped child (its argv after the -c bootstrap), else its argv."""
    try:
        argv = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
    except OSError:
        return []
    words = [w.decode("utf-8", errors="replace") for w in argv if w]
    if "-c" in words:
        at = words.index("-c")
        return words[at + 2 :]
    return words


def _alive(pid: int) -> bool:
    """pid exists and is not a zombie."""
    try:
        text = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return False
    state = text.rsplit(")", 1)[1].split()[0]
    return state != "Z"


def _signal_group(pgid: int, signum: int) -> None:
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(pgid, signum)


def stop_group(pgid: int, grace_s: float = actions.TERM_GRACE_S) -> None:
    """SIGTERM to the group, up to grace_s for its leader to exit, then SIGKILL to what is left."""
    _signal_group(pgid, signal.SIGTERM)
    deadline = time.monotonic() + grace_s
    while _alive(pgid) and time.monotonic() < deadline:
        time.sleep(REAP_POLL_S / 2)
    _signal_group(pgid, signal.SIGKILL)


# ----------------------------------------------------------------------------------- a job ----
@dataclass
class _Step:
    name: str
    started_utc: str
    started: float
    ended: float | None = None


@dataclass
class JobOutcome:
    """What a job's work returns: its final state, payload and step results."""

    state: str
    result: dict[str, Any] | None
    steps: Sequence[dict[str, Any]] = ()
    run_ids: Sequence[str] = ()
    error: dict[str, str] | None = None


@dataclass
class Job:
    job_id: str
    kind: str
    windows: int | None = None
    started_utc: str = field(default_factory=_utc_now)
    started: float = field(default_factory=time.monotonic)
    state: str = STATE_RUNNING
    ended: float | None = None
    cancel_requested: bool = False
    result: dict[str, Any] | None = None
    error: dict[str, str] | None = None
    run_ids: list[str] = field(default_factory=list)
    foreign: frozenset[int] = frozenset()  # the server's session-leader children before the job started
    child_pids: set[int] = field(default_factory=set)  # the job's own children seen so far
    _progress: list[_Step] = field(default_factory=list)
    _results: list[dict[str, Any]] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock)
    done_event: threading.Event = field(default_factory=threading.Event)

    @property
    def finished(self) -> bool:
        return self.state in FINISHED

    def progress(self, name: str) -> None:
        """A step starts (actions' on_step names); the previous one ends."""
        now = time.monotonic()
        with self._lock:
            if self._progress and self._progress[-1].ended is None:
                self._progress[-1].ended = now
            self._progress.append(_Step(name, _utc_now(), now))

    def step_names(self) -> list[str]:
        """The names of the steps started so far, in order."""
        with self._lock:
            return [step.name for step in self._progress]

    def own_children(self) -> list[int]:
        """The job's own running children: session leaders started after the job began whose argv is
        a pfb child's (is_pfb_child); recorded in child_pids. Never another child of the server."""
        found = [
            pid
            for pid in session_children()
            if pid not in self.foreign and (pid in self.child_pids or is_pfb_child(pid))
        ]
        with self._lock:
            self.child_pids.update(found)
        return found

    def check_cancel(self) -> None:
        if self.cancel_requested:
            raise JobCancelled(self.job_id)

    def on_step(self, name: str) -> None:
        """run_trials' on_step: stop before the next child after a cancel, else record the step."""
        self.check_cancel()
        self.progress(name)

    def finish(self, outcome: JobOutcome) -> None:
        now = time.monotonic()
        with self._lock:
            if self._progress and self._progress[-1].ended is None:
                self._progress[-1].ended = now
            self._results = [dict(s) for s in outcome.steps]
            self.result = outcome.result
            self.error = outcome.error
            self.run_ids = list(outcome.run_ids)
            self.ended = now
            self.state = outcome.state
        self.done_event.set()

    # ------------------------------------------------------------------------------ JSON ----
    def _step_rows(self, now: float) -> list[dict[str, Any]]:
        results = {str(r.get("name")): r for r in self._results}
        rows: list[dict[str, Any]] = []
        seen: set[str] = set()
        for step in self._progress:
            seen.add(step.name)
            done = results.get(step.name, {})
            end = step.ended if step.ended is not None else now
            rows.append(
                {
                    "name": step.name,
                    "ok": done.get("ok"),
                    "message": done.get("message"),
                    "run_id": done.get("run_id"),
                    "started_utc": step.started_utc,
                    "elapsed_s": round(end - step.started, 3),
                }
            )
        for name, done in results.items():
            if name not in seen:
                rows.append(
                    {
                        "name": name,
                        "ok": done.get("ok"),
                        "message": done.get("message"),
                        "run_id": done.get("run_id"),
                        "started_utc": None,
                        "elapsed_s": None,
                    }
                )
        return rows

    def to_json(self) -> dict[str, Any]:
        with self._lock:
            now = time.monotonic() if self.ended is None else self.ended
            current = self._progress[-1] if self._progress and not self.finished else None
            window = _window_index(current.name) if current else None
            return {
                "job_id": self.job_id,
                "kind": self.kind,
                "state": self.state,
                "started_utc": self.started_utc,
                "elapsed_s": round(now - self.started, 3),
                "step": current.name if current else None,
                "step_elapsed_s": round(now - current.started, 3) if current else None,
                "window": window,
                "windows": self.windows,
                "window_index": window,
                "windows_total": self.windows,
                "steps": self._step_rows(now),
                "run_ids": list(self.run_ids),
                "cancel_requested": self.cancel_requested,
                "result": self.result,
                "error": self.error,
            }


def _window_index(name: str) -> int | None:
    prefix = f"{actions.STEP_TRIAL}, window "
    if not name.startswith(prefix):
        return None
    tail = name.removeprefix(prefix)
    return int(tail) if tail.isdigit() else None


# ---------------------------------------------------------------------------------- the slot ----
Work = Callable[[Job], JobOutcome]
StepNamer = Callable[[list[str]], str | None]


class JobSlot:
    """One job at a time, plus the machine lock; cancel stops the running child."""

    def __init__(self, lock_path: Path | None = None, grace_s: float = actions.TERM_GRACE_S) -> None:
        self._lock = threading.Lock()
        self._lock_path = lock_path
        self._grace_s = grace_s
        self._jobs: dict[str, Job] = {}
        self._current: Job | None = None
        self.closing = False

    @property
    def lock_path(self) -> Path:
        return self._lock_path or actions.lock_path_from(os.environ)

    def busy(self) -> bool:
        with self._lock:
            return self._current is not None and not self._current.finished

    def require_idle(self) -> None:
        """Busy (423) while a job runs, the server is closing or another holder has the machine lock."""
        if self.closing:
            raise busy(CLOSING_TEXT)
        if self.busy():
            raise busy(actions.BUSY_TEXT)
        with actions.machine_lock(self.lock_path) as held:
            if not held:
                raise busy(actions.BUSY_TEXT)

    def start(
        self, kind: str, work: Work, *, windows: int | None = None, step_namer: StepNamer | None = None
    ) -> Job:
        with self._lock:
            if self.closing:
                raise busy(CLOSING_TEXT)
            if self._current is not None and not self._current.finished:
                raise busy(actions.BUSY_TEXT)
            with actions.machine_lock(self.lock_path) as held:
                if not held:
                    raise busy(actions.BUSY_TEXT)
            job = Job(
                job_id=secrets.token_hex(8),
                kind=kind,
                windows=windows,
                foreign=frozenset(session_children()),
            )
            self._jobs[job.job_id] = job
            self._current = job
            self._trim()
        threading.Thread(
            target=self._run, args=(job, work), name=f"pfb-job-{job.job_id}", daemon=True
        ).start()
        if step_namer is not None:
            threading.Thread(target=self._watch, args=(job, step_namer), daemon=True).start()
        return job

    def _trim(self) -> None:
        finished = [j for j in self._jobs.values() if j.finished]
        for old in finished[: max(0, len(self._jobs) - KEPT_JOBS)]:
            self._jobs.pop(old.job_id, None)

    def _run(self, job: Job, work: Work) -> None:
        try:
            outcome = work(job)
        except JobCancelled:
            outcome = JobOutcome(
                STATE_CANCELLED, None, error=_error("Cancelled", "cancelled before the next step")
            )
        except JobStopped as exc:
            outcome = JobOutcome(STATE_FAILED, None, error=_error(exc.code, exc.reason))
        except ApiError as exc:
            outcome = JobOutcome(STATE_FAILED, None, error=_error(exc.code, exc.reason))
        except Exception as exc:  # noqa: BLE001 - the job fails with the reason; the server keeps running
            outcome = JobOutcome(STATE_FAILED, None, error=_error(type(exc).__name__, str(exc)))
        if job.cancel_requested and outcome.state != STATE_DONE:
            outcome = JobOutcome(
                STATE_CANCELLED,
                outcome.result,
                outcome.steps,
                outcome.run_ids,
                outcome.error or _error("Cancelled", "the job was cancelled"),
            )
        job.finish(outcome)

    def _watch(self, job: Job, namer: StepNamer) -> None:
        """Step names of a job whose children have no on_step (a check): from each child's arguments."""
        last: str | None = None
        while not job.finished:
            for pid in job.own_children():
                name = namer(child_args(pid))
                if name is not None and name != last:
                    job.progress(name)
                    last = name
            job.done_event.wait(WATCH_POLL_S)

    def get(self, job_id: str) -> Job:
        with self._lock:
            job = self._jobs.get(job_id)
        if job is None:
            raise not_found("UnknownJob", f"no job {job_id!r} in this server")
        return job

    def current(self) -> Job | None:
        with self._lock:
            return self._current

    def cancel(self, job_id: str, wait_s: float = CANCEL_WAIT_S) -> Job:
        """Ask the job to stop: its running child and any later child get SIGTERM then SIGKILL; on_step raises
        before the next trial. Waits up to wait_s for the job to end, then returns it as it is."""
        job = self.get(job_id)
        if job.finished:
            return job
        with self._lock:
            already = job.cancel_requested
            job.cancel_requested = True
        if not already:
            threading.Thread(target=self._reap, args=(job,), name=f"pfb-cancel-{job_id}", daemon=True).start()
        job.done_event.wait(wait_s)
        return job

    def _reap(self, job: Job) -> None:
        handled: set[int] = set()
        while not job.finished:
            for pid in job.own_children():
                if pid not in handled:
                    handled.add(pid)
                    threading.Thread(target=stop_group, args=(pid, self._grace_s), daemon=True).start()
            job.done_event.wait(REAP_POLL_S)

    def shutdown(self, wait_s: float | None = None) -> None:
        """Refuse new jobs, cancel the running one and wait for it (up to the TERM grace and a margin)."""
        self.closing = True
        job = self.current()
        if job is None or job.finished:
            return
        self.cancel(job.job_id, wait_s=0)
        job.done_event.wait(wait_s if wait_s is not None else self._grace_s + 10.0)


def _error(code: str, reason: str) -> dict[str, str]:
    return {"code": code, "reason": reason}


def timed_out(messages: Sequence[str]) -> bool:
    return any(TIMEOUT_MARK in m for m in messages)
