use std::os::unix::fs::PermissionsExt; // exists only on unix

pub fn settings_file() -> String {
    let mode = std::fs::metadata("/etc").map(|m| m.permissions().mode()).unwrap_or(0);
    format!("/etc/rcnc/machine.json (/etc mode {mode:o})")
}
