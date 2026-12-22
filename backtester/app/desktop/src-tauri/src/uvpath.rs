//! Which `uv` starts the API: the settings' uv_path, else the first `uv` on PATH, else
//! ~/.local/bin/uv, else ~/.cargo/bin/uv. A desktop launcher's PATH often lacks ~/.local/bin, hence the
//! fallbacks.

use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};

pub fn is_executable(path: &Path) -> bool {
    path.metadata()
        .map(|m| m.is_file() && m.permissions().mode() & 0o111 != 0)
        .unwrap_or(false)
}

pub fn resolve(
    setting: Option<&str>,
    path_var: Option<&str>,
    home: Option<&str>,
) -> Result<PathBuf, String> {
    if let Some(chosen) = setting.filter(|s| !s.trim().is_empty()) {
        let chosen = PathBuf::from(chosen.trim());
        return if chosen.is_absolute() && is_executable(&chosen) {
            Ok(chosen)
        } else {
            Err(format!(
                "uv_path in the settings file ({}) is not an executable file.",
                chosen.display()
            ))
        };
    }
    let on_path = path_var
        .into_iter()
        .flat_map(|p| p.split(':'))
        .filter(|dir| Path::new(dir).is_absolute())
        .map(|dir| Path::new(dir).join("uv"));
    let in_home = home
        .filter(|h| Path::new(h).is_absolute())
        .into_iter()
        .flat_map(|h| {
            [
                Path::new(h).join(".local/bin/uv"),
                Path::new(h).join(".cargo/bin/uv"),
            ]
        });
    on_path.chain(in_home).find(|c| is_executable(c)).ok_or_else(|| {
        "uv was not found (looked on PATH, in ~/.local/bin and ~/.cargo/bin); install uv or set uv_path in \
         the settings file."
            .to_string()
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::testdir::TestDir;
    use std::fs;

    fn make_exe(path: &Path) {
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, "#!/bin/sh\n").unwrap();
        fs::set_permissions(path, fs::Permissions::from_mode(0o755)).unwrap();
    }

    #[test]
    fn setting_wins_and_must_be_executable() {
        let t = TestDir::new("uv-setting");
        let uv = t.path().join("my/uv");
        make_exe(&uv);
        let s = uv.to_str().unwrap();
        assert_eq!(resolve(Some(s), None, None).unwrap(), uv);
        fs::set_permissions(&uv, fs::Permissions::from_mode(0o644)).unwrap();
        assert!(resolve(Some(s), None, None)
            .unwrap_err()
            .contains("not an executable"));
        assert!(resolve(Some("relative/uv"), None, None).is_err());
    }

    #[test]
    fn path_then_local_bin_then_cargo_bin() {
        let t = TestDir::new("uv-order");
        let home = t.path().join("home");
        let bin = t.path().join("bin");
        let h = home.to_str().unwrap();
        let path_var = format!("relative:{}", bin.display());
        assert!(resolve(None, Some(&path_var), Some(h))
            .unwrap_err()
            .contains("not found"));
        make_exe(&home.join(".cargo/bin/uv"));
        assert_eq!(
            resolve(None, Some(&path_var), Some(h)).unwrap(),
            home.join(".cargo/bin/uv")
        );
        make_exe(&home.join(".local/bin/uv"));
        assert_eq!(
            resolve(None, Some(&path_var), Some(h)).unwrap(),
            home.join(".local/bin/uv")
        );
        make_exe(&bin.join("uv"));
        assert_eq!(
            resolve(None, Some(&path_var), Some(h)).unwrap(),
            bin.join("uv")
        );
        assert_eq!(
            resolve(Some("  "), Some(&path_var), Some(h)).unwrap(),
            bin.join("uv")
        );
    }

    #[test]
    fn a_directory_named_uv_is_not_executable() {
        let t = TestDir::new("uv-dir");
        fs::create_dir_all(t.path().join("uv")).unwrap();
        assert!(!is_executable(&t.path().join("uv")));
    }
}
