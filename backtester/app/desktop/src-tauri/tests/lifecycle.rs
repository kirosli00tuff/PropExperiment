//! Life cycle with a fake API child (tests/support/fake_api.py): spawn, hello, health, SIGTERM stop, the
//! SIGKILL fallback, a uv-like middle process, bad or missing hello, and the controller's start, close,
//! busy confirm, crash, web-app Quit and boot paths.

mod support;

use pfb_desktop::child::{group_alive, pid_alive, Running, Spawner, StopOutcome};
use pfb_desktop::health::{self, Health};
use pfb_desktop::lifecycle::{Config, Controller, Phase, STOPPING_TEXT};
use pfb_desktop::settings::{self, Settings};
use pfb_desktop::testdir::{fake_repo, TestDir};
use pfb_desktop::token::new_token;
use std::os::unix::fs::PermissionsExt;
use std::sync::atomic::{AtomicU32, Ordering};
use std::sync::Arc;
use std::time::Duration;
use support::{fake_uv, spec_for, wait_until, FakeUi, Shape};

const HELLO: Duration = Duration::from_secs(20);
const SHORT_GRACE: Duration = Duration::from_secs(2);

fn noop() -> pfb_desktop::child::OnExit {
    Box::new(|_, _| {})
}

#[test]
fn hello_health_and_sigterm_stop() {
    let t = TestDir::new("lc-normal");
    let uv = fake_uv(t.path(), "uv", Shape::Exec, "normal", false);
    let token = new_token().unwrap();
    let running =
        Running::launch(Spawner::global(), spec_for(&uv, t.path()), &token, noop()).unwrap();
    let hello = running.wait_hello(HELLO).unwrap();
    assert_eq!(
        hello.pid as i32,
        running.pgid(),
        "exec: the API is the direct child"
    );
    assert_eq!(health::probe(hello.port, &token), Health::Idle);
    let unauth = health::get(hello.port, health::HEALTH_PATH, None, health::TIMEOUT).unwrap();
    assert_eq!(unauth.status, 401);
    let outcome = running.stop(Duration::from_secs(45));
    assert!(matches!(outcome, StopOutcome::Terminated(_)), "{outcome:?}");
    assert!(!group_alive(running.pgid()));
    assert!(running.stop_requested());
    assert!(
        running.tail().iter().any(|l| l.contains("got signal 15")),
        "{:?}",
        running.tail()
    );
    assert!(running.tail().iter().all(|l| !l.contains(&token)));
}

