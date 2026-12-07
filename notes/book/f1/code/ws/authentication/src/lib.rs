//! The gatehouse parts store: everything the gate guard and the register office share.
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::Path;

/// 1.6 The first part in the store.
pub fn greet_user(name: &str) -> String {
    format!("Hello {name}")
}

/// 1.5 Read one line from the keyboard, without the Enter at the end.
pub fn read_line() -> String {
    let mut input = String::new();
    std::io::stdin()
        .read_line(&mut input)
        .expect("Stdin not working");
    input.trim().to_string()
}

/// 1.13 The fingerprint of a password: SHA-256, written as hex.
pub fn hash_password(password: &str) -> String {
    use sha2::Digest;
    let mut hasher = sha2::Sha256::new();
    hasher.update(password);
    format!("{:X}", hasher.finalize())
}

/// 1.8 The badge colour.
#[derive(PartialEq, Debug, Clone, Serialize, Deserialize)]
pub enum LoginRole {
    Admin,
    User,
}

/// 1.8 The gate lamp.
#[derive(PartialEq, Debug, Clone)]
pub enum LoginAction {
    Granted(LoginRole),
    Denied,
}

/// 1.9 The licence card: one line of the register.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct User {
    pub username: String,
    pub password: String,
    pub role: LoginRole,
}

impl User {
    pub fn new(username: &str, password: &str, role: LoginRole) -> Self {
        Self {
            username: username.to_lowercase(),
            password: hash_password(password),
            role,
        }
    }
}

/// 1.12 The register's first page, used when no users.json exists yet.
pub fn get_default_users() -> HashMap<String, User> {
    let mut users = HashMap::new();
    users.insert("admin".to_string(), User::new("admin", "password", LoginRole::Admin));
    users.insert("bob".to_string(), User::new("bob", "password", LoginRole::User));
    users
}

/// 1.12 Open the register: read users.json, or write the first page if there is none.
pub fn get_users() -> HashMap<String, User> {
    let users_path = Path::new("users.json");
    if users_path.exists() {
        let users_json = std::fs::read_to_string(users_path).unwrap();
        let users: HashMap<String, User> = serde_json::from_str(&users_json).unwrap();
        users
    } else {
        let users = get_default_users();
        let users_json = serde_json::to_string(&users).unwrap();
        std::fs::write(users_path, users_json).unwrap();
        users
    }
}

/// 1.14 Put the register back on the shelf.
pub fn save_users(users: HashMap<String, User>) {
    let users_path = Path::new("users.json");
    let users_json = serde_json::to_string(&users).unwrap();
    std::fs::write(users_path, users_json).unwrap();
}

/// 1.7-1.13 The gate check: no such name, wrong word, or granted with a badge.
pub fn login(username: &str, password: &str) -> Option<LoginAction> {
    let users = get_users();
    let username = username.to_lowercase();
    let password = hash_password(password);
    if let Some(user) = users.get(&username) {
        if user.password == password {
            return Some(LoginAction::Granted(user.role.clone()));
        } else {
            return Some(LoginAction::Denied);
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_greet_user() {
        assert_eq!("Hello Herbert", greet_user("Herbert"));
    }

    #[test]
    fn same_word_same_fingerprint() {
        assert_eq!(hash_password("password"), hash_password("password"));
        assert_ne!(hash_password("password"), hash_password("Password"));
    }

    #[test]
    fn new_user_is_lowercase_and_hashed() {
        let u = User::new("ADMIN", "password", LoginRole::Admin);
        assert_eq!(u.username, "admin");
        assert_ne!(u.password, "password");
        assert_eq!(u.password.len(), 64);
    }
}
