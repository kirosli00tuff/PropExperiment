"""Endpoints that save, spawn or count.

Every child runs through pfb.dash.actions (check, dry_run, run_trials, run_cli): its memory cap, timeout,
machine lock and child bootstrap, unchanged. The run path is preview (N unchanged; writes only the
hypothesis file and runs the dry run), commit (the one git write), confirm (counts: one job of run_trials).
Nothing counts before confirm, and confirm refuses a stale N, a confirm text other than the preview's, an
unconfirmed code change, an uncommitted pair of files, a window that is no longer open, and files whose bytes
are not the ones the preview showed (HypothesisChanged).

Which N: `pfb hypothesis register` and `pfb run --kind trial` always append to this repository's
ledger (pfb.dash.actions, the comment before TRIAL_TIMEOUT_S), whatever DashConfig says, so the preview's n,
the confirm's guard and the trial job's guard read that ledger (ApiState.run_n_fn in tests), never a
PFB_DASH_LEDGER override. The trial job rechecks it before the register step and before each trial child:
live N must be the preview's N plus the trials this job already began, else the job stops (NChanged)
before the child starts.
"""

from __future__ import annotations

import hashlib
import secrets
import threading
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from pfb import app as pfb_app
from pfb.api.common import check_window, ok, require_root, state_of, view_of
from pfb.api.context import ApiState, Preview, service
from pfb.api.errors import (
    HTTP_BAD_REQUEST,
    HTTP_TOO_LARGE,
    ApiError,
    bad_request,
    busy,
    conflict,
    from_refused,
    not_found,
)
from pfb.api.jobs import (
    STATE_CANCELLED,
    STATE_DONE,
    STATE_FAILED,
    STATE_TIMEOUT,
    Job,
    JobCancelled,
    JobOutcome,
    JobStopped,
    timed_out,
)
from pfb.api.models import CheckIn, CommitIn, ConfirmIn, EngineCheckIn, PreviewIn, StrategyIn
from pfb.dash import actions, hypgen

router = APIRouter()
JOB_CHECK, JOB_TRIAL, JOB_ENGINE_CHECK = "check", "trial", "engine_check"
STEP_ENGINE_CHECK = "engine check"
ENGINE_CHECKS_REL = "config/engine_checks.toml"
STAMP_PREFIX = 19  # YYYY-MM-DDTHH:MM:SS


# ------------------------------------------------------------------------------- helpers ----
def _n(state: ApiState) -> int:
    with service(state):
        try:
            return int(pfb_app.trial_count()["n"])
        except pfb_app.Refused as exc:
            raise from_refused(exc.code, exc.reason) from exc


def _run_n(state: ApiState) -> int:
    """N of the ledger registration and trials append to: this repository's, never an override."""
    if state.run_n_fn is not None:
        return int(state.run_n_fn())
    try:
        return int(pfb_app.trial_count()["n"])
    except pfb_app.Refused as exc:
        raise from_refused(exc.code, exc.reason) from exc


