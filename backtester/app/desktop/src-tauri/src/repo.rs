//! Is a folder a usable pfb repository? pyproject.toml whose [project] name is "pfb", the API
//! launcher src/pfb/api/__main__.py, the built web app app/web/dist/index.html and a .venv whose
//! bin/python is executable (followed through its link: a venv whose interpreter was removed fails here,
//! before uv could delete and rebuild it). The problem, when there is one, is said in plain words for the
//! setup page.

use crate::uvpath::is_executable;

use serde::Serialize;
use std::fs;
use std::path::{Path, PathBuf};

pub const PROJECT_NAME: &str = "pfb";
pub const DEFAULT_REL: &str = "PropExperiment/backtester";

#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub struct RepoCheck {
    pub valid: bool,
    pub problem: Option<String>,
}

impl RepoCheck {
    fn ok() -> RepoCheck {
        RepoCheck {
            valid: true,
            problem: None,
        }
    }
    fn bad(problem: impl Into<String>) -> RepoCheck {
        RepoCheck {
            valid: false,
            problem: Some(problem.into()),
        }
    }
}

/// `~/PropExperiment/backtester`.
pub fn default_path(home: Option<&str>) -> String {
    match home {
        Some(home) => Path::new(home)
            .join(DEFAULT_REL)
            .to_string_lossy()
            .into_owned(),
        None => format!("~/{DEFAULT_REL}"),
    }
}

/// The typed path made absolute: surrounding spaces trimmed, a leading `~/` (or a lone `~`) replaced by
/// HOME. Relative paths are refused (a desktop app has no meaningful working folder).
pub fn expand(input: &str, home: Option<&str>) -> Result<PathBuf, String> {
    let text = input.trim();
    if text.is_empty() {
        return Err("Enter the repository folder.".into());
    }
    let expanded = if text == "~" || text.starts_with("~/") {
        let home = home.ok_or("HOME is not set, so a path starting with ~ cannot be used.")?;
        Path::new(home).join(text.trim_start_matches('~').trim_start_matches('/'))
    } else {
        PathBuf::from(text)
    };
    if !expanded.is_absolute() {
        return Err("Use a full path that starts with / (or ~/).".into());
    }
    Ok(expanded)
}

pub fn check(input: &str, home: Option<&str>) -> RepoCheck {
    match expand(input, home) {
        Ok(path) => check_path(&path),
        Err(problem) => RepoCheck::bad(problem),
    }
}

pub fn check_path(root: &Path) -> RepoCheck {
    match problem_of(root) {
        None => RepoCheck::ok(),
        Some(problem) => RepoCheck::bad(problem),
    }
}

fn problem_of(root: &Path) -> Option<String> {
    if !root.exists() {
        return Some("This folder does not exist.".into());
    }
    if !root.is_dir() {
        return Some("This is a file, not a folder.".into());
    }
    if let Some(problem) = pyproject_problem(&root.join("pyproject.toml")) {
        return Some(problem);
    }
    if !root.join("src/pfb/api/__main__.py").is_file() {
        return Some("src/pfb/api/__main__.py is missing: this checkout has no app API.".into());
    }
    if !root.join("app/web/dist/index.html").is_file() {
        return Some(
            "app/web/dist/index.html is missing: the web app is not built in this checkout.".into(),
        );
    }
    if !root.join(".venv").is_dir() {
        return Some(".venv is missing: run `uv sync` in the repository first.".into());
    }
    if !is_executable(&root.join(".venv/bin/python")) {
        return Some(
            ".venv/bin/python is missing or not executable: run `uv sync` in the repository first."
                .into(),
        );
    }
    None
}

