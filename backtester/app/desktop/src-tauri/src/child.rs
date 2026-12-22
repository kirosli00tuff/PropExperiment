//! The API child: spawn, hello, output tail, exit watch and stop.
//!
//! What `uv run` does on Linux (uv 0.12.0, checked): it does NOT exec python; it stays as the
//! parent, python runs as its child in the same process group, and uv forwards SIGTERM (and SIGHUP) to python,
//! even when uv itself got the signal as a member of the group. So the hello's pid is python's, our direct
//! child is uv, and the process group (whose id is uv's pid) holds both.
//!
//! Spawn: every child is forked by one long-lived thread (PR_SET_PDEATHSIG fires when the forking THREAD
//! ends), in its own process group, with PDEATHSIG=SIGTERM set in pre_exec. If the shell dies, uv gets
//! SIGTERM and forwards it; if uv dies, pfb.api's own PDEATHSIG and parent watch stop python. The token is
//! written to stdin as one line and stdin is closed. stdout's first line must be the hello; later stdout
//! lines and all stderr lines go to a bounded in-memory tail.
//!
//! Stop: SIGTERM to the direct child only (uv, which forwards it to python ONCE; a
//! group SIGTERM would reach python twice, and pfb.api turns each into a KeyboardInterrupt that could cut
//! its job cancel short), wait until uv has exited and no live process is left in the group (up to the
//! grace, 60 s), then SIGKILL the whole group. However many stops run (quit racing a failed start, or the
//! last-resort stop at exit), the SIGTERM is sent once.

use crate::hello::{self, Hello};
use crate::tail::Tail;
use std::ffi::OsString;
use std::fs;
use std::io::{self, BufRead, BufReader, Read, Write};
use std::os::unix::process::{CommandExt, ExitStatusExt};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::{self, Receiver, RecvTimeoutError, Sender, SyncSender};
use std::sync::{Arc, Condvar, Mutex, OnceLock};
use std::thread;
use std::time::{Duration, Instant};

pub const HELLO_TIMEOUT: Duration = Duration::from_secs(60);
/// 60 s: the API's own worst case is about 45 s (5 s, then 30 s for a job child, then 10 s), plus a margin.
pub const STOP_GRACE: Duration = Duration::from_secs(60);
pub const KILL_WAIT: Duration = Duration::from_secs(10);
const POLL: Duration = Duration::from_millis(50);
const MAX_LINE_BYTES: u64 = 64 * 1024;
/// Variables that must not steer the child's python: never PYTHONHOME or PYTHONPATH (the child runs with
/// -P); inside an AppImage also not the loader variables its runtime may set for the shell's own libraries.
const ALWAYS_REMOVED: [&str; 2] = ["PYTHONHOME", "PYTHONPATH"];
const APPIMAGE_REMOVED: [&str; 2] = ["LD_LIBRARY_PATH", "LD_PRELOAD"];

/// What to run: program, arguments, working folder, and the changes to the inherited env (variables to drop,
/// then variables to set; the app sets none, tests point PFB_DASH_* at scratch folders).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct LaunchSpec {
    pub program: PathBuf,
    pub args: Vec<OsString>,
    pub cwd: PathBuf,
    pub env_remove: Vec<String>,
    pub env_set: Vec<(String, String)>,
}

/// uv's global flags: never reach the network and never download a Python (with --no-sync, a launch then
/// cannot resolve, download or rebuild anything; a broken .venv fails with uv's own message instead).
pub const UV_GLOBAL_FLAGS: [&str; 2] = ["--offline", "--no-python-downloads"];

/// `<uv> --offline --no-python-downloads run --no-sync --project <repo> python -P -m pfb.api --static`,
/// cwd <repo>.
pub fn api_spec(uv: &Path, repo: &Path, in_appimage: bool) -> LaunchSpec {
    let mut args: Vec<OsString> = UV_GLOBAL_FLAGS.iter().map(OsString::from).collect();
    args.extend(["run", "--no-sync", "--project"].map(OsString::from));
    args.push(repo.as_os_str().to_owned());
    args.extend(["python", "-P", "-m", "pfb.api", "--static"].map(OsString::from));
    let mut env_remove: Vec<String> = ALWAYS_REMOVED.iter().map(|s| s.to_string()).collect();
    if in_appimage {
        env_remove.extend(APPIMAGE_REMOVED.iter().map(|s| s.to_string()));
    }
    LaunchSpec {
        program: uv.to_path_buf(),
        args,
        cwd: repo.to_path_buf(),
        env_remove,
        env_set: Vec::new(),
    }
}

