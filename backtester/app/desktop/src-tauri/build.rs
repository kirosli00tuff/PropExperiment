// The five shell-page commands get ACL permissions (allow-<command>), granted only to the local page by
// capabilities/main.json; the API's page at http://127.0.0.1:<port> gets none.
const COMMANDS: &[&str] = &["get_setup", "check_repo", "start", "status", "quit"];

fn main() {
    tauri_build::try_build(
        tauri_build::Attributes::new()
            .app_manifest(tauri_build::AppManifest::new().commands(COMMANDS)),
    )
    .expect("tauri-build");
}