fn pyproject_problem(path: &Path) -> Option<String> {
    let text = match fs::read_to_string(path) {
        Ok(text) => text,
        Err(_) => {
            return Some(
                "There is no readable pyproject.toml here: this is not the pfb repository.".into(),
            )
        }
    };
    let doc: toml::Table = match toml::from_str(&text) {
        Ok(doc) => doc,
        Err(_) => return Some("pyproject.toml here is not valid TOML.".into()),
    };
    let name = doc
        .get("project")
        .and_then(|p| p.get("name"))
        .and_then(|n| n.as_str());
    match name {
        Some(PROJECT_NAME) => None,
        Some(other) => Some(format!(
            "pyproject.toml here names the project \"{other}\", not \"pfb\"."
        )),
        None => Some(
            "pyproject.toml here has no [project] name: this is not the pfb repository.".into(),
        ),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::testdir::{fake_repo, TestDir};
    use std::os::unix::fs::PermissionsExt;

    fn problem(root: &Path) -> String {
        check_path(root).problem.unwrap_or_default()
    }

    #[test]
    fn complete_repo_is_valid() {
        let t = TestDir::new("repo-ok");
        fake_repo(t.path());
        assert!(check_path(t.path()).valid);
        // the venv's python is usually a link to the interpreter uv manages
        let python = t.path().join(".venv/bin/python");
        let target = t.path().join("python3.12");
        fs::rename(&python, &target).unwrap();
        std::os::unix::fs::symlink(&target, &python).unwrap();
        assert_eq!(
            check_path(t.path()),
            RepoCheck {
                valid: true,
                problem: None
            }
        );
    }

    #[test]
    fn each_missing_piece_is_named() {
        let t = TestDir::new("repo-missing");
        let root = t.path();
        fake_repo(root);
        let python = root.join(".venv/bin/python");
        fs::set_permissions(&python, fs::Permissions::from_mode(0o644)).unwrap();
        assert!(
            problem(root).contains(".venv/bin/python"),
            "{}",
            problem(root)
        );
        assert!(problem(root).contains("uv sync"));
        fs::remove_file(&python).unwrap();
        // a dangling link (the interpreter it named was removed) is not a usable venv
        std::os::unix::fs::symlink(root.join("gone/python3"), &python).unwrap();
        assert!(problem(root).contains(".venv/bin/python"));
        fs::remove_file(&python).unwrap();
        assert!(problem(root).contains(".venv/bin/python"));
        fs::remove_dir_all(root.join(".venv")).unwrap();
        assert!(problem(root).contains(".venv is missing"));
        assert!(problem(root).contains("uv sync"));
        fs::remove_file(root.join("app/web/dist/index.html")).unwrap();
        assert!(problem(root).contains("not built"));
        fs::remove_file(root.join("src/pfb/api/__main__.py")).unwrap();
        assert!(problem(root).contains("no app API"));
        fs::write(root.join("pyproject.toml"), "[project]\nname = \"other\"\n").unwrap();
        assert!(problem(root).contains("\"other\""));
        fs::write(root.join("pyproject.toml"), "[tool.x]\na = 1\n").unwrap();
        assert!(problem(root).contains("no [project] name"));
        fs::write(root.join("pyproject.toml"), "not = = toml").unwrap();
        assert!(problem(root).contains("not valid TOML"));
        fs::remove_file(root.join("pyproject.toml")).unwrap();
        assert!(problem(root).contains("no readable pyproject.toml"));
        assert!(problem(&root.join("nope")).contains("does not exist"));
        fs::write(root.join("file"), "x").unwrap();
        assert!(problem(&root.join("file")).contains("not a folder"));
    }

    #[test]
    fn expand_handles_tilde_blank_and_relative() {
        assert_eq!(
            expand(" ~/a/b ", Some("/home/u")).unwrap(),
            PathBuf::from("/home/u/a/b")
        );
        assert_eq!(
            expand("~", Some("/home/u")).unwrap(),
            PathBuf::from("/home/u")
        );
        assert_eq!(expand("/abs", None).unwrap(), PathBuf::from("/abs"));
        assert!(expand("   ", Some("/h")).unwrap_err().contains("Enter"));
        assert!(expand("rel/path", Some("/h"))
            .unwrap_err()
            .contains("full path"));
        assert!(expand("~/x", None).is_err());
        assert!(!check("rel", Some("/h")).valid);
    }

    #[test]
    fn default_path_is_under_home() {
        assert_eq!(
            default_path(Some("/home/u")),
            "/home/u/PropExperiment/backtester"
        );
    }
}