// ------------------------------------------------------------------------------------------ spawner ----

type Reply = SyncSender<io::Result<Child>>;

/// The one thread that forks children. It lives as long as the process, so PDEATHSIG fires only when
/// the shell itself ends.
pub struct Spawner {
    requests: Mutex<Sender<(LaunchSpec, Reply)>>,
}

impl Spawner {
    pub fn global() -> &'static Spawner {
        static SPAWNER: OnceLock<Spawner> = OnceLock::new();
        SPAWNER.get_or_init(Spawner::start)
    }

    fn start() -> Spawner {
        let (tx, rx) = mpsc::channel::<(LaunchSpec, Reply)>();
        thread::Builder::new()
            .name("pfb-spawner".into())
            .spawn(move || {
                for (spec, reply) in rx {
                    let _ = reply.send(spawn_here(&spec));
                }
            })
            .expect("start the spawner thread");
        Spawner {
            requests: Mutex::new(tx),
        }
    }

    pub fn spawn(&self, spec: LaunchSpec) -> io::Result<Child> {
        let (reply_tx, reply_rx) = mpsc::sync_channel(1);
        self.requests
            .lock()
            .unwrap_or_else(|p| p.into_inner())
            .send((spec, reply_tx))
            .map_err(|_| io::Error::other("the spawner thread is gone"))?;
        reply_rx
            .recv()
            .map_err(|_| io::Error::other("the spawner thread is gone"))?
    }
}

fn spawn_here(spec: &LaunchSpec) -> io::Result<Child> {
    let parent = std::process::id() as libc::pid_t;
    let mut cmd = Command::new(&spec.program);
    cmd.args(&spec.args)
        .current_dir(&spec.cwd)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .process_group(0);
    for name in &spec.env_remove {
        cmd.env_remove(name);
    }
    for (name, value) in &spec.env_set {
        cmd.env(name, value);
    }
    // SAFETY: only async-signal-safe calls (signal, prctl, getppid) run between fork and exec.
    unsafe {
        cmd.pre_exec(move || {
            for sig in [libc::SIGTERM, libc::SIGINT, libc::SIGHUP] {
                libc::signal(sig, libc::SIG_DFL);
            }
            if libc::prctl(
                libc::PR_SET_PDEATHSIG,
                libc::SIGTERM as libc::c_ulong,
                0,
                0,
                0,
            ) != 0
            {
                return Err(io::Error::last_os_error());
            }
            // The shell died between fork and prctl: the signal will never come, so do not start.
            if libc::getppid() != parent {
                return Err(io::Error::other("the shell exited while starting the API"));
            }
            Ok(())
        });
    }
    cmd.spawn()
}

// --------------------------------------------------------------------------------- process group ----

/// Whether any process that is not a zombie is still in the group (read from /proc).
pub fn group_alive(pgid: i32) -> bool {
    let Ok(entries) = fs::read_dir("/proc") else {
        // SAFETY: kill with signal 0 only checks for existence.
        return unsafe { libc::kill(-pgid, 0) } == 0;
    };
    entries
        .flatten()
        .filter_map(|e| e.file_name().to_str().and_then(|n| n.parse::<i32>().ok()))
        .any(|pid| matches!(proc_state(pid), Some((state, group)) if group == pgid && !matches!(state, 'Z' | 'X')))
}

/// Whether the process is alive and not a zombie.
pub fn pid_alive(pid: i32) -> bool {
    matches!(proc_state(pid), Some((state, _)) if !matches!(state, 'Z' | 'X'))
}

/// (state, process group) of a pid from /proc/<pid>/stat.
pub fn proc_state(pid: i32) -> Option<(char, i32)> {
    let stat = fs::read_to_string(format!("/proc/{pid}/stat")).ok()?;
    let rest = &stat[stat.rfind(')')? + 1..];
    let mut fields = rest.split_whitespace();
    let state = fields.next()?.chars().next()?;
    let _ppid = fields.next()?;
    let pgrp = fields.next()?.parse().ok()?;
    Some((state, pgrp))
}

fn signal_group(pgid: i32, sig: libc::c_int) {
    // SAFETY: a plain kill(2) to a negative pid (the group); errors (ESRCH) are fine.
    unsafe {
        libc::kill(-pgid, sig);
    }
}

