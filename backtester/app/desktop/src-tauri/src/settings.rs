//! The shell's one settings file: `$XDG_CONFIG_HOME/pfb-desktop/settings.json`, default
//! `~/.config`. The directory is 0700 and the file 0600; every write goes to a new 0600 file in the same
//! directory that then replaces the old one (rename), so a crash never leaves a half-written file.
//! Keys: `repo_path` and the optional `uv_path`. Nothing secret is ever stored here.

use serde::{Deserialize, Serialize};
use std::fs::{self, DirBuilder, File, OpenOptions};
use std::io::{self, Write};
use std::os::unix::fs::{DirBuilderExt, OpenOptionsExt, PermissionsExt};
use std::path::{Path, PathBuf};

pub const APP_DIR: &str = "pfb-desktop";
pub const FILE_NAME: &str = "settings.json";
pub const DIR_MODE: u32 = 0o700;
pub const FILE_MODE: u32 = 0o600;

#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct Settings {
    pub repo_path: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub uv_path: Option<String>,
}

impl Settings {
    /// A copy with a new repository path (the uv path is kept).
    pub fn with_repo(&self, repo: &str) -> Settings {
        Settings {
            repo_path: Some(repo.to_string()),
            uv_path: self.uv_path.clone(),
        }
    }
}

/// `$XDG_CONFIG_HOME/pfb-desktop` when that variable is an absolute path, else `$HOME/.config/pfb-desktop`
/// (the XDG rule: a relative XDG_CONFIG_HOME is ignored).
pub fn config_dir(xdg_config_home: Option<&str>, home: Option<&str>) -> Result<PathBuf, String> {
    if let Some(xdg) = xdg_config_home.filter(|v| Path::new(v).is_absolute()) {
        return Ok(Path::new(xdg).join(APP_DIR));
    }
    match home.filter(|v| Path::new(v).is_absolute()) {
        Some(home) => Ok(Path::new(home).join(".config").join(APP_DIR)),
        None => {
            Err("Neither XDG_CONFIG_HOME nor HOME names a folder for the settings file.".into())
        }
    }
}

/// The file, or None when it does not exist (the first run).
pub fn load(dir: &Path) -> Result<Option<Settings>, String> {
    let path = dir.join(FILE_NAME);
    let text = match fs::read_to_string(&path) {
        Ok(text) => text,
        Err(err) if err.kind() == io::ErrorKind::NotFound => return Ok(None),
        Err(err) => {
            return Err(format!(
                "The settings file {} cannot be read: {err}.",
                path.display()
            ))
        }
    };
    serde_json::from_str(&text).map(Some).map_err(|err| {
        format!(
            "The settings file {} is not valid ({err}); choosing a repository writes a new one.",
            path.display()
        )
    })
}

/// Write the settings atomically: 0700 directory, a new 0600 file, fsync, rename, fsync of the directory.
pub fn save(dir: &Path, settings: &Settings) -> Result<(), String> {
    write_atomic(dir, settings).map_err(|err| {
        format!(
            "The settings could not be saved in {}: {err}.",
            dir.display()
        )
    })
}

fn write_atomic(dir: &Path, settings: &Settings) -> io::Result<()> {
    ensure_private_dir(dir)?;
    let body = serde_json::to_string_pretty(settings).map_err(io::Error::other)? + "\n";
    let tmp = dir.join(format!(".{FILE_NAME}.{}.tmp", std::process::id()));
    let written = (|| {
        let mut file = OpenOptions::new()
            .write(true)
            .create_new(true)
            .mode(FILE_MODE)
            .open(&tmp)?;
        file.write_all(body.as_bytes())?;
        file.sync_all()?;
        fs::rename(&tmp, dir.join(FILE_NAME))
    })();
    if written.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    written?;
    File::open(dir)?.sync_all()
}

fn ensure_private_dir(dir: &Path) -> io::Result<()> {
    DirBuilder::new()
        .recursive(true)
        .mode(DIR_MODE)
        .create(dir)?;
    let meta = fs::symlink_metadata(dir)?;
    if !meta.is_dir() {
        return Err(io::Error::other("the settings path is not a plain folder"));
    }
    if meta.permissions().mode() & 0o777 != DIR_MODE {
        fs::set_permissions(dir, fs::Permissions::from_mode(DIR_MODE))?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::testdir::TestDir;

    #[test]
    fn config_dir_prefers_absolute_xdg_then_home() {
        assert_eq!(
            config_dir(Some("/x/cfg"), Some("/home/u")).unwrap(),
            PathBuf::from("/x/cfg/pfb-desktop")
        );
        assert_eq!(
            config_dir(Some("relative"), Some("/home/u")).unwrap(),
            PathBuf::from("/home/u/.config/pfb-desktop")
        );
        assert_eq!(
            config_dir(None, Some("/home/u")).unwrap(),
            PathBuf::from("/home/u/.config/pfb-desktop")
        );
        assert!(config_dir(None, None).is_err());
        assert!(config_dir(Some(""), Some("rel")).is_err());
    }

    #[test]
    fn missing_file_is_first_run() {
        let t = TestDir::new("settings-missing");
        assert_eq!(load(&t.path().join("pfb-desktop")).unwrap(), None);
    }

    #[test]
    fn save_then_load_round_trips_with_private_modes() {
        let t = TestDir::new("settings-save");
        let dir = t.path().join("cfg").join(APP_DIR);
        let s = Settings::default().with_repo("/r/pfb");
        save(&dir, &s).unwrap();
        assert_eq!(load(&dir).unwrap(), Some(s.clone()));
        let dmode = fs::metadata(&dir).unwrap().permissions().mode() & 0o777;
        let fmode = fs::metadata(dir.join(FILE_NAME))
            .unwrap()
            .permissions()
            .mode()
            & 0o777;
        assert_eq!((dmode, fmode), (0o700, 0o600));
        // a second save replaces the file and leaves no temporary file behind
        let s2 = Settings {
            repo_path: Some("/r/other".into()),
            uv_path: Some("/opt/uv".into()),
        };
        save(&dir, &s2).unwrap();
        assert_eq!(load(&dir).unwrap(), Some(s2));
        let names: Vec<_> = fs::read_dir(&dir)
            .unwrap()
            .map(|e| e.unwrap().file_name())
            .collect();
        assert_eq!(names, vec![std::ffi::OsString::from(FILE_NAME)]);
    }

    #[test]
    fn save_tightens_an_existing_loose_dir() {
        let t = TestDir::new("settings-loose");
        let dir = t.path().join(APP_DIR);
        fs::create_dir_all(&dir).unwrap();
        fs::set_permissions(&dir, fs::Permissions::from_mode(0o755)).unwrap();
        save(&dir, &Settings::default().with_repo("/r")).unwrap();
        assert_eq!(
            fs::metadata(&dir).unwrap().permissions().mode() & 0o777,
            0o700
        );
    }

    #[test]
    fn invalid_json_is_a_plain_problem() {
        let t = TestDir::new("settings-bad");
        fs::write(t.path().join(FILE_NAME), "{not json").unwrap();
        let err = load(t.path()).unwrap_err();
        assert!(err.contains("is not valid"), "{err}");
    }

    #[test]
    fn with_repo_keeps_uv_path() {
        let s = Settings {
            repo_path: None,
            uv_path: Some("/u/uv".into()),
        };
        assert_eq!(s.with_repo("/r").uv_path.as_deref(), Some("/u/uv"));
    }
}