def _sha256_of(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _pin_error(state: ApiState, made: Preview) -> str | None:
    """Why the files on disk are not the bytes the preview showed, else None."""
    root = state.config.repo_root
    for rel, want in ((made.upload_rel, made.sha256), (made.hyp_rel, made.hyp_sha256)):
        got = _sha256_of(root / rel)
        if not want or got != want:
            shown = "missing" if got is None else f"sha256 {got[:8]}"
            return f"{rel} is {shown}, not the bytes the preview showed: preview again"
    return None


def _require_pinned(state: ApiState, made: Preview) -> None:
    reason = _pin_error(state, made)
    if reason is not None:
        raise conflict("HypothesisChanged", reason)


def _retire(state: ApiState, dropped: list[Preview], keep_rel: str) -> None:
    """The hypothesis file of a replaced preview is removed when nothing else holds it: never
    committed (HEAD lacks it), still the bytes that preview wrote, and not the new preview's file."""
    from pfb.registry.errors import GitError
    from pfb.registry.gitstate import head_blob

    root = state.config.repo_root
    for old in dropped:
        path = root / old.hyp_rel
        if old.hyp_rel == keep_rel or not old.hyp_sha256 or _sha256_of(path) != old.hyp_sha256:
            continue
        try:
            at_head = head_blob(root, old.hyp_rel)
        except GitError:
            continue
        if at_head is None:
            path.unlink(missing_ok=True)


def _upload(state: ApiState, sha256: str) -> tuple[actions.Upload, bytes]:
    rel = f"{actions.UPLOADS_REL}/{sha256}.py"
    path = state.config.repo_root / rel
    if not path.is_file():
        raise not_found("UnknownUpload", f"no upload {sha256[:8]}: POST /strategies first")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise conflict("UploadChanged", f"{rel} does not hash to its name")
    return actions.Upload(rel_path=rel, sha256=sha256), data


def _n_changed(n_before: int, n_after: int) -> dict[str, str]:
    return {
        "code": "NChanged",
        "reason": f"N moved from {n_before} to {n_after} during a step that adds nothing",
    }


# ---------------------------------------------------------------------- strategy, check ----
@router.post("/strategies")
def save_strategy(request: Request, body: StrategyIn) -> JSONResponse:
    state = state_of(request)
    size = len(body.text.encode("utf-8"))
    if size > actions.MAX_UPLOAD_BYTES:
        raise ApiError(
            HTTP_TOO_LARGE,
            "UploadTooLarge",
            f"the file is {size} bytes; the limit is {actions.MAX_UPLOAD_BYTES}",
        )
    try:
        upload = actions.save_upload(body.text, state.config.repo_root)
    except actions.UploadRefused as exc:
        raise bad_request(str(exc)) from exc
    return ok({"rel_path": upload.rel_path, "sha256": upload.sha256, "spec": actions.read_spec(body.text)})


def _synthetic_run_id(item: actions.CheckItem) -> str | None:
    if not item.ok or "run " not in item.message:
        return None
    return item.message.split("run ", 1)[1].split(",", 1)[0]


def _check_step(args: list[str]) -> str | None:
    if not args:
        return None
    return {"check": actions.CHECK_LINT, "run": actions.CHECK_SYNTHETIC}.get(args[0])


def _check_work(state: ApiState, upload: actions.Upload, data: bytes) -> Any:
    def work(job: Job) -> JobOutcome:
        n_before = _n(state)
        checked = actions.check_strategy(upload, data, config=state.config, lock_path=state.slot.lock_path)
        n_after = _n(state)
        items = [asdict(item) for item in checked.checks]
        run_id = _synthetic_run_id(checked.checks[-1]) if checked.checks else None
        payload = {
            "items": items,
            "passed": checked.passed,
            "spec": checked.spec,
            "n_before": n_before,
            "n_after": n_after,
            "synthetic_run_id": run_id,
        }
        run_ids = [run_id] if run_id else []
        if n_after != n_before:
            return JobOutcome(STATE_FAILED, payload, items, run_ids, _n_changed(n_before, n_after))
        if checked.passed:
            return JobOutcome(STATE_DONE, payload, items, run_ids)
        final = STATE_TIMEOUT if timed_out([i["message"] for i in items]) else STATE_FAILED
        return JobOutcome(final, payload, items, run_ids)

    return work


@router.post("/check")
def start_check(request: Request, body: CheckIn) -> JSONResponse:
    state = state_of(request)
    upload, data = _upload(state, body.sha256)
    job = state.slot.start(JOB_CHECK, _check_work(state, upload, data), step_namer=_check_step)
    return ok({"job_id": job.job_id})


# ------------------------------------------------------------------------------- preview ----
def _windows(state: ApiState, root: str, body: PreviewIn) -> list[dict[str, str]]:
    picked = sorted({(w.first, w.last) for w in body.windows})
    for first, last in picked:
        check_window(state, root, first, last)
    return [{"first": f.isoformat(), "last": la.isoformat()} for f, la in picked]


def _form(body: PreviewIn, sha256: str, source: hypgen.PowerSource) -> hypgen.HypForm:
    missing = hypgen.missing_fields(
        body.statement, body.target_edge_cents, body.event_costs, body.event_stance
    )
    if missing:
        raise ApiError(HTTP_BAD_REQUEST, "MissingFields", f"to fill in: {', '.join(missing)}")
    return hypgen.HypForm(
        hypothesis_id=hypgen.hypothesis_id(sha256, datetime.now(UTC)),
        statement=body.statement,
        target_edge_cents=body.target_edge_cents,
        event_costs=body.event_costs,
        event_stance=body.event_stance,
        full_grid=body.full_grid,
        power=source,
    )


def _built(
    state: ApiState,
    strategy: actions.StrategyState,
    windows: list[dict[str, str]],
    plans: list[str],
    form: hypgen.HypForm,
) -> tuple[str, actions.SavedHypothesis]:
    try:
        text = hypgen.build(strategy, windows, plans, form)
    except hypgen.HypGenError as exc:
        raise bad_request(str(exc)) from exc
    shape = hypgen.shape_error(text, form.hypothesis_id)
    if shape is not None:
        raise bad_request(shape)
    try:
        return text, actions.save_hypothesis(text, form.hypothesis_id, state.config.repo_root)
    except actions.HypothesisRefused as exc:
        raise conflict("HypothesisRefused", str(exc)) from exc


def _dry_json(dry: actions.DryRun, ready: bool) -> dict[str, Any]:
    if dry.message == actions.BUSY_TEXT:
        raise busy(actions.BUSY_TEXT)
    from pfb.dash.view_run import NOT_COMMITTED_CODE

    refusals = [
        {"code": r.code, "reason": r.reason, "expected": r.code == NOT_COMMITTED_CODE and not ready}
        for r in dry.refusals
    ]
    return {"ok": dry.ok, "message": dry.message, "refusals": refusals}


def _commit_json(git: actions.CommitState, command: str, message: str) -> dict[str, Any]:
    return {
        "committed": [[rel, ok_] for rel, ok_ in git.committed],
        "dirty": list(git.dirty),
        "ready": git.ready,
        "error": git.error or None,
        "text": git.text(),
        "command": command,
        "message": message,
    }


def _commit_message(preview: Preview) -> str:
    from pfb.dash.view_run import COMMIT_MESSAGE, SHA8

    return actions.commit_message(
        COMMIT_MESSAGE.format(hyp_id=preview.hypothesis_id, sha8=preview.sha256[:SHA8])
    )


def _check_plans(state: ApiState, plans: list[str]) -> list[str]:
    from pfb.dash.view_run import plan_choices

    choices = set(plan_choices(state.config.repo_root))
    unknown = [p for p in plans if p not in choices]
    if unknown:
        raise bad_request(f"plans {unknown} have no file under config/firms/")
    return list(dict.fromkeys(plans))


@router.post("/runs/preview")
def preview(request: Request, body: PreviewIn) -> JSONResponse:
    """Build, save and dry-run the hypothesis (N unchanged); nothing counts until /runs/confirm."""
    from pfb.dash.view_run import code_change_note, confirm_text, synthetic_source

    state = state_of(request)
    state.slot.require_idle()
    upload, data = _upload(state, body.sha256)
    spec = actions.read_spec(data)
    if spec is None or not isinstance(spec.get("root"), str):
        raise bad_request("the upload has no literal SPEC with a root")
    root = require_root(str(spec["root"]))
    windows = _windows(state, root, body)
    plans = _check_plans(state, body.plans)
    view = view_of(state)
    source = synthetic_source(view, body.sha256)
    if source is None:
        from pfb.dash.view_run import NO_SOURCE

        raise conflict("NoPowerSource", NO_SOURCE)
    form = _form(body, body.sha256, source)
    strategy = actions.StrategyState(upload.rel_path, upload.sha256, spec, (), True)
    text, saved = _built(state, strategy, windows, plans, form)
    k = len(hypgen.windows_of(windows))
    budget = hypgen.budget_of(hypgen.grid_of(spec, body.full_grid), k)
    n = _run_n(state)
    power = hypgen.power_preview(form, windows, n + budget)
    note = code_change_note(state.config, form.hypothesis_id)
    made = Preview(
        secrets.token_hex(8),
        body.sha256,
        upload.rel_path,
        form.hypothesis_id,
        saved.rel_path,
        root,
        tuple(hypgen.windows_of(windows)),
        n,
        confirm_text(n, k),
        note,
        saved.sha256,
    )
    _retire(state, state.add_preview(made), saved.rel_path)
    dry = actions.dry_run(
        state.config.repo_root / saved.rel_path, config=state.config, lock_path=state.slot.lock_path
    )
    git = actions.commit_state(state.config.repo_root, (upload.rel_path, saved.rel_path))
    message = _commit_message(made)
    return ok(
        {
            "preview_id": made.preview_id,
            "hypothesis_id": made.hypothesis_id,
            "rel_path": saved.rel_path,
            "text": text,
            "budget": budget,
            "trials": k,
            "n": n,
            "n_after": n + k,
            "confirm_text": made.confirm_text,
            "power": [asdict(p) for p in power],
            "dry_run": _dry_json(dry, git.ready),
            "commit": _commit_json(
                git, actions.commit_command((upload.rel_path, saved.rel_path), message), message
            ),
            "code_change": note,
            "power_source_run_id": source.run_id,
            "windows": windows,
            "plans": plans,
        }
    )


def _preview_of(state: ApiState, preview_id: str) -> Preview:
    found = state.preview(preview_id)
    if found is None:
        raise not_found("UnknownPreview", f"no preview {preview_id!r} in this server")
    return found


@router.post("/runs/commit")
def commit(request: Request, body: CommitIn) -> JSONResponse:
    """The one git write: the upload and its hypothesis, nothing else; then the dry run again."""
    state = state_of(request)
    if not body.confirm:
        raise bad_request("the commit needs confirm: true")
    made = _preview_of(state, body.preview_id)
    state.slot.require_idle()
    _require_pinned(state, made)
    message = _commit_message(made)
    done = actions.commit_files(state.config.repo_root, made.upload_rel, made.hyp_rel, message)
    if not done.ok:
        raise conflict("CommitRefused", done.message)
    git = actions.commit_state(state.config.repo_root, (made.upload_rel, made.hyp_rel))
    dry = actions.dry_run(
        state.config.repo_root / made.hyp_rel, config=state.config, lock_path=state.slot.lock_path
    )
    command = actions.commit_command((made.upload_rel, made.hyp_rel), message)
    return ok(
        {
            "ok": True,
            "message": done.message,
            "commit": done.commit,
            "commit_state": _commit_json(git, command, message),
            "dry_run": _dry_json(dry, git.ready),
        }
    )


def _begun_since(state: ApiState, hypothesis_id: str, since_utc: str) -> list[str]:
    """Trial run ids of the hypothesis begun at or after since_utc (seconds), oldest first."""
    view = view_of(state)
    found = [
        (str(b.get("time_utc", "")), run_id)
        for run_id, b in view.begun.items()
        if b.get("kind") == JOB_TRIAL
        and b.get("hypothesis_id") == hypothesis_id
        and str(b.get("time_utc", ""))[:STAMP_PREFIX] >= since_utc[:STAMP_PREFIX]
    ]
    return [run_id for _, run_id in sorted(found)]


def _is_trial_step(name: str) -> bool:
    return name.startswith(f"{actions.STEP_TRIAL}, window ")


def _guarded_step(state: ApiState, made: Preview, job: Job) -> Any:
    """The job's on_step with the two guards: before the register step and before each trial child, the
    files are still the previewed bytes and live N is the preview's N plus the trials this job began; else
    JobStopped, so the child is not started. A cancel still raises JobCancelled first."""
    begun = [0]

    def on_step(name: str) -> None:
        job.check_cancel()
        if name == actions.STEP_REGISTER or _is_trial_step(name):
            pinned = _pin_error(state, made)
            if pinned is not None:
                raise JobStopped("HypothesisChanged", pinned)
            live, want = _run_n(state), made.n + begun[0]
            if live != want:
                raise JobStopped(
                    "NChanged", f"N is {live}, expected {want} before {name!r}: nothing more was started"
                )
        job.on_step(name)
        if _is_trial_step(name):
            begun[0] += 1

    return on_step


def _rows_before_stop(job: Job, run_ids: list[str]) -> list[dict[str, Any]]:
    """The step rows of a job stopped between steps. Each step started so far had finished ok (an
    on_step only follows an ok step), so each is ok; a trial row carries its run id by begin order."""
    trial_ids = iter(run_ids)
    rows = []
    for name in job.step_names():
        run_id = next(trial_ids, None) if _is_trial_step(name) else None
        message = "finished before the stop" + (f"; run {run_id}" if run_id else "")
        rows.append({"name": name, "ok": True, "message": message, "run_id": run_id})
    return rows


def _trial_work(state: ApiState, made: Preview, registered: bool, allow_code_change: bool) -> Any:
    k = len(made.windows)

    def work(job: Job) -> JobOutcome:
        since = (datetime.now(UTC) - timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        n_before = _run_n(state)
        stopped: dict[str, str] | None = None
        cancelled = False
        steps: tuple[actions.StepResult, ...] = ()
        try:
            steps = actions.run_trials(
                made.upload_rel,
                made.hyp_rel,
                list(range(1, k + 1)),
                config=state.config,
                registered=registered,
                on_step=_guarded_step(state, made, job),
                lock_path=state.slot.lock_path,
                allow_code_change=allow_code_change,
            )
        except JobCancelled:
            cancelled = True
        except JobStopped as exc:
            stopped = {"code": exc.code, "reason": exc.reason}
        run_ids = _begun_since(state, made.hypothesis_id, since)
        between = cancelled or stopped is not None
        rows = _rows_before_stop(job, run_ids) if between else [asdict(s) for s in steps]
        n_after = _run_n(state)
        payload = {
            "hypothesis_id": made.hypothesis_id,
            "trials": k,
            "steps": rows,
            "run_ids": run_ids,
            "n_before": n_before,
            "n_after": n_after,
        }
        if cancelled:
            error = {"code": "Cancelled", "reason": "cancelled before the next step; begun trials count"}
            return JobOutcome(STATE_CANCELLED, payload, rows, run_ids, error)
        if stopped is not None:
            return JobOutcome(STATE_FAILED, payload, rows, run_ids, stopped)
        if steps and all(s.ok for s in steps):
            return JobOutcome(STATE_DONE, payload, rows, run_ids)
        final = STATE_TIMEOUT if timed_out([s.message for s in steps]) else STATE_FAILED
        return JobOutcome(final, payload, rows, run_ids)

    return work


@router.post("/runs/confirm")
def confirm(request: Request, body: ConfirmIn) -> JSONResponse:
    """Counts: one job that registers (unless registered) and runs one trial per window (N + 1 each)."""
    from pfb.dash.view_run import code_change_note, is_registered

    state = state_of(request)
    made = _preview_of(state, body.preview_id)
    live = _run_n(state)
    if live != body.n_expected or live != made.n:
        raise conflict(
            "NChanged",
            f"N is {live}, the preview showed {made.n} and the request expects "
            f"{body.n_expected}: preview again",
        )
    if body.confirm_text != made.confirm_text:
        raise conflict("ConfirmMismatch", f"the confirm text must be exactly {made.confirm_text!r}")
    for first, last in made.windows:
        check_window(state, made.root, first, last)
    note = code_change_note(state.config, made.hypothesis_id)
    if (note is not None or made.code_change is not None) and not body.allow_code_change:
        raise conflict("CodeChangeNotConfirmed", note or made.code_change or "")
    _require_pinned(state, made)
    git = actions.commit_state(state.config.repo_root, (made.upload_rel, made.hyp_rel))
    if not git.ready:
        raise conflict("NotCommitted", git.text())
    registered = is_registered(state.config, made.hypothesis_id)
    work = _trial_work(state, made, registered, allow_code_change=note is not None)
    job = state.slot.start(JOB_TRIAL, work, windows=len(made.windows))
    return ok({"job_id": job.job_id})


# --------------------------------------------------------------------- A4 engine check ----
def _engine_entry(state: ApiState, check_id: str) -> Any:
    from pfb.registry.errors import RegistryError
    from pfb.registry.inputs import load_engine_checks

    try:
        checks = load_engine_checks(state.config.repo_root / ENGINE_CHECKS_REL)
    except RegistryError as exc:
        raise conflict(type(exc).__name__, str(exc)) from exc
    entry = checks.entries.get(check_id) if checks is not None else None
    if entry is None:
        raise conflict("UnknownCheck", f"{check_id!r} is not an id in {ENGINE_CHECKS_REL}")
    return entry


def _engine_work(state: ApiState, check_id: str, strategy: Path) -> Any:
    def work(job: Job) -> JobOutcome:
        n_before = _n(state)
        job.progress(STEP_ENGINE_CHECK)
        args = ["run", str(strategy), "--kind", "engine_check", "--check-id", check_id, "--json"]
        done = actions.run_cli(
            args,
            config=state.config,
            timeout_s=actions.TRIAL_TIMEOUT_S,
            mem_bytes=actions.TRIAL_MEM_BYTES,
            lock_path=state.slot.lock_path,
        )
        n_after = _n(state)
        out = done.json or {}
        passed = done.state == actions.STATE_DONE and done.returncode == 0 and out.get("status") == "ok"
        message = (
            f"status {out.get('status')}, run {out.get('run_id')}, N {out.get('n')} (+{out.get('n_added')})"
            if passed
            else actions._failure_text(done)
        )
        run_id = out.get("run_id") if isinstance(out.get("run_id"), str) else None
        step = {"name": STEP_ENGINE_CHECK, "ok": passed, "message": message, "run_id": run_id}
        payload = {
            "check_id": check_id,
            "ok": passed,
            "message": message,
            "result": done.json,
            "run_id": run_id,
            "n_before": n_before,
            "n_after": n_after,
        }
        run_ids = [run_id] if run_id else []
        if n_after != n_before:
            return JobOutcome(STATE_FAILED, payload, [step], run_ids, _n_changed(n_before, n_after))
        if done.state == actions.STATE_TIMEOUT:
            return JobOutcome(STATE_TIMEOUT, payload, [step], run_ids)
        return JobOutcome(STATE_DONE if passed else STATE_FAILED, payload, [step], run_ids)

    return work


@router.post("/engine-check")
def engine_check(request: Request, body: EngineCheckIn) -> JSONResponse:
    """An allowlisted engine check through run_cli with the trial caps; N + 0."""
    state = state_of(request)
    entry = _engine_entry(state, body.check_id)
    strategy = state.config.repo_root / str(entry.strategy)
    job = state.slot.start(JOB_ENGINE_CHECK, _engine_work(state, body.check_id, strategy))
    return ok({"job_id": job.job_id})


# --------------------------------------------------------------------------------- jobs ----
@router.get("/jobs/current")
def job_current(request: Request) -> JSONResponse:
    job = state_of(request).slot.current()
    return ok(job.to_json() if job is not None and not job.finished else {"job": None})


@router.get("/jobs/{job_id}")
def job_get(request: Request, job_id: str) -> JSONResponse:
    return ok(state_of(request).slot.get(job_id).to_json())


@router.post("/jobs/{job_id}/cancel")
def job_cancel(request: Request, job_id: str) -> JSONResponse:
    """Stop the job's child (SIGTERM, then SIGKILL) and every later one; a begun trial counts."""
    job = state_of(request).slot.cancel(job_id)
    return ok({"job_id": job.job_id, "state": job.state, "cancel_requested": job.cancel_requested})


@router.post("/shutdown")
def shutdown(request: Request) -> JSONResponse:
    """Refuse new jobs, cancel the running one, wait for its child to stop, then stop the server."""
    state = state_of(request)

    def stop() -> None:
        state.slot.shutdown()
        if state.on_shutdown is not None:
            state.on_shutdown()

    threading.Thread(target=stop, name="pfb-shutdown", daemon=True).start()
    return ok({"ok": True})