// ----------------------------------------------------------------------------------------- running ----

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ExitInfo {
    pub code: Option<i32>,
    pub signal: Option<i32>,
}

impl ExitInfo {
    pub fn describe(&self) -> String {
        match (self.code, self.signal) {
            (Some(code), _) => format!("exit code {code}"),
            (None, Some(sig)) => format!("signal {sig}"),
            _ => "unknown status".into(),
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum StopOutcome {
    AlreadyGone,
    Terminated(Duration),
    Killed,
    Stuck,
}

impl StopOutcome {
    pub fn describe(&self) -> String {
        match self {
            StopOutcome::AlreadyGone => "(it had already exited)".into(),
            StopOutcome::Terminated(d) => format!("by sigterm in {:.1} s", d.as_secs_f64()),
            StopOutcome::Killed => "by sigkill after the grace".into(),
            StopOutcome::Stuck => {
                "NOT confirmed: a process of its group is still alive after sigkill".into()
            }
        }
    }
}

pub type OnExit = Box<dyn FnOnce(ExitInfo, bool) + Send + 'static>;

/// A started API child: its process group, output tail and exit state.
pub struct Running {
    pgid: i32,
    tail: Tail,
    exit: Arc<(Mutex<Option<ExitInfo>>, Condvar)>,
    stop_requested: Arc<AtomicBool>,
    /// Set by the first SIGTERM: a second stop (or a stop racing another) only waits and escalates.
    term_sent: AtomicBool,
    hello_rx: Mutex<Option<Receiver<String>>>,
    readers: Arc<(Mutex<u8>, Condvar)>,
    /// True until the direct child has exited (set false before it is reaped, so a kill under this lock
    /// never reaches a reused pid).
    child_alive: Arc<Mutex<bool>>,
}

const READERS: u8 = 2;
const READERS_WAIT: Duration = Duration::from_secs(1);

fn reader_done(readers: &(Mutex<u8>, Condvar)) {
    *readers.0.lock().unwrap_or_else(|p| p.into_inner()) += 1;
    readers.1.notify_all();
}

impl Running {
    /// Spawn through the spawner, write the token line and close stdin, start the readers and the watcher.
    /// `on_exit(info, asked)` runs on the watcher thread once the direct child (uv) has exited; `asked` is
    /// true when stop() was called first.
    pub fn launch(
        spawner: &Spawner,
        spec: LaunchSpec,
        token: &str,
        on_exit: OnExit,
    ) -> Result<Arc<Running>, String> {
        let mut child = spawner
            .spawn(spec.clone())
            .map_err(|err| format!("{} could not be started: {err}.", spec.program.display()))?;
        let pgid = child.id() as i32;
        if let Some(mut stdin) = child.stdin.take() {
            // A child that dies at once closes the pipe: its exit is reported by the watcher and the hello wait.
            let _ = stdin.write_all(format!("{token}\n").as_bytes());
        }
        let tail = Tail::new();
        let readers = Arc::new((Mutex::new(0u8), Condvar::new()));
        let (hello_tx, hello_rx) = mpsc::sync_channel::<String>(1);
        let (out, err) = (child.stdout.take(), child.stderr.take());
        {
            let (tail, readers) = (tail.clone(), readers.clone());
            thread::spawn(move || {
                if let Some(out) = out {
                    read_stdout(out, hello_tx, tail);
                }
                reader_done(&readers);
            });
        }
        {
            let (tail, readers) = (tail.clone(), readers.clone());
            thread::spawn(move || {
                if let Some(err) = err {
                    read_lines(BufReader::new(err), &tail);
                }
                reader_done(&readers);
            });
        }
        let running = Arc::new(Running {
            pgid,
            tail,
            exit: Arc::new((Mutex::new(None), Condvar::new())),
            stop_requested: Arc::new(AtomicBool::new(false)),
            term_sent: AtomicBool::new(false),
            hello_rx: Mutex::new(Some(hello_rx)),
            readers,
            child_alive: Arc::new(Mutex::new(true)),
        });
        let exit = running.exit.clone();
        let asked = running.stop_requested.clone();
        let child_alive = running.child_alive.clone();
        thread::Builder::new()
            .name("pfb-child-watch".into())
            .spawn(move || watch(child, child_alive, exit, asked, on_exit))
            .map_err(|err| format!("could not watch the API child: {err}"))?;
        Ok(running)
    }

    pub fn pgid(&self) -> i32 {
        self.pgid
    }

    /// The last output lines; once the child has exited, after its pipes are drained (at most 1 s).
    pub fn tail(&self) -> Vec<String> {
        if self.exit_info().is_some() {
            let (lock, cvar) = &*self.readers;
            let done = lock.lock().unwrap_or_else(|p| p.into_inner());
            let _ = cvar.wait_timeout_while(done, READERS_WAIT, |n| *n < READERS);
        }
        self.tail.snapshot()
    }

    /// One SIGTERM: to the direct child (uv, which forwards it once to python) while it has not
    /// exited; the pid is still ours then (the watcher marks the exit before it reaps, under this lock).
    /// Only when the direct child is already gone but its group is not, the group gets it (no forwarder is
    /// left to deliver a second copy). At most once per child.
    fn send_term(&self) {
        if self.term_sent.swap(true, Ordering::SeqCst) {
            return;
        }
        let alive = self.child_alive.lock().unwrap_or_else(|p| p.into_inner());
        if *alive {
            // SAFETY: kill(2) to our own unreaped child.
            unsafe {
                libc::kill(self.pgid, libc::SIGTERM);
            }
        } else if group_alive(self.pgid) {
            signal_group(self.pgid, libc::SIGTERM);
        }
    }

    pub fn exit_info(&self) -> Option<ExitInfo> {
        *self.exit.0.lock().unwrap_or_else(|p| p.into_inner())
    }

    pub fn stop_requested(&self) -> bool {
        self.stop_requested.load(Ordering::SeqCst)
    }

    /// Wait for the hello (once). It must parse and its pid must be in this child's process group.
    pub fn wait_hello(&self, timeout: Duration) -> Result<Hello, String> {
        let rx = self
            .hello_rx
            .lock()
            .unwrap_or_else(|p| p.into_inner())
            .take()
            .ok_or("the hello was already read")?;
        let line = match rx.recv_timeout(timeout) {
            Ok(line) => line,
            Err(RecvTimeoutError::Timeout) => {
                return Err(format!(
                    "The backend did not report ready within {} s.",
                    timeout.as_secs()
                ))
            }
            Err(RecvTimeoutError::Disconnected) => {
                return Err("The backend stopped before it reported ready.".into())
            }
        };
        let hello = hello::parse(&line)
            .map_err(|err| format!("The backend did not start properly: {err}."))?;
        // SAFETY: getpgid only reads the group of a pid.
        let group = unsafe { libc::getpgid(hello.pid as libc::pid_t) };
        if group != self.pgid {
            return Err(
                "The backend's hello names a process outside the one this app started.".into(),
            );
        }
        Ok(hello)
    }

    /// SIGTERM the direct child only (uv forwards it once), wait up to `grace` for it to exit and
    /// the group to empty, then SIGKILL the whole group.
    pub fn stop(&self, grace: Duration) -> StopOutcome {
        self.stop_requested.store(true, Ordering::SeqCst);
        if self.finished() {
            return StopOutcome::AlreadyGone;
        }
        let started = Instant::now();
        self.send_term();
        if self.wait_finished(grace) {
            return StopOutcome::Terminated(started.elapsed());
        }
        signal_group(self.pgid, libc::SIGKILL);
        if self.wait_finished(KILL_WAIT) {
            StopOutcome::Killed
        } else {
            StopOutcome::Stuck
        }
    }

    fn finished(&self) -> bool {
        self.exit_info().is_some() && !group_alive(self.pgid)
    }

    fn wait_finished(&self, limit: Duration) -> bool {
        let deadline = Instant::now() + limit;
        let (lock, cvar) = &*self.exit;
        let mut exit = lock.lock().unwrap_or_else(|p| p.into_inner());
        while exit.is_none() {
            let now = Instant::now();
            if now >= deadline {
                return false;
            }
            exit = cvar
                .wait_timeout(exit, deadline - now)
                .unwrap_or_else(|p| p.into_inner())
                .0;
        }
        drop(exit);
        while group_alive(self.pgid) {
            if Instant::now() >= deadline {
                return false;
            }
            thread::sleep(POLL);
        }
        true
    }
}

fn watch(
    mut child: Child,
    child_alive: Arc<Mutex<bool>>,
    exit: Arc<(Mutex<Option<ExitInfo>>, Condvar)>,
    asked: Arc<AtomicBool>,
    on_exit: OnExit,
) {
    wait_exited_unreaped(child.id());
    *child_alive.lock().unwrap_or_else(|p| p.into_inner()) = false;
    let info = match child.wait() {
        Ok(status) => ExitInfo {
            code: status.code(),
            signal: status.signal(),
        },
        Err(_) => ExitInfo {
            code: None,
            signal: None,
        },
    };
    {
        let (lock, cvar) = &*exit;
        *lock.lock().unwrap_or_else(|p| p.into_inner()) = Some(info);
        cvar.notify_all();
    }
    on_exit(info, asked.load(Ordering::SeqCst));
}

/// Block until the child has exited, leaving it unreaped (waitid with WNOWAIT), so its pid stays ours.
fn wait_exited_unreaped(pid: u32) {
    loop {
        // SAFETY: waitid on our own child with WNOWAIT; the siginfo is zeroed and only written by the kernel.
        let rc = unsafe {
            let mut info: libc::siginfo_t = std::mem::zeroed();
            libc::waitid(
                libc::P_PID,
                pid as libc::id_t,
                &mut info,
                libc::WEXITED | libc::WNOWAIT,
            )
        };
        if rc == 0 || io::Error::last_os_error().raw_os_error() != Some(libc::EINTR) {
            return;
        }
    }
}

fn read_stdout(out: impl Read, hello_tx: SyncSender<String>, tail: Tail) {
    let mut reader = BufReader::new(out);
    if let Some(first) = read_line(&mut reader) {
        let _ = hello_tx.send(first);
    }
    drop(hello_tx);
    read_lines(reader, &tail);
}

fn read_lines(mut reader: impl BufRead, tail: &Tail) {
    while let Some(line) = read_line(&mut reader) {
        tail.push(&line);
    }
}

/// One line of at most MAX_LINE_BYTES (the rest of a longer line is read as further lines); None at EOF.
fn read_line(reader: &mut impl BufRead) -> Option<String> {
    let mut buf = Vec::new();
    match reader
        .by_ref()
        .take(MAX_LINE_BYTES)
        .read_until(b'\n', &mut buf)
    {
        Ok(0) | Err(_) => None,
        Ok(_) => Some(String::from_utf8_lossy(&buf).into_owned()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn api_spec_is_the_documented_command() {
        let spec = api_spec(Path::new("/u/uv"), Path::new("/r/pfb"), false);
        let args: Vec<_> = spec.args.iter().map(|a| a.to_str().unwrap()).collect();
        assert_eq!(
            args,
            [
                "--offline",
                "--no-python-downloads",
                "run",
                "--no-sync",
                "--project",
                "/r/pfb",
                "python",
                "-P",
                "-m",
                "pfb.api",
                "--static"
            ]
        );
        assert_eq!(spec.cwd, PathBuf::from("/r/pfb"));
        assert_eq!(spec.env_remove, ["PYTHONHOME", "PYTHONPATH"]);
        let in_image = api_spec(Path::new("/u/uv"), Path::new("/r"), true);
        assert!(in_image.env_remove.contains(&"LD_LIBRARY_PATH".to_string()));
    }

    #[test]
    fn read_line_bounds_and_splits() {
        let data = format!("{}\nshort\n", "a".repeat(70_000));
        let mut r = BufReader::new(data.as_bytes());
        assert_eq!(read_line(&mut r).unwrap().len(), MAX_LINE_BYTES as usize);
        assert_eq!(
            read_line(&mut r).unwrap().len(),
            70_000 - MAX_LINE_BYTES as usize + 1
        );
        assert_eq!(read_line(&mut r).unwrap(), "short\n");
        assert!(read_line(&mut r).is_none());
    }

    #[test]
    fn proc_state_of_self_and_of_nothing() {
        let me = std::process::id() as i32;
        let (state, _) = proc_state(me).unwrap();
        assert_ne!(state, 'Z');
        assert!(pid_alive(me));
        assert!(proc_state(i32::MAX).is_none());
        assert!(!group_alive(i32::MAX - 1));
    }

    #[test]
    fn exit_and_stop_descriptions() {
        assert_eq!(
            ExitInfo {
                code: Some(3),
                signal: None
            }
            .describe(),
            "exit code 3"
        );
        assert_eq!(
            ExitInfo {
                code: None,
                signal: Some(9)
            }
            .describe(),
            "signal 9"
        );
        assert!(StopOutcome::Terminated(Duration::from_millis(1500))
            .describe()
            .contains("1.5 s"));
        assert!(StopOutcome::Killed.describe().contains("sigkill"));
    }
}
