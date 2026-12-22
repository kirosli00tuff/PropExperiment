//! Tauri wiring: the five commands of the shell page, the main window with its navigation guard, the
//! close button, signals, single instance and the exit path. The logic lives in lifecycle.rs.

use crate::lifecycle::{Config, Controller, Setup, Status, Ui, STATUS_EVENT};
use crate::nav::{self, Decision};
use crate::repo::RepoCheck;
use signal_hook::consts::{SIGHUP, SIGINT, SIGTERM};
use signal_hook::iterator::Signals;
use std::sync::atomic::{AtomicU32, Ordering};
use std::sync::Arc;
use std::thread;
use tauri::webview::NewWindowResponse;
use tauri::{
    AppHandle, Emitter, Manager, RunEvent, State, Url, WebviewWindow, WebviewWindowBuilder,
    WindowEvent,
};
use tauri_plugin_dialog::{DialogExt, MessageDialogButtons, MessageDialogKind};

pub const MAIN: &str = "main";
const TITLE: &str = "PFB Backtester";

type Ctl<'a> = State<'a, Arc<Controller>>;

#[tauri::command]
fn get_setup(c: Ctl<'_>) -> Setup {
    c.setup_info()
}

#[tauri::command]
fn check_repo(path: String, c: Ctl<'_>) -> RepoCheck {
    c.check(&path)
}

#[tauri::command]
fn start(repo_path: String, c: Ctl<'_>) -> Result<(), String> {
    c.start(&repo_path)
}

#[tauri::command]
fn status(c: Ctl<'_>) -> Status {
    c.status()
}

#[tauri::command]
fn quit(c: Ctl<'_>) {
    let c = c.inner().clone();
    thread::spawn(move || c.quit("quit from the shell page"));
}

struct TauriUi {
    app: AppHandle,
}

impl TauriUi {
    fn window(&self) -> Option<WebviewWindow> {
        self.app.get_webview_window(MAIN)
    }

    fn navigate(&self, url: Url) {
        if let Some(w) = self.window() {
            if let Err(err) = w.navigate(url) {
                eprintln!("pfb-desktop: navigation failed: {err}");
            }
        }
    }
}

impl Ui for TauriUi {
    fn emit_status(&self, status: &Status) {
        let _ = self.app.emit_to(MAIN, STATUS_EVENT, status);
    }

    fn show_api(&self, url: &Url) {
        self.navigate(url.clone());
    }

    fn show_shell(&self) {
        self.navigate(nav::shell_url());
    }

    fn on_api_page(&self) -> bool {
        self.window()
            .and_then(|w| w.url().ok())
            .is_some_and(|u| u.scheme() == "http" && u.host_str() == Some(nav::LOOPBACK))
    }

    fn confirm_quit(&self, text: &str) -> bool {
        self.app
            .dialog()
            .message(text)
            .title(TITLE)
            .kind(MessageDialogKind::Warning)
            .buttons(MessageDialogButtons::OkCancelCustom(
                "Quit".into(),
                "Stay".into(),
            ))
            .blocking_show()
    }

    fn exit(&self) {
        self.app.exit(0);
    }
}

fn port_of(port: &AtomicU32) -> Option<u16> {
    u16::try_from(port.load(Ordering::SeqCst))
        .ok()
        .filter(|p| *p > 0)
}

/// The window "main" from tauri.conf.json (create: false there), with the navigation guard.
fn build_main_window(app: &AppHandle, api_port: Arc<AtomicU32>) -> tauri::Result<WebviewWindow> {
    let conf = app
        .config()
        .app
        .windows
        .iter()
        .find(|w| w.label == MAIN)
        .cloned()
        .ok_or_else(|| tauri::Error::WindowNotFound)?;
    let nav_port = api_port.clone();
    WebviewWindowBuilder::from_config(app, &conf)?
        .on_navigation(move |url| match nav::decide(url, port_of(&nav_port)) {
            Decision::Allow => true,
            Decision::OpenExternal => {
                nav::open_external(url);
                false
            }
            Decision::Deny => false,
        })
        .on_new_window(move |url, _features| {
            if nav::decide(&url, port_of(&api_port)) == Decision::OpenExternal {
                nav::open_external(&url);
            }
            NewWindowResponse::Deny
        })
        .build()
}

fn focus_main(app: &AppHandle) {
    if let Some(w) = app.get_webview_window(MAIN) {
        let _ = w.unminimize();
        let _ = w.show();
        let _ = w.set_focus();
    }
}

/// SIGTERM, SIGINT and SIGHUP: stop the child and exit, no dialog.
fn install_signals(c: Arc<Controller>) -> std::io::Result<()> {
    let mut signals = Signals::new([SIGTERM, SIGINT, SIGHUP])?;
    thread::Builder::new()
        .name("pfb-signals".into())
        .spawn(move || {
            if let Some(sig) = signals.forever().next() {
                c.quit(&format!("signal {sig}"));
            }
        })?;
    Ok(())
}

pub fn run() {
    let cfg = match Config::from_env() {
        Ok(cfg) => cfg,
        Err(problem) => {
            eprintln!("pfb-desktop: {problem}");
            std::process::exit(1);
        }
    };
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|app, _argv, _cwd| {
            focus_main(app)
        }))
        .plugin(tauri_plugin_dialog::init())
        .invoke_handler(tauri::generate_handler![
            get_setup, check_repo, start, status, quit
        ])
        .setup(move |app| {
            let handle = app.handle().clone();
            let api_port = Arc::new(AtomicU32::new(0));
            let ui = Arc::new(TauriUi {
                app: handle.clone(),
            });
            let controller = Controller::new(cfg, ui, api_port.clone());
            app.manage(controller.clone());
            install_signals(controller.clone())?;
            build_main_window(&handle, api_port)?;
            controller.boot();
            Ok(())
        })
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                api.prevent_close();
                if let Some(c) = window.try_state::<Arc<Controller>>() {
                    let c = c.inner().clone();
                    thread::spawn(move || c.close_requested());
                }
            }
        })
        .build(tauri::generate_context!())
        .unwrap_or_else(|err| {
            eprintln!("pfb-desktop: the window could not start: {err}");
            std::process::exit(1);
        });
    app.run(|app, event| match event {
        RunEvent::ExitRequested { api, .. } => {
            if let Some(c) = app.try_state::<Arc<Controller>>() {
                if !c.is_quitting() {
                    api.prevent_exit();
                    let c = c.inner().clone();
                    thread::spawn(move || c.quit("exit requested"));
                }
            }
        }
        RunEvent::Exit => {
            if let Some(c) = app.try_state::<Arc<Controller>>() {
                c.abandon();
            }
        }
        _ => {}
    });
}
