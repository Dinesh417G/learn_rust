// 3.6 one box for any error: Box<dyn std::error::Error>, behind a type alias.
use serde::Deserialize;
use std::path::Path;

type GenericResult<T> = std::result::Result<T, Box<dyn std::error::Error>>;

#[derive(Deserialize, Debug)]
struct User {
    name: String,
}

fn load_users(file: &str) -> GenericResult<Vec<User>> {
    let my_path = Path::new(file);
    let raw_text = std::fs::read_to_string(my_path)?; // an io::Error fits in the box
    let users: Vec<User> = serde_json::from_str(&raw_text)?; // so does a serde_json::Error
    Ok(users)
}

fn main() {
    for file in ["users.json", "bad_users.json", "good_users.json"] {
        match load_users(file) {
            Ok(users) => println!("{file}: {users:?}"),
            Err(e) => println!("{file}: error: {e}"),
        }
    }
}
