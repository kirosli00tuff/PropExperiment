//! Navigation guard: the webview may load the shell page (the app's own local origin) while no
//! API child runs, and the API child's page http://127.0.0.1:<port> while it runs. While the API page is
//! up the shell page is refused (a Back from the API page would otherwise strand the user on a spinner);
//! the shell clears the port before it shows the error or stopping page. Only https links to the chart
//! library's attribution host go to xdg-open, the user's browser (the handler cannot tell a click from a
//! script, so the list holds one host only); every other navigation or new window is refused.

use std::ffi::OsString;
use std::process::{Command, Stdio};
use std::thread;
use url::Url;

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Decision {
    Allow,
    OpenExternal,
    Deny,
}

/// The local origin of the bundled shell page on Linux (Tauri's custom protocol).
pub const SHELL_SCHEME: &str = "tauri";
pub const SHELL_HOST: &str = "localhost";
pub const LOOPBACK: &str = "127.0.0.1";

pub fn is_shell(url: &Url) -> bool {
    url.scheme() == SHELL_SCHEME && url.host_str() == Some(SHELL_HOST) && url.port().is_none()
}

pub fn is_api(url: &Url, api_port: Option<u16>) -> bool {
    url.scheme() == "http"
        && url.host_str() == Some(LOOPBACK)
        && api_port.is_some()
        && url.port() == api_port
        && url.username().is_empty()
        && url.password().is_none()
}

/// The hosts whose https links may open in the user's browser: the Lightweight Charts attribution link.
pub const EXTERNAL_HOSTS: [&str; 2] = ["tradingview.com", "www.tradingview.com"];

pub fn decide(url: &Url, api_port: Option<u16>) -> Decision {
    if url.as_str() == "about:blank" || is_api(url, api_port) {
        return Decision::Allow;
    }
    if is_shell(url) {
        return if api_port.is_none() {
            Decision::Allow
        } else {
            Decision::Deny
        };
    }
    if is_allowed_external(url) {
        return Decision::OpenExternal;
    }
    Decision::Deny
}

/// https, one of EXTERNAL_HOSTS exactly, the default port, no user or password.
pub fn is_allowed_external(url: &Url) -> bool {
    url.scheme() == "https"
        && url.port().is_none()
        && url.username().is_empty()
        && url.password().is_none()
        && matches!(url.host(), Some(url::Host::Domain(d)) if EXTERNAL_HOSTS.contains(&d))
}

/// The page the API serves, with the token in the fragment (never sent to the server, never in a log).
pub fn api_url(port: u16, token: &str) -> Url {
    Url::parse(&format!("http://{LOOPBACK}:{port}/#token={token}")).expect("a valid loopback URL")
}

pub fn shell_url() -> Url {
    Url::parse("tauri://localhost/index.html").expect("a valid shell URL")
}

/// Variables an AppImage's AppRun sets for the shell's bundled GTK and WebKit; the user's browser must not
/// inherit them (they point at libraries and modules inside the image).
pub const APPIMAGE_SCRUB: [&str; 6] = [
    "GTK_PATH",
    "GIO_MODULE_DIR",
    "GDK_PIXBUF_MODULE_FILE",
    "GTK_THEME",
    "LD_LIBRARY_PATH",
    "LD_PRELOAD",
];

/// How xdg-open's environment differs from ours: (variables to remove, variables to set). Outside an
/// AppImage (no APPDIR) nothing changes. Inside one, APPIMAGE_SCRUB is removed and XDG_DATA_DIRS keeps
/// only the entries that are not under APPDIR (removed when none is left).
pub fn external_env(
    appdir: Option<&str>,
    xdg_data_dirs: Option<&str>,
) -> (Vec<&'static str>, Vec<(&'static str, String)>) {
    let Some(appdir) = appdir
        .map(|d| d.trim_end_matches('/'))
        .filter(|d| !d.is_empty())
    else {
        return (Vec::new(), Vec::new());
    };
    let mut remove = APPIMAGE_SCRUB.to_vec();
    let mut set = Vec::new();
    if let Some(dirs) = xdg_data_dirs {
        let inside = |e: &str| e == appdir || e.starts_with(&format!("{appdir}/"));
        let kept: Vec<&str> = dirs
            .split(':')
            .filter(|e| !e.is_empty() && !inside(e))
            .collect();
        if kept.is_empty() {
            remove.push("XDG_DATA_DIRS");
        } else {
            set.push(("XDG_DATA_DIRS", kept.join(":")));
        }
    }
    (remove, set)
}

