//! A crash of the shell leaves no orphan API. This test binary re-runs itself as a helper (the
//! ignored test `orphan_helper`, enabled by PFB_ORPHAN_HELPER) that spawns a fake API with the app's own
//! spawn code and then sleeps; the test SIGKILLs the helper and checks that the child's whole process
//! group is gone within a few seconds. The fake API sets no death signal of its own, so only the shell's
//! PR_SET_PDEATHSIG (and, in the uv-like shape, the middle process forwarding SIGTERM) can stop it.

mod support;

use pfb_desktop::child::{group_alive, pid_alive, Running, Spawner};
use pfb_desktop::testdir::TestDir;
use pfb_desktop::token::new_token;
use std::io::{BufRead, BufReader};
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::time::Duration;
use support::{fake_uv, group_gone_within, spec_for, Shape};

const HELPER_ENV: &str = "PFB_ORPHAN_HELPER";

/// Runs only as the helper: spawn the fake API, print its pgid and pid, sleep until killed.
#[test]
#[ignore = "helper process of the orphan tests"]
fn orphan_helper() {
    let Ok(arg) = std::env::var(HELPER_ENV) else {
        return;
    };
    let (shape, program) = arg.split_once(':').expect("shape:program");
    let program = PathBuf::from(program);
    let dir = program.parent().unwrap().to_path_buf();
    let running = Running::launch(
        Spawner::global(),
        spec_for(&program, &dir),
        &new_token().unwrap(),
        Box::new(|_, _| {}),
    )
    .expect("launch");
    let hello = running.wait_hello(Duration::from_secs(20)).expect("hello");
    println!("HELPER {shape} pgid={} pid={}", running.pgid(), hello.pid);
    std::thread::sleep(Duration::from_secs(120));
}

fn run_helper_and_kill_it(shape: Shape, tag: &str) {
    let t = TestDir::new(&format!("orphan-{tag}"));
    let uv = fake_uv(t.path(), "uv", shape, "normal", false);
    let mut helper = Command::new(std::env::current_exe().unwrap())
        .args([
            "orphan_helper",
            "--exact",
            "--ignored",
            "--nocapture",
            "--test-threads=1",
        ])
        .env(HELPER_ENV, format!("{tag}:{}", uv.display()))
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    let mut lines = BufReader::new(helper.stdout.take().unwrap()).lines();
    let line = lines
        .by_ref()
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
    assert!(
        group_alive(pgid) && pid_alive(pid),
        "child running before the crash"
    );
    // SAFETY: SIGKILL to the helper we spawned (a crash of the shell).
    unsafe { libc::kill(helper.id() as i32, libc::SIGKILL) };
    helper.wait().unwrap();
    assert!(
        group_gone_within(pgid, Duration::from_secs(5)),
        "orphan left in group {pgid}"
    );
    assert!(!pid_alive(pid));
}

#[test]
fn shell_crash_leaves_no_orphan_direct_child() {
    run_helper_and_kill_it(Shape::Exec, "exec");
}

#[test]
fn shell_crash_leaves_no_orphan_under_a_uv_like_parent() {
    run_helper_and_kill_it(Shape::UvLike, "uvlike");
}
