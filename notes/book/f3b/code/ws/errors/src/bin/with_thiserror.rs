// 3.6 the thiserror crate: your own list of what can go wrong, mapped with map_err.
use serde::Deserialize;
use std::path::Path;
use thiserror::Error;

#[derive(Debug, Error)]
enum UsersError {
    #[error("No users found")]
    NoUsers,
    #[error("Too many users were found")]
    TooManyUsers,
}

#[derive(Deserialize, Debug)]
struct User {
    name: String,
}

fn load_users(file: &str) -> Result<Vec<User>, UsersError> {
    let my_path = Path::new(file);
    let raw_text = std::fs::read_to_string(my_path).map_err(|_| UsersError::NoUsers)?;
    let users: Vec<User> = serde_json::from_str(&raw_text).map_err(|_| UsersError::NoUsers)?;
    if users.len() > 2 {
        return Err(UsersError::TooManyUsers);
    }
    Ok(users)
}

fn main() {
    for file in ["users.json", "bad_users.json", "good_users.json", "crowd_users.json"] {
        match load_users(file) {
            Ok(users) => println!("{file}: {users:?}"),
            Err(e) => println!("{file}: {e}   (debug: {e:?})"),
        }
    }
}
