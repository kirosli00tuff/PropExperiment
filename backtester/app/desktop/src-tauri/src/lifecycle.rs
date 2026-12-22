//! The shell's life cycle, free of Tauri so it can be tested with a fake window.
//!
//! Phases: setup (first run or a bad saved repository) -> starting (child spawned, waiting for its hello)
//! -> running (the window shows the API's page) -> error (the child failed or died unasked) or stopping (quit).
//! The page sees four phases: setup, starting (also while running), error and stopping (a quit waits for
//! the child; the window leaves the API page for the shell page, which says so).
//!
//! Close: if a run is in progress (health busy), or the child is alive but its health answer is unknown,
//! the user confirms first; then stop the child and exit.
//! Quit from the page, SIGTERM, SIGINT and SIGHUP: stop and exit with no dialog. The child exiting on its
//! own with code 0 while the window shows the API page followed the web app's own Quit (POST /shutdown):
//! the app closes. Any other unasked exit shows the error page with the child's last output lines.

use crate::child::{api_spec, ExitInfo, Running, Spawner, HELLO_TIMEOUT, STOP_GRACE};
use crate::health::{self, Health};
use crate::hello::Hello;
use crate::nav;
use crate::repo::{self, RepoCheck};
use crate::settings::{self, Settings};
use crate::token;
use crate::uvpath;
use serde::Serialize;
use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, AtomicU32, Ordering};
use std::sync::{Arc, Mutex, MutexGuard, Weak};
use std::thread;
use std::time::Duration;
use url::Url;

pub const BUSY_TEXT: &str =
    "A run is in progress. Quitting stops it; a begun trial still counts, as a crash. Quit?";
pub const STATUS_EVENT: &str = "pfb-status";

