//! Scratch folders for tests: under `$PFB_TEST_SCRATCH`, else `~/.cache/pfb/desktop-tests` (never /tmp),
//! one per test, removed when dropped. Not used by the app itself.

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU32, Ordering};

static NEXT: AtomicU32 = AtomicU32::new(0);

pub struct TestDir {
    path: PathBuf,
}

impl TestDir {
    pub fn new(name: &str) -> TestDir {
        let base = match std::env::var("PFB_TEST_SCRATCH") {
            Ok(dir) if Path::new(&dir).is_absolute() => PathBuf::from(dir),
            _ => {
                let home = std::env::var("HOME").expect("HOME is set for tests");
                Path::new(&home)
                    .join(".cache")
                    .join("pfb")
                    .join("desktop-tests")
            }
        };
        let n = NEXT.fetch_add(1, Ordering::SeqCst);
        let path = base.join(format!("{name}-{}-{n}", std::process::id()));
        if path.exists() {
            fs::remove_dir_all(&path).expect("clear a stale test dir");
        }
        fs::create_dir_all(&path).expect("create a test dir");
        TestDir { path }
    }

    pub fn path(&self) -> &Path {
        &self.path
    }
}

impl Drop for TestDir {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.path);
    }
}

/// The files the repository check asks for, with no content that does anything (for tests of the check and
/// of the life cycle with a fake uv); .venv/bin/python is an executable stub that exits 1.
pub fn fake_repo(root: &Path) {
    fs::create_dir_all(root.join("src/pfb/api")).unwrap();
    fs::create_dir_all(root.join("app/web/dist")).unwrap();
    fs::create_dir_all(root.join(".venv/bin")).unwrap();
    fs::write(
        root.join("pyproject.toml"),
        "[project]\nname = \"pfb\"\nversion = \"0\"\n",
    )
    .unwrap();
    fs::write(root.join("src/pfb/api/__main__.py"), "").unwrap();
    fs::write(root.join("app/web/dist/index.html"), "<!doctype html>").unwrap();
    let python = root.join(".venv/bin/python");
    fs::write(&python, "#!/bin/sh\nexit 1\n").unwrap();
    fs::set_permissions(&python, fs::Permissions::from_mode(0o755)).unwrap();
}