/// Open an allowed external address (is_allowed_external) in the user's browser (xdg-open), detached and
/// reaped, with the AppImage's variables scrubbed; anything else is refused silently.
pub fn open_external(url: &Url) {
    if !is_allowed_external(url) {
        return;
    }
    let os = |name: &str| std::env::var_os(name).map(OsString::into_string);
    let appdir = os("APPDIR").and_then(Result::ok);
    let data_dirs = os("XDG_DATA_DIRS").and_then(Result::ok);
    let (remove, set) = external_env(appdir.as_deref(), data_dirs.as_deref());
    let mut cmd = Command::new("xdg-open");
    for name in remove {
        cmd.env_remove(name);
    }
    for (name, value) in set {
        cmd.env(name, value);
    }
    let spawned = cmd
        .arg(url.as_str())
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn();
    match spawned {
        Ok(mut child) => {
            thread::spawn(move || {
                let _ = child.wait();
            });
        }
        Err(err) => eprintln!("pfb-desktop: xdg-open failed: {err}"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn d(url: &str, port: Option<u16>) -> Decision {
        decide(&Url::parse(url).unwrap(), port)
    }

    #[test]
    fn shell_page_and_running_api_are_allowed() {
        assert_eq!(d("tauri://localhost/index.html", None), Decision::Allow);
        assert_eq!(d("tauri://localhost/", None), Decision::Allow);
        assert_eq!(
            d("http://127.0.0.1:43123/#token=abc", Some(43123)),
            Decision::Allow
        );
        assert_eq!(
            d("http://127.0.0.1:43123/runs/x", Some(43123)),
            Decision::Allow
        );
        assert_eq!(d("about:blank", None), Decision::Allow);
    }

    #[test]
    fn other_local_addresses_are_denied() {
        assert_eq!(d("http://127.0.0.1:43123/", None), Decision::Deny);
        assert_eq!(d("http://127.0.0.1:43124/", Some(43123)), Decision::Deny);
        assert_eq!(d("https://127.0.0.1:43123/", Some(43123)), Decision::Deny);
        assert_eq!(d("http://localhost:43123/", Some(43123)), Decision::Deny);
        assert_eq!(
            d("http://u:p@127.0.0.1:43123/", Some(43123)),
            Decision::Deny
        );
        assert_eq!(d("http://[::1]:43123/", Some(43123)), Decision::Deny);
        assert_eq!(d("http://0.0.0.0:43123/", Some(43123)), Decision::Deny);
        assert_eq!(d("http://tauri.localhost/", None), Decision::Deny);
        assert_eq!(d("tauri://evil/", None), Decision::Deny);
        assert_eq!(d("tauri://localhost:99/", None), Decision::Deny);
    }

    #[test]
    fn other_schemes_are_denied() {
        for url in [
            "file:///etc/passwd",
            "data:text/html,hi",
            "javascript:alert(1)",
            "ftp://example.com/",
            "ipc://localhost/x",
        ] {
            assert_eq!(d(url, Some(1)), Decision::Deny, "{url}");
        }
    }

    #[test]
    fn the_shell_page_is_refused_while_the_api_runs() {
        // Back (WebKit's menu or history.back()) from the API page must not strand the user on a spinner.
        assert_eq!(
            d("tauri://localhost/index.html", Some(43123)),
            Decision::Deny
        );
        assert_eq!(d("tauri://localhost/", Some(5)), Decision::Deny);
        // once the port is cleared (error or stopping page) the shell page loads again
        assert_eq!(d("tauri://localhost/index.html", None), Decision::Allow);
        assert_eq!(decide(&shell_url(), Some(1)), Decision::Deny);
    }

    #[test]
    fn only_the_attribution_host_goes_to_the_browser() {
        assert_eq!(
            d("https://www.tradingview.com/", Some(43123)),
            Decision::OpenExternal
        );
        assert_eq!(
            d("https://tradingview.com/lightweight-charts/", None),
            Decision::OpenExternal
        );
        for url in [
            "http://www.tradingview.com/",
            "https://www.tradingview.com:8443/",
            concat!("https://u", "@www.tradingview.com/"),
            "https://evil.tradingview.com/",
            "https://www.tradingview.com.example.com/",
            "https://example.com/?d=x",
            "http://example.com/x",
        ] {
            assert_eq!(d(url, Some(43123)), Decision::Deny, "{url}");
        }
    }

    #[test]
    fn xdg_open_env_is_untouched_outside_an_appimage() {
        let (remove, set) = external_env(None, Some("/usr/share"));
        assert!(remove.is_empty() && set.is_empty());
        let (remove, set) = external_env(Some(""), Some("/usr/share"));
        assert!(remove.is_empty() && set.is_empty());
    }

    #[test]
    fn xdg_open_env_drops_the_appimage_variables_and_data_dirs() {
        let app = "/tmp/.mount_PFBxyz";
        let dirs =
            format!("{app}/usr/share:/usr/local/share:{app}:/usr/share:/tmp/.mount_PFBxyz2/share");
        let (remove, set) = external_env(Some(app), Some(&dirs));
        for name in [
            "GTK_PATH",
            "GIO_MODULE_DIR",
            "GDK_PIXBUF_MODULE_FILE",
            "GTK_THEME",
        ] {
            assert!(remove.contains(&name), "{name}");
        }
        assert_eq!(
            set,
            [(
                "XDG_DATA_DIRS",
                "/usr/local/share:/usr/share:/tmp/.mount_PFBxyz2/share".to_string()
            )]
        );
        let (remove, set) =
            external_env(Some(&format!("{app}/")), Some(&format!("{app}/usr/share")));
        assert!(remove.contains(&"XDG_DATA_DIRS") && set.is_empty());
        let (remove, set) = external_env(Some(app), None);
        assert!(!remove.contains(&"XDG_DATA_DIRS") && set.is_empty());
    }

    #[test]
    fn urls_built_here_pass_the_guard() {
        let api = api_url(43123, "abc123");
        assert_eq!(api.as_str(), "http://127.0.0.1:43123/#token=abc123");
        assert_eq!(decide(&api, Some(43123)), Decision::Allow);
        assert_eq!(decide(&shell_url(), None), Decision::Allow);
    }
}