/// What the controller asks of the window (Tauri in the app, a recorder in tests).
pub trait Ui: Send + Sync + 'static {
    fn emit_status(&self, status: &Status);
    fn show_api(&self, url: &Url);
    fn show_shell(&self);
    fn on_api_page(&self) -> bool;
    fn confirm_quit(&self, text: &str) -> bool;
    fn exit(&self);
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct Status {
    pub phase: &'static str,
    pub message: String,
    pub tail: Vec<String>,
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct Setup {
    pub repo_path: Option<String>,
    pub default_path: String,
    pub first_run: bool,
    pub check: RepoCheck,
}

#[derive(Clone, Debug)]
pub struct Config {
    pub settings_dir: PathBuf,
    pub home: Option<String>,
    pub path_var: Option<String>,
    pub in_appimage: bool,
    pub hello_timeout: Duration,
    pub stop_grace: Duration,
}

impl Config {
    pub fn from_env() -> Result<Config, String> {
        let var = |name: &str| std::env::var(name).ok().filter(|v| !v.is_empty());
        let home = var("HOME");
        Ok(Config {
            settings_dir: settings::config_dir(var("XDG_CONFIG_HOME").as_deref(), home.as_deref())?,
            home,
            path_var: var("PATH"),
            in_appimage: var("APPIMAGE").is_some() || var("APPDIR").is_some(),
            hello_timeout: HELLO_TIMEOUT,
            stop_grace: STOP_GRACE,
        })
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Phase {
    Setup,
    Starting,
    Running(u16),
    Error,
    Stopping,
}

impl Phase {
    fn wire(self) -> &'static str {
        match self {
            Phase::Setup => "setup",
            Phase::Error => "error",
            Phase::Stopping => "stopping",
            Phase::Starting | Phase::Running(_) => "starting",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum AfterExit {
    CloseApp,
    ShowError,
}

/// A child that exits by itself: code 0 while the API page is shown is the web app's Quit (close the app);
/// anything else is a failure (error page).
pub fn after_unasked_exit(info: ExitInfo, on_api_page: bool) -> AfterExit {
    if info.code == Some(0) && on_api_page {
        AfterExit::CloseApp
    } else {
        AfterExit::ShowError
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum CloseStep {
    StopAndExit,
    AskFirst,
}

/// Window close: ask when the API says a run is in progress, and also when its answer is unknown (slow,
/// refused, garbled) while the child is alive: a run might be in progress. No child, or idle: no question.
pub fn on_close(health: Option<&Health>, child_alive: bool) -> CloseStep {
    match health {
        Some(Health::Busy) => CloseStep::AskFirst,
        Some(Health::Unknown(_)) if child_alive => CloseStep::AskFirst,
        _ => CloseStep::StopAndExit,
    }
}

/// A hello is only good if the child has not exited by the time it is acted on (uv dying alone right
/// after python's hello would otherwise show an API page with nothing behind it).
pub fn checked_hello(
    hello: Result<Hello, String>,
    exited: Option<ExitInfo>,
) -> Result<Hello, String> {
    match (hello, exited) {
        (Ok(_), Some(info)) => Err(format!(
            "The backend stopped right after it reported ready ({}).",
            info.describe()
        )),
        (hello, _) => hello,
    }
}

pub const STOPPING_TEXT: &str = "Stopping the backend...";

struct Inner {
    phase: Phase,
    message: String,
    tail: Vec<String>,
    running: Option<Arc<Running>>,
    token: Option<String>,
    generation: u64,
}

pub struct Controller {
    cfg: Config,
    ui: Arc<dyn Ui>,
    api_port: Arc<AtomicU32>,
    quitting: AtomicBool,
    closing: AtomicBool,
    inner: Mutex<Inner>,
    me: Weak<Controller>,
}

impl Controller {
    pub fn new(cfg: Config, ui: Arc<dyn Ui>, api_port: Arc<AtomicU32>) -> Arc<Controller> {
        Arc::new_cyclic(|me| Controller {
            cfg,
            ui,
            api_port,
            quitting: AtomicBool::new(false),
            closing: AtomicBool::new(false),
            inner: Mutex::new(Inner {
                phase: Phase::Setup,
                message: String::new(),
                tail: Vec::new(),
                running: None,
                token: None,
                generation: 0,
            }),
            me: me.clone(),
        })
    }

    fn lock(&self) -> MutexGuard<'_, Inner> {
        self.inner.lock().unwrap_or_else(|p| p.into_inner())
    }

    pub fn phase(&self) -> Phase {
        self.lock().phase
    }

    pub fn is_quitting(&self) -> bool {
        self.quitting.load(Ordering::SeqCst)
    }

    /// The port the navigation guard lets through (None while no child is running).
    pub fn api_port(&self) -> Option<u16> {
        u16::try_from(self.api_port.load(Ordering::SeqCst))
            .ok()
            .filter(|p| *p > 0)
    }

    pub fn status(&self) -> Status {
        let inner = self.lock();
        Status {
            phase: inner.phase.wire(),
            message: inner.message.clone(),
            tail: inner.tail.clone(),
        }
    }

    fn set_and_emit(&self, phase: Phase, message: String, tail: Vec<String>) {
        let status = {
            let mut inner = self.lock();
            inner.phase = phase;
            inner.message = message;
            inner.tail = tail;
            Status {
                phase: phase.wire(),
                message: inner.message.clone(),
                tail: inner.tail.clone(),
            }
        };
        self.ui.emit_status(&status);
    }

    pub fn check(&self, path: &str) -> RepoCheck {
        repo::check(path, self.cfg.home.as_deref())
    }

    pub fn setup_info(&self) -> Setup {
        let loaded = settings::load(&self.cfg.settings_dir);
        let first_run = matches!(loaded, Ok(None));
        let repo_path = loaded.ok().flatten().and_then(|s| s.repo_path);
        let default_path = repo::default_path(self.cfg.home.as_deref());
        let check = self.check(repo_path.as_deref().unwrap_or(&default_path));
        Setup {
            repo_path,
            default_path,
            first_run,
            check,
        }
    }

    /// At launch: no settings file -> setup page; a saved repository -> start it at once.
    pub fn boot(&self) {
        match settings::load(&self.cfg.settings_dir) {
            Ok(Some(Settings {
                repo_path: Some(path),
                ..
            })) => {
                if let Err(problem) = self.start(&path) {
                    self.set_and_emit(
                        Phase::Error,
                        format!("The saved repository cannot start: {problem}"),
                        Vec::new(),
                    );
                }
            }
            Ok(_) => self.set_and_emit(
                Phase::Setup,
                "Choose the folder of the pfb repository.".into(),
                Vec::new(),
            ),
            Err(problem) => self.set_and_emit(Phase::Error, problem, Vec::new()),
        }
    }

    /// Validate, save the settings, spawn the child; the hello is awaited on a thread.
    pub fn start(&self, input: &str) -> Result<(), String> {
        let mut inner = self.lock();
        // Checked under the lock: quit() sets the flag before it takes the lock, so either this start
        // sees the flag, or quit() finds the child this start puts in place and stops it.
        if self.is_quitting() {
            return Err("The app is quitting.".into());
        }
        if inner.running.is_some() {
            return Err("The backend is already starting or running.".into());
        }
        let repo = repo::expand(input, self.cfg.home.as_deref())?;
        if let RepoCheck {
            valid: false,
            problem,
        } = repo::check_path(&repo)
        {
            return Err(problem.unwrap_or_else(|| "This folder is not usable.".into()));
        }
        let repo_text = repo.to_string_lossy().into_owned();
        let saved = settings::load(&self.cfg.settings_dir)
            .ok()
            .flatten()
            .unwrap_or_default();
        let wanted = saved.with_repo(&repo_text);
        if wanted != saved {
            settings::save(&self.cfg.settings_dir, &wanted)?;
        }
        let uv = uvpath::resolve(
            wanted.uv_path.as_deref(),
            self.cfg.path_var.as_deref(),
            self.cfg.home.as_deref(),
        )?;
        let token = token::new_token()?;
        inner.generation += 1;
        let generation = inner.generation;
        let me = self.me.clone();
        let on_exit = Box::new(move |info: ExitInfo, asked: bool| {
            if let Some(c) = me.upgrade() {
                c.on_exit(generation, info, asked);
            }
        });
        let spec = api_spec(&uv, &repo, self.cfg.in_appimage);
        let running = Running::launch(Spawner::global(), spec, &token, on_exit)?;
        inner.running = Some(running.clone());
        inner.token = Some(token);
        inner.phase = Phase::Starting;
        inner.message = format!("Starting the backend in {repo_text}.");
        inner.tail = Vec::new();
        let status = Status {
            phase: inner.phase.wire(),
            message: inner.message.clone(),
            tail: Vec::new(),
        };
        drop(inner);
        self.ui.emit_status(&status);
        let me = self.me.clone();
        let timeout = self.cfg.hello_timeout;
        thread::spawn(move || {
            let hello = running.wait_hello(timeout);
            if let Some(c) = me.upgrade() {
                c.on_hello(generation, hello);
            }
        });
        Ok(())
    }

    fn on_hello(&self, generation: u64, hello: Result<Hello, String>) {
        let mut inner = self.lock();
        if inner.generation != generation || inner.phase != Phase::Starting {
            return;
        }
        // Read under the lock: an exit marked after this is seen by on_exit once the phase is Running.
        let exited = inner.running.as_ref().and_then(|r| r.exit_info());
        match checked_hello(hello, exited) {
            Ok(hello) => {
                let token = inner.token.clone().unwrap_or_default();
                inner.phase = Phase::Running(hello.port);
                inner.message = format!("The backend is running on 127.0.0.1:{}.", hello.port);
                self.api_port.store(u32::from(hello.port), Ordering::SeqCst);
                drop(inner);
                eprintln!(
                    "pfb-desktop: api ready 127.0.0.1:{} pid {}",
                    hello.port, hello.pid
                );
                self.ui.show_api(&nav::api_url(hello.port, &token));
            }
            Err(problem) => {
                // The child stays in the controller until its stop returns, so a quit meanwhile finds it
                // and waits for it (with the SIGKILL fallback) instead of exiting past it.
                let running = inner.running.clone();
                inner.token = None;
                drop(inner);
                let tail = match &running {
                    Some(r) => {
                        let outcome = r.stop(self.cfg.stop_grace);
                        eprintln!("pfb-desktop: api stopped {} (no hello)", outcome.describe());
                        r.tail()
                    }
                    None => Vec::new(),
                };
                {
                    let mut inner = self.lock();
                    let same = match (&inner.running, &running) {
                        (Some(a), Some(b)) => Arc::ptr_eq(a, b),
                        _ => false,
                    };
                    if same {
                        inner.running = None;
                    }
                }
                if !self.is_quitting() {
                    self.set_and_emit(Phase::Error, problem, tail);
                }
            }
        }
    }

    fn on_exit(&self, generation: u64, info: ExitInfo, asked: bool) {
        if asked || self.is_quitting() {
            return;
        }
        let running = {
            let mut inner = self.lock();
            if inner.generation != generation || !matches!(inner.phase, Phase::Running(_)) {
                return; // while starting, the hello wait reports the failure
            }
            inner.token = None;
            inner.running.take()
        };
        self.api_port.store(0, Ordering::SeqCst);
        let tail = running.map(|r| r.tail()).unwrap_or_default();
        match after_unasked_exit(info, self.ui.on_api_page()) {
            AfterExit::CloseApp => {
                self.quitting.store(true, Ordering::SeqCst);
                eprintln!(
                    "pfb-desktop: api stopped by the web app's Quit ({})",
                    info.describe()
                );
                self.ui.exit();
            }
            AfterExit::ShowError => {
                eprintln!("pfb-desktop: api exited unexpectedly ({})", info.describe());
                self.set_and_emit(
                    Phase::Error,
                    format!("The backend stopped unexpectedly ({}).", info.describe()),
                    tail,
                );
                self.ui.show_shell();
            }
        }
    }

    /// The window's close button (run on a thread: it may probe the API and show a dialog).
    pub fn close_requested(&self) {
        if self.is_quitting() || self.closing.swap(true, Ordering::SeqCst) {
            return;
        }
        let (probe, running) = {
            let inner = self.lock();
            let probe = match (inner.phase, inner.token.clone()) {
                (Phase::Running(port), Some(token)) => Some((port, token)),
                _ => None,
            };
            (probe, inner.running.clone())
        };
        let health = probe.map(|(port, token)| health::probe(port, &token));
        let alive = running.is_some_and(|r| r.exit_info().is_none());
        if on_close(health.as_ref(), alive) == CloseStep::AskFirst
            && !self.ui.confirm_quit(BUSY_TEXT)
        {
            self.closing.store(false, Ordering::SeqCst);
            return;
        }
        self.quit("window closed");
    }

    /// Stop the child (SIGTERM to uv, grace, SIGKILL group) and exit the app. Idempotent; blocks.
    /// While it waits the window shows the shell page saying "Stopping the backend..." (not a dead API page).
    pub fn quit(&self, why: &str) {
        if self.quitting.swap(true, Ordering::SeqCst) {
            return;
        }
        let (running, status) = {
            let mut inner = self.lock();
            inner.phase = Phase::Stopping;
            inner.message = STOPPING_TEXT.into();
            inner.tail = Vec::new();
            inner.token = None;
            let status = Status {
                phase: inner.phase.wire(),
                message: inner.message.clone(),
                tail: Vec::new(),
            };
            (inner.running.take(), status)
        };
        // The port first: the navigation guard lets the shell page in only while no API port is set.
        self.api_port.store(0, Ordering::SeqCst);
        if running.is_some() {
            self.ui.emit_status(&status);
            if self.ui.on_api_page() {
                self.ui.show_shell();
            }
        }
        match running {
            Some(r) => {
                let outcome = r.stop(self.cfg.stop_grace);
                eprintln!("pfb-desktop: api stopped {} ({why})", outcome.describe());
            }
            None => eprintln!("pfb-desktop: api stopped (none was running; {why})"),
        }
        self.api_port.store(0, Ordering::SeqCst);
        self.ui.exit();
    }

    /// Last resort when the event loop ends with a child still held (quit() takes it, so normally none is):
    /// the same bounded stop as quit (one SIGTERM, grace, SIGKILL of the group). It does not signal and
    /// return at once: the process would then end with the child still alive, and PR_SET_PDEATHSIG would
    /// send uv a second SIGTERM that uv forwards to python.
    pub fn abandon(&self) {
        let running = self.lock().running.take();
        if let Some(r) = running {
            let outcome = r.stop(self.cfg.stop_grace);
            eprintln!("pfb-desktop: api stopped {} (at exit)", outcome.describe());
        }
        self.api_port.store(0, Ordering::SeqCst);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn unasked_exit_closes_only_after_the_web_apps_quit() {
        let zero = ExitInfo {
            code: Some(0),
            signal: None,
        };
        let one = ExitInfo {
            code: Some(1),
            signal: None,
        };
        let killed = ExitInfo {
            code: None,
            signal: Some(9),
        };
        assert_eq!(after_unasked_exit(zero, true), AfterExit::CloseApp);
        assert_eq!(after_unasked_exit(zero, false), AfterExit::ShowError);
        assert_eq!(after_unasked_exit(one, true), AfterExit::ShowError);
        assert_eq!(after_unasked_exit(killed, true), AfterExit::ShowError);
    }

    #[test]
    fn close_asks_when_busy_or_unknown_with_a_live_child() {
        assert_eq!(on_close(Some(&Health::Busy), true), CloseStep::AskFirst);
        assert_eq!(on_close(Some(&Health::Idle), true), CloseStep::StopAndExit);
        let unknown = Health::Unknown("timeout".into());
        assert_eq!(on_close(Some(&unknown), true), CloseStep::AskFirst);
        assert_eq!(on_close(Some(&unknown), false), CloseStep::StopAndExit);
        assert_eq!(on_close(None, true), CloseStep::StopAndExit);
        assert_eq!(on_close(None, false), CloseStep::StopAndExit);
    }

    #[test]
    fn a_hello_from_a_child_that_already_exited_is_a_failure() {
        let hello = Hello { port: 4242, pid: 7 };
        assert_eq!(checked_hello(Ok(hello), None), Ok(hello));
        let gone = ExitInfo {
            code: None,
            signal: Some(9),
        };
        let err = checked_hello(Ok(hello), Some(gone)).unwrap_err();
        assert!(err.contains("right after it reported ready"), "{err}");
        assert!(err.contains("signal 9"), "{err}");
        assert_eq!(
            checked_hello(Err("no hello".into()), Some(gone)),
            Err("no hello".into())
        );
    }

    #[test]
    fn page_phases() {
        assert_eq!(Phase::Setup.wire(), "setup");
        assert_eq!(Phase::Starting.wire(), "starting");
        assert_eq!(Phase::Running(1).wire(), "starting");
        assert_eq!(Phase::Stopping.wire(), "stopping");
        assert_eq!(Phase::Error.wire(), "error");
    }
}
