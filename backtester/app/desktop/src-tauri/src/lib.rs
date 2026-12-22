//! pfb-desktop: a native Linux shell (Tauri 2) over a local pfb repository.
//! The window shows a small local page until the repository's own API (`uv run ... python -P -m pfb.api
//! --static`) says hello, then the API's page; N, the ledger and the windows stay the repository's.

pub mod child;
pub mod health;
pub mod hello;
pub mod lifecycle;
pub mod nav;
pub mod repo;
pub mod settings;
pub mod shell;
pub mod tail;
#[doc(hidden)]
pub mod testdir;
pub mod token;
pub mod uvpath;

pub use shell::run;
