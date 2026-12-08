// 3.6: the video says the second ? (a serde error in an io::Error function) will not compile.
// Today it compiles: serde_json ships its own "turn me into an io::Error" wiring.
use serde::Deserialize;
use std::path::Path;

#[derive(Deserialize, Debug)]
#[allow(dead_code)]
struct User {
    name: String,
}

fn load_users(file: &str) -> Result<Vec<User>, std::io::Error> {
    let my_path = Path::new(file);
    let raw_text = std::fs::read_to_string(my_path)?;
    let users: Vec<User> = serde_json::from_str(&raw_text)?;
    Ok(users)
}

fn main() {
    for file in ["users.json", "bad_users.json", "good_users.json"] {
        match load_users(file) {
            Ok(users) => println!("{file}: {users:?}"),
            Err(e) => println!("{file}: io error, kind {:?}: {e}", e.kind()),
        }
    }
}
