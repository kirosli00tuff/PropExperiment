//! The real API child: `uv run --no-sync --project <this repo> python -P -m pfb.api --static` with
//! PFB_DASH_* pointed at an empty scratch folder (never the real ledger or runs). Reads the hello, GETs
//! /api/v1/health with the token (200) and without (401), stops the child and checks that no process of
//! its group (uv, python pfb.api) is left. A second test SIGKILLs a helper that started the real child (a
//! crash of the shell) and checks that python pfb.api goes away by itself.
//! Skipped, with a line saying so, when this checkout has no .venv, no built web app or no uv.

mod support;

use pfb_desktop::child::{
    api_spec, group_alive, pid_alive, LaunchSpec, Running, Spawner, StopOutcome,
};
use pfb_desktop::health;
use pfb_desktop::repo::check_path;
use pfb_desktop::testdir::TestDir;
use pfb_desktop::token::new_token;
use pfb_desktop::uvpath;
use std::fs;
use std::io::{BufRead, BufReader};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::Duration;
use support::group_gone_within;

const HELLO: Duration = Duration::from_secs(60);
const HELPER_ENV: &str = "PFB_REAL_ORPHAN_HELPER";

fn repo_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../..")
        .canonicalize()
        .unwrap()
}

/// The launch spec of the app, plus PFB_DASH_* into `scratch`; None (skip) when the repo cannot run it.
fn real_spec(scratch: &Path) -> Option<LaunchSpec> {
    let repo = repo_root();
    let check = check_path(&repo);
    if !check.valid {
        eprintln!(
            "SKIPPED: this checkout cannot run the API: {:?}",
            check.problem
        );
        return None;
    }
    let path_var = std::env::var("PATH").ok();
    let home = std::env::var("HOME").ok();
    let uv = match uvpath::resolve(None, path_var.as_deref(), home.as_deref()) {
        Ok(uv) => uv,
        Err(problem) => {
            eprintln!("SKIPPED: {problem}");
            return None;
        }
    };
    let mut spec = api_spec(&uv, &repo, false);
    for sub in ["repo", "ledger", "runs", "pe"] {
        fs::create_dir_all(scratch.join(sub)).unwrap();
    }
    let at = |p: &str| scratch.join(p).to_string_lossy().into_owned();
    spec.env_set = vec![
        ("PFB_DASH_REPO".into(), at("repo")),
        ("PFB_DASH_LEDGER".into(), at("ledger/registry.jsonl")),
        ("PFB_DASH_RUNS".into(), at("runs")),
        ("PFB_DASH_PE".into(), at("pe")),
    ];
    Some(spec)
}

fn cmdline(pid: u32) -> String {
    fs::read(format!("/proc/{pid}/cmdline"))
        .map(|b| String::from_utf8_lossy(&b).replace('\0', " "))
        .unwrap_or_default()
}

#[test]
fn real_api_hello_health_token_and_clean_stop() {
    let t = TestDir::new("real-child");
    let Some(spec) = real_spec(t.path()) else {
        return;
    };
    let token = new_token().unwrap();
    let running = Running::launch(Spawner::global(), spec, &token, Box::new(|_, _| {})).unwrap();
    let hello = running
        .wait_hello(HELLO)
        .unwrap_or_else(|e| panic!("{e}\n{}", running.tail().join("\n")));
    eprintln!(
        "uv pid (pgid) {} -> hello pid {} port {}",
        running.pgid(),
        hello.pid,
        hello.port
    );
    assert_ne!(
        hello.pid as i32,
        running.pgid(),
        "uv run keeps a uv parent (it does not exec python)"
    );
    assert!(
        cmdline(hello.pid).contains("pfb.api"),
        "{}",
        cmdline(hello.pid)
    );

    let ok = health::get(
        hello.port,
        health::HEALTH_PATH,
        Some(&token),
        health::TIMEOUT,
    )
    .unwrap();
    assert_eq!(ok.status, 200);
    let body: serde_json::Value = serde_json::from_slice(&ok.body).unwrap();
    assert_eq!(body["busy"], serde_json::Value::Bool(false));
    assert_eq!(body["pid"].as_u64(), Some(u64::from(hello.pid)));
    let wrong = "xxx".repeat(21) + "x";
    assert_eq!(
        health::get(hello.port, health::HEALTH_PATH, None, health::TIMEOUT)
            .unwrap()
            .status,
        401
    );
    assert_eq!(
        health::get(
            hello.port,
            health::HEALTH_PATH,
            Some(&wrong),
            health::TIMEOUT
        )
        .unwrap()
        .status,
        401
    );
    let page = health::get(hello.port, "/", None, health::TIMEOUT).unwrap();
    assert_eq!(page.status, 200, "--static serves the built web app");

    let outcome = running.stop(Duration::from_secs(45));
    eprintln!("stop: {}", outcome.describe());
    assert!(matches!(outcome, StopOutcome::Terminated(_)), "{outcome:?}");
    assert!(!pid_alive(hello.pid as i32), "python pfb.api still alive");
    assert!(
        !group_alive(running.pgid()),
        "a process of the group is still alive"
    );
    let tail = running.tail().join("\n");
    assert!(!tail.contains(&token), "the token leaked into the output");
    assert!(!tail.contains("Traceback"), "{tail}");
    assert!(
        t.path().join("ledger").read_dir().unwrap().next().is_none(),
        "nothing written to the ledger dir"
    );
}

#[test]
#[ignore = "helper process of the real orphan test"]
fn real_orphan_helper() {
    let Ok(scratch) = std::env::var(HELPER_ENV) else {
        return;
    };
    let spec = real_spec(Path::new(&scratch)).expect("spec");
    let running = Running::launch(
        Spawner::global(),
        spec,
        &new_token().unwrap(),
        Box::new(|_, _| {}),
    )
    .unwrap();
    let hello = running.wait_hello(HELLO).expect("hello");
    println!("HELPER pgid={} pid={}", running.pgid(), hello.pid);
    std::thread::sleep(Duration::from_secs(180));
}

#[test]
fn real_api_is_not_orphaned_by_a_shell_crash() {
    let t = TestDir::new("real-orphan");
    if real_spec(t.path()).is_none() {
        return;
    }
    let mut helper = Command::new(std::env::current_exe().unwrap())
        .args([
            "real_orphan_helper",
            "--exact",
            "--ignored",
            "--nocapture",
            "--test-threads=1",
        ])
        .env(HELPER_ENV, t.path())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    let line = BufReader::new(helper.stdout.take().unwrap())
        .lines()
        .map_while(Result::ok)
        .find(|l| l.contains("HELPER "))
        .expect("the helper's line");
    let field = |name: &str| -> i32 {
        line.split_whitespace()
            .find_map(|w| w.strip_prefix(&format!("{name}=")))
            .unwrap()
            .parse()
            .unwrap()
    };
    let (pgid, pid) = (field("pgid"), field("pid"));
    assert!(pid_alive(pid) && cmdline(pid as u32).contains("pfb.api"));
    // SAFETY: SIGKILL to the helper we spawned (a crash of the shell).
    unsafe { libc::kill(helper.id() as i32, libc::SIGKILL) };
    helper.wait().unwrap();
    assert!(
        group_gone_within(pgid, Duration::from_secs(15)),
        "orphan left in group {pgid}"
    );
    assert!(!pid_alive(pid), "python pfb.api survived the shell");
}
