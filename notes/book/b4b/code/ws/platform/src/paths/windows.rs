pub fn settings_file() -> String {
    let base = std::env::var("APPDATA").unwrap_or_else(|_| "C:\\Users\\Default\\AppData\\Roaming".into());
    format!("{base}\\rcnc\\machine.json")
}
