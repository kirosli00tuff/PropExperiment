//! tauri.conf.json holds two guarantees that no unit test of the Rust code can see: the main webview is
//! ephemeral (WebKit keeps no disk cache, so the http://127.0.0.1:<port>/#token=<hex> address never
//! reaches a file), and the bundle's icons have plain names (no at-sign, which the public hygiene test
//! reads as an e-mail address).

use serde_json::Value;
use std::path::Path;

fn conf() -> Value {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("tauri.conf.json");
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

#[test]
fn main_window_is_incognito() {
    let conf = conf();
    let windows = conf["app"]["windows"].as_array().unwrap();
    let main = windows.iter().find(|w| w["label"] == "main").unwrap();
    assert_eq!(main["incognito"], Value::Bool(true));
    assert_eq!(windows.len(), 1, "every window must be checked here");
}

#[test]
fn icons_exist_with_plain_names() {
    let conf = conf();
    let icons: Vec<&str> = conf["bundle"]["icon"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_str().unwrap())
        .collect();
    assert!(icons.contains(&"icons/256x256.png"), "{icons:?}");
    let dir = Path::new(env!("CARGO_MANIFEST_DIR"));
    for icon in &icons {
        assert!(!icon.contains('@'), "{icon}");
        assert!(dir.join(icon).is_file(), "{icon}");
    }
    for entry in std::fs::read_dir(dir.join("icons")).unwrap() {
        let name = entry.unwrap().file_name().into_string().unwrap();
        assert!(!name.contains('@'), "{name}");
    }
}
