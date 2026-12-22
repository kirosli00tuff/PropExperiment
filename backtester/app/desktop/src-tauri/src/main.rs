// No console window on other platforms; on Linux this is a plain binary.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    pfb_desktop::run();
}
