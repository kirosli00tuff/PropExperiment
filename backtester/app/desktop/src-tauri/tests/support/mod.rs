//! Shared helpers of the integration tests: fake `uv` launchers around tests/support/fake_api.py, a
//! recording fake window, and polling.
#![allow(dead_code)]

use pfb_desktop::child::{group_alive, LaunchSpec};
use pfb_desktop::lifecycle::{Status, Ui};
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::sync::Mutex;
use std::thread;
use std::time::{Duration, Instant};
use url::Url;

pub fn fake_api() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/support/fake_api.py")
}

/// How the fake launcher starts the fake API.
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Shape {
    /// exec python3 (the launcher becomes the API: no middle process)
    Exec,
    /// like uv: stays as the parent, forwards SIGTERM and SIGHUP to the API child, exits with its code
    UvLike,
}

/// A fake `uv` script in `dir` (its arguments are ignored).
pub fn fake_uv(dir: &Path, name: &str, shape: Shape, mode: &str, busy: bool) -> PathBuf {
    let api = fake_api();
    let env = format!(
        "FAKE_API_MODE={mode} FAKE_API_BUSY={}",
        if busy { "1" } else { "0" }
    );
    let body = match shape {
        Shape::Exec => format!("#!/bin/sh\n{env} exec python3 '{}'\n", api.display()),
        Shape::UvLike => format!(
            "#!/bin/sh\nexec 3<&0\n{env} python3 '{}' <&3 3<&- &\nexec 3<&-\nchild=$!\ntrap 'kill -TERM $child' TERM\ntrap 'kill -HUP $child' HUP\n\
             wait $child\nstatus=$?\nwhile kill -0 $child 2>/dev/null; do wait $child; status=$?; done\nexit $status\n",
            api.display()
        ),
    };
    let path = dir.join(name);
    fs::write(&path, body).unwrap();
    fs::set_permissions(&path, fs::Permissions::from_mode(0o755)).unwrap();
    path
}

pub fn spec_for(program: &Path, cwd: &Path) -> LaunchSpec {
    LaunchSpec {
        program: program.to_path_buf(),
        args: vec!["run".into()],
        cwd: cwd.to_path_buf(),
        env_remove: vec![],
        env_set: vec![],
    }
}

/// Poll `cond` every 50 ms until it holds or `limit` passes.
pub fn wait_until(limit: Duration, mut cond: impl FnMut() -> bool) -> bool {
    let deadline = Instant::now() + limit;
    loop {
        if cond() {
            return true;
        }
        if Instant::now() >= deadline {
            return false;
        }
        thread::sleep(Duration::from_millis(50));
    }
}

pub fn group_gone_within(pgid: i32, limit: Duration) -> bool {
    wait_until(limit, || !group_alive(pgid))
}

/// A window that records what the controller asked of it.
#[derive(Default)]
pub struct FakeUi {
    pub statuses: Mutex<Vec<Status>>,
    pub api_urls: Mutex<Vec<Url>>,
    pub shell_shown: AtomicUsize,
    pub exits: AtomicUsize,
    pub confirms: AtomicUsize,
    pub confirm_answer: AtomicBool,
    pub on_api: AtomicBool,
}

impl FakeUi {
    pub fn last_status(&self) -> Option<Status> {
        self.statuses.lock().unwrap().last().cloned()
    }
    pub fn last_api_url(&self) -> Option<Url> {
        self.api_urls.lock().unwrap().last().cloned()
    }
    pub fn exits(&self) -> usize {
        self.exits.load(Ordering::SeqCst)
    }
}

impl Ui for FakeUi {
    fn emit_status(&self, status: &Status) {
        self.statuses.lock().unwrap().push(status.clone());
    }
    fn show_api(&self, url: &Url) {
        self.api_urls.lock().unwrap().push(url.clone());
        self.on_api.store(true, Ordering::SeqCst);
    }
    fn show_shell(&self) {
        self.shell_shown.fetch_add(1, Ordering::SeqCst);
        self.on_api.store(false, Ordering::SeqCst);
    }
    fn on_api_page(&self) -> bool {
        self.on_api.load(Ordering::SeqCst)
    }
    fn confirm_quit(&self, _text: &str) -> bool {
        self.confirms.fetch_add(1, Ordering::SeqCst);
        self.confirm_answer.load(Ordering::SeqCst)
    }
    fn exit(&self) {
        self.exits.fetch_add(1, Ordering::SeqCst);
    }
}