#[test]
fn sigterm_ignored_falls_back_to_sigkill() {
    let t = TestDir::new("lc-ignore");
    let uv = fake_uv(t.path(), "uv", Shape::Exec, "ignore_term", false);
    let running = Running::launch(
        Spawner::global(),
        spec_for(&uv, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    running.wait_hello(HELLO).unwrap();
    let outcome = running.stop(SHORT_GRACE);
    assert_eq!(outcome, StopOutcome::Killed);
    assert!(!group_alive(running.pgid()));
    assert_eq!(running.exit_info().unwrap().signal, Some(9));
}

#[test]
fn uv_like_parent_and_its_child_both_stop() {
    let t = TestDir::new("lc-uvlike");
    let uv = fake_uv(t.path(), "uv", Shape::UvLike, "normal", false);
    let running = Running::launch(
        Spawner::global(),
        spec_for(&uv, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    let hello = running.wait_hello(HELLO).unwrap();
    assert_ne!(
        hello.pid as i32,
        running.pgid(),
        "the API is a grandchild, as under uv"
    );
    assert!(pid_alive(hello.pid as i32));
    let outcome = running.stop(Duration::from_secs(45));
    assert!(matches!(outcome, StopOutcome::Terminated(_)), "{outcome:?}");
    assert!(!pid_alive(hello.pid as i32));
    assert!(!group_alive(running.pgid()));
    assert_eq!(running.exit_info().unwrap().code, Some(0));
}

/// Under a uv-like parent that forwards SIGTERM, the API sees exactly ONE SIGTERM on stop (a group
/// signal would deliver two: ours and the forwarded copy). The fake waits 1 s after the first signal, so
/// a second copy would be counted.
#[test]
fn stop_delivers_exactly_one_sigterm_through_the_forwarding_parent() {
    let t = TestDir::new("lc-count");
    let uv = fake_uv(t.path(), "uv", Shape::UvLike, "count", false);
    let running = Running::launch(
        Spawner::global(),
        spec_for(&uv, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    let hello = running.wait_hello(HELLO).unwrap();
    assert_ne!(hello.pid as i32, running.pgid());
    let outcome = running.stop(Duration::from_secs(45));
    assert!(matches!(outcome, StopOutcome::Terminated(_)), "{outcome:?}");
    let tail = running.tail();
    let terms = tail.iter().filter(|l| l.contains("got signal 15")).count();
    assert_eq!(terms, 1, "{tail:?}");
    assert!(
        tail.iter().any(|l| l.contains("exiting after 1 signal(s)")),
        "{tail:?}"
    );
    assert_eq!(running.exit_info().unwrap().code, Some(0));
    assert!(!group_alive(running.pgid()));
}

/// The direct child (exec shape: the API itself) also gets exactly one SIGTERM.
#[test]
fn stop_delivers_exactly_one_sigterm_to_a_direct_child() {
    let t = TestDir::new("lc-count-exec");
    let uv = fake_uv(t.path(), "uv", Shape::Exec, "count", false);
    let running = Running::launch(
        Spawner::global(),
        spec_for(&uv, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    running.wait_hello(HELLO).unwrap();
    assert!(matches!(
        running.stop(Duration::from_secs(45)),
        StopOutcome::Terminated(_)
    ));
    let tail = running.tail();
    assert_eq!(
        tail.iter().filter(|l| l.contains("got signal 15")).count(),
        1,
        "{tail:?}"
    );
}

#[test]
fn uv_like_parent_ignoring_child_is_killed_with_its_group() {
    let t = TestDir::new("lc-uvlike-ignore");
    let uv = fake_uv(t.path(), "uv", Shape::UvLike, "ignore_term", false);
    let running = Running::launch(
        Spawner::global(),
        spec_for(&uv, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    let hello = running.wait_hello(HELLO).unwrap();
    assert_eq!(running.stop(SHORT_GRACE), StopOutcome::Killed);
    assert!(!pid_alive(hello.pid as i32));
    assert!(!group_alive(running.pgid()));
}

#[test]
fn bad_or_missing_hello_is_refused() {
    let t = TestDir::new("lc-badhello");
    let bad = fake_uv(t.path(), "uv-bad", Shape::Exec, "bad_hello", false);
    let r = Running::launch(
        Spawner::global(),
        spec_for(&bad, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    let err = r.wait_hello(HELLO).unwrap_err();
    assert!(err.contains("not its hello"), "{err}");
    r.stop(SHORT_GRACE);
    assert!(!group_alive(r.pgid()));

    let silent = fake_uv(t.path(), "uv-silent", Shape::Exec, "silent", false);
    let r = Running::launch(
        Spawner::global(),
        spec_for(&silent, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    let err = r.wait_hello(Duration::from_secs(2)).unwrap_err();
    assert!(err.contains("within 2 s"), "{err}");
    r.stop(SHORT_GRACE);

    let crash = fake_uv(t.path(), "uv-false", Shape::Exec, "normal", false);
    std::fs::write(&crash, "#!/bin/sh\necho 'early failure' >&2\nexit 4\n").unwrap();
    let r = Running::launch(
        Spawner::global(),
        spec_for(&crash, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    let err = r.wait_hello(HELLO).unwrap_err();
    assert!(err.contains("before it reported ready"), "{err}");
    assert!(wait_until(HELLO, || r.exit_info().is_some()));
    assert_eq!(r.tail(), vec!["early failure".to_string()]);
    assert_eq!(r.exit_info().unwrap().code, Some(4));
}

#[test]
fn a_missing_program_is_a_plain_error() {
    let t = TestDir::new("lc-missing");
    let err = Running::launch(
        Spawner::global(),
        spec_for(&t.path().join("nope"), t.path()),
        "x",
        noop(),
    )
    .err()
    .unwrap();
    assert!(err.contains("could not be started"), "{err}");
}

// ------------------------------------------------------------------------------------- controller ----

struct World {
    _dir: TestDir,
    repo: String,
    cfg_dir: std::path::PathBuf,
    ui: Arc<FakeUi>,
    controller: Arc<Controller>,
}

/// A fake repository, a settings file naming only the fake uv (so the first start writes repo_path), and a
/// controller with a 2 s stop grace.
fn world(name: &str, shape: Shape, mode: &str, busy: bool, with_repo: bool) -> World {
    let dir = TestDir::new(name);
    let repo = dir.path().join("repo");
    fake_repo(&repo);
    let uv = fake_uv(dir.path(), "uv", shape, mode, busy);
    let cfg_dir = dir.path().join("config").join("pfb-desktop");
    let repo_text = repo.to_string_lossy().into_owned();
    let saved = Settings {
        repo_path: with_repo.then(|| repo_text.clone()),
        uv_path: Some(uv.to_string_lossy().into_owned()),
    };
    settings::save(&cfg_dir, &saved).unwrap();
    let cfg = Config {
        settings_dir: cfg_dir.clone(),
        home: Some(dir.path().to_string_lossy().into_owned()),
        path_var: None,
        in_appimage: false,
        hello_timeout: HELLO,
        stop_grace: SHORT_GRACE,
    };
    let ui = Arc::new(FakeUi::default());
    let controller = Controller::new(cfg, ui.clone(), Arc::new(AtomicU32::new(0)));
    World {
        _dir: dir,
        repo: repo_text,
        cfg_dir,
        ui,
        controller,
    }
}

fn wait_running(w: &World) -> u16 {
    assert!(
        wait_until(HELLO, || matches!(w.controller.phase(), Phase::Running(_))),
        "{:?}",
        w.ui.last_status()
    );
    match w.controller.phase() {
        Phase::Running(port) => port,
        _ => unreachable!(),
    }
}

#[test]
fn controller_start_shows_api_then_close_stops_and_exits() {
    let w = world("ct-close", Shape::UvLike, "normal", false, false);
    w.controller.boot();
    assert_eq!(w.ui.last_status().unwrap().phase, "setup");
    assert!(w
        .controller
        .start("/definitely/not/here")
        .unwrap_err()
        .contains("does not exist"));
    w.controller.start(&w.repo).unwrap();
    assert!(w.controller.start(&w.repo).unwrap_err().contains("already"));
    let port = wait_running(&w);
    assert_eq!(w.controller.api_port(), Some(port));
    let url = w.ui.last_api_url().unwrap();
    assert_eq!(url.host_str(), Some("127.0.0.1"));
    assert_eq!(url.port(), Some(port));
    let token = url
        .fragment()
        .unwrap()
        .strip_prefix("token=")
        .unwrap()
        .to_string();
    assert_eq!(token.len(), 64);
    assert_eq!(health::probe(port, &token), Health::Idle);
    // settings now name the repository, file 0600, uv_path kept
    let saved = settings::load(&w.cfg_dir).unwrap().unwrap();
    assert_eq!(saved.repo_path.as_deref(), Some(w.repo.as_str()));
    assert!(saved.uv_path.is_some());
    let mode = std::fs::metadata(w.cfg_dir.join("settings.json"))
        .unwrap()
        .permissions()
        .mode()
        & 0o777;
    assert_eq!(mode, 0o600);
    // idle: the close button stops and exits with no dialog
    w.controller.close_requested();
    assert_eq!(w.ui.confirms.load(Ordering::SeqCst), 0);
    assert_eq!(w.ui.exits(), 1);
    assert_eq!(w.controller.api_port(), None);
    assert!(
        health::get(port, health::HEALTH_PATH, None, Duration::from_secs(1)).is_err(),
        "server gone"
    );
    assert!(w
        .controller
        .start(&w.repo)
        .unwrap_err()
        .contains("quitting"));
}

#[test]
fn controller_close_while_busy_asks_and_respects_the_answer() {
    let w = world("ct-busy", Shape::Exec, "normal", true, true);
    w.controller.boot(); // a saved repository starts at once
    let port = wait_running(&w);
    w.ui.confirm_answer.store(false, Ordering::SeqCst);
    w.controller.close_requested();
    assert_eq!(w.ui.confirms.load(Ordering::SeqCst), 1);
    assert_eq!(w.ui.exits(), 0, "Stay keeps the app");
    assert_eq!(w.controller.phase(), Phase::Running(port));
    w.ui.confirm_answer.store(true, Ordering::SeqCst);
    w.controller.close_requested();
    assert_eq!(w.ui.confirms.load(Ordering::SeqCst), 2);
    assert_eq!(w.ui.exits(), 1);
    assert_eq!(w.controller.phase(), Phase::Stopping);
}

#[test]
fn controller_unasked_crash_shows_the_error_page_with_the_tail() {
    let w = world("ct-crash", Shape::UvLike, "crash", false, true);
    w.controller.boot();
    wait_running(&w);
    assert!(wait_until(HELLO, || w.controller.phase() == Phase::Error));
    let status = w.controller.status();
    assert_eq!(status.phase, "error");
    assert!(status.message.contains("exit code 3"), "{}", status.message);
    assert!(
        status
            .tail
            .iter()
            .any(|l| l.contains("crashing on purpose")),
        "{:?}",
        status.tail
    );
    assert_eq!(w.ui.shell_shown.load(Ordering::SeqCst), 1);
    assert_eq!(w.ui.exits(), 0);
    assert_eq!(w.controller.api_port(), None);
    // Retry starts again with the saved path
    w.controller.start(&w.repo).unwrap();
    wait_running(&w);
    w.controller.quit("test");
    assert_eq!(w.ui.exits(), 1);
}

#[test]
fn controller_closes_after_the_web_apps_own_quit() {
    let w = world("ct-shutdown", Shape::UvLike, "shutdown", false, true);
    w.controller.boot();
    wait_running(&w);
    assert!(
        wait_until(HELLO, || w.ui.exits() == 1),
        "{:?}",
        w.controller.status()
    );
    assert!(w.controller.is_quitting());
    assert_eq!(w.ui.shell_shown.load(Ordering::SeqCst), 0);
}

#[test]
fn controller_quit_on_a_signal_kills_a_stubborn_child() {
    let w = world("ct-stubborn", Shape::Exec, "ignore_term", false, true);
    w.controller.boot();
    wait_running(&w);
    let started = std::time::Instant::now();
    w.controller.quit("signal 15");
    w.controller.quit("signal 15 again"); // idempotent
    assert!(started.elapsed() < Duration::from_secs(15));
    assert_eq!(w.ui.exits(), 1);
}

#[test]
fn controller_boot_with_a_bad_saved_repo_shows_the_problem() {
    let w = world("ct-badrepo", Shape::Exec, "normal", false, true);
    std::fs::remove_dir_all(std::path::Path::new(&w.repo).join(".venv")).unwrap();
    w.controller.boot();
    let status = w.ui.last_status().unwrap();
    assert_eq!(status.phase, "error");
    assert!(status.message.contains("uv sync"), "{}", status.message);
    let setup = w.controller.setup_info();
    assert!(!setup.first_run);
    assert_eq!(setup.repo_path.as_deref(), Some(w.repo.as_str()));
    assert!(!setup.check.valid);
}

#[test]
fn controller_hello_failure_is_an_error_with_no_child_left() {
    let w = world("ct-nohello", Shape::Exec, "bad_hello", false, true);
    w.controller.boot();
    assert!(wait_until(HELLO, || w.controller.phase() == Phase::Error));
    assert!(w
        .controller
        .status()
        .message
        .contains("did not start properly"));
    assert!(w.ui.last_api_url().is_none());
}

// ------------------------------------------------------------------------------------- fix round ----

/// Two stops racing (a quit during the stop after a failed hello, or the last-resort stop at exit) still
/// deliver exactly one SIGTERM through the forwarding parent.
#[test]
fn concurrent_stops_deliver_exactly_one_sigterm() {
    let t = TestDir::new("lc-count-twice");
    let uv = fake_uv(t.path(), "uv", Shape::UvLike, "count", false);
    let running = Running::launch(
        Spawner::global(),
        spec_for(&uv, t.path()),
        &new_token().unwrap(),
        noop(),
    )
    .unwrap();
    running.wait_hello(HELLO).unwrap();
    let other = running.clone();
    let second = std::thread::spawn(move || other.stop(Duration::from_secs(45)));
    let first = running.stop(Duration::from_secs(45));
    let second = second.join().unwrap();
    for outcome in [first, second] {
        assert!(
            matches!(
                outcome,
                StopOutcome::Terminated(_) | StopOutcome::AlreadyGone
            ),
            "{outcome:?}"
        );
    }
    let again = running.stop(Duration::from_secs(1));
    assert_eq!(again, StopOutcome::AlreadyGone);
    let tail = running.tail();
    let terms = tail.iter().filter(|l| l.contains("got signal 15")).count();
    assert_eq!(terms, 1, "{tail:?}");
    assert!(!group_alive(running.pgid()));
}

/// The last-resort stop at exit waits for the child (no signal left in flight for PDEATHSIG to
/// double) and does not exit the app itself.
#[test]
fn controller_abandon_stops_the_child_before_it_returns() {
    let w = world("ct-abandon", Shape::UvLike, "normal", false, true);
    w.controller.boot();
    let port = wait_running(&w);
    w.controller.abandon();
    assert!(
        health::get(port, health::HEALTH_PATH, None, Duration::from_secs(1)).is_err(),
        "server gone when abandon returns"
    );
    assert_eq!(w.controller.api_port(), None);
    assert_eq!(w.ui.exits(), 0);
    w.controller.abandon(); // nothing left: a no-op
}

/// While a quit waits for the child the window leaves the API page for the shell page, which says
/// "Stopping the backend..."; the port is cleared first so the navigation guard lets the shell page in.
#[test]
fn controller_quit_shows_the_stopping_page() {
    let w = world("ct-stopping", Shape::UvLike, "normal", false, true);
    w.controller.boot();
    wait_running(&w);
    assert!(w.ui.on_api.load(Ordering::SeqCst));
    w.controller.quit("window closed");
    let statuses = w.ui.statuses.lock().unwrap().clone();
    let stopping = statuses
        .iter()
        .find(|s| s.phase == "stopping")
        .expect("a stopping status");
    assert_eq!(stopping.message, STOPPING_TEXT);
    assert_eq!(w.ui.shell_shown.load(Ordering::SeqCst), 1);
    assert_eq!(w.controller.api_port(), None);
    assert_eq!(w.controller.status().phase, "stopping");
    assert_eq!(w.ui.exits(), 1);
}

/// The health answer is unknown (HTTP 500) while the child is alive: ask, as when busy.
#[test]
fn controller_close_with_an_unknown_health_answer_asks() {
    let w = world("ct-unknown", Shape::Exec, "health_broken", false, true);
    w.controller.boot();
    let port = wait_running(&w);
    w.ui.confirm_answer.store(false, Ordering::SeqCst);
    w.controller.close_requested();
    assert_eq!(w.ui.confirms.load(Ordering::SeqCst), 1);
    assert_eq!(w.ui.exits(), 0, "Stay keeps the app");
    assert_eq!(w.controller.phase(), Phase::Running(port));
    w.ui.confirm_answer.store(true, Ordering::SeqCst);
    w.controller.close_requested();
    assert_eq!(w.ui.exits(), 1);
}

fn processes_with_env(marker: &str) -> usize {
    let Ok(entries) = std::fs::read_dir("/proc") else {
        return 0;
    };
    entries
        .flatten()
        .filter(|e| {
            e.file_name()
                .to_str()
                .is_some_and(|n| n.parse::<u32>().is_ok())
        })
        .filter(|e| {
            std::fs::read(e.path().join("environ"))
                .map(|env| env.split(|b| *b == 0).any(|v| v == marker.as_bytes()))
                .unwrap_or(false)
        })
        .filter(|e| {
            std::fs::read_to_string(e.path().join("stat"))
                .ok()
                .and_then(|s| s.rfind(')').map(|i| s[i + 2..].starts_with('Z')))
                == Some(false)
        })
        .count()
}

/// After a failed hello the child stays in the controller until its stop returns, so a quit during
/// that stop waits for it (here: SIGTERM ignored, SIGKILL after the 2 s grace) and leaves no process.
#[test]
fn controller_quit_during_a_failed_start_waits_for_the_child() {
    let marker = "FAKE_API_MODE=bad_hello_stubborn";
    let w = world(
        "ct-nohello-stubborn",
        Shape::Exec,
        "bad_hello_stubborn",
        false,
        true,
    );
    w.controller.boot();
    assert!(wait_until(HELLO, || processes_with_env(marker) == 1));
    std::thread::sleep(Duration::from_millis(500)); // the hello has failed; its stop is waiting
    let started = std::time::Instant::now();
    w.controller.quit("window closed");
    assert!(
        started.elapsed() >= Duration::from_millis(500),
        "quit waited for the stubborn child ({:?})",
        started.elapsed()
    );
    assert_eq!(processes_with_env(marker), 0, "no process left");
    assert_eq!(w.ui.exits(), 1);
    assert!(w.ui.last_api_url().is_none());
}
