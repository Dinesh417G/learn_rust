// 1.11 The key cabinet: a HashMap from username to User.
use std::collections::HashMap;

#[derive(PartialEq, Debug, Clone)]
pub enum LoginRole {
    Admin,
    User,
}

#[derive(Debug, Clone)]
pub struct User {
    pub username: String,
    pub password: String,
    pub role: LoginRole,
}

impl User {
    pub fn new(username: &str, password: &str, role: LoginRole) -> Self {
        Self { username: username.to_lowercase(), password: password.to_string(), role }
    }
}

pub fn get_users() -> HashMap<String, User> {
    let mut users = HashMap::new();
    users.insert("admin".to_string(), User::new("admin", "password", LoginRole::Admin));
    users.insert("bob".to_string(), User::new("bob", "password", LoginRole::User));
    users
}

fn main() {
    let mut users = get_users();
    println!("cabinet holds {} keys", users.len());

    // get: straight to the hook. Some(user) or None.
    match users.get("bob") {
        Some(user) => println!("get bob      -> {:?}", user.role),
        None => println!("get bob      -> no such hook"),
    }
    println!("get herbert  -> {:?}", users.get("herbert").map(|u| &u.role));

    // entry().or_insert(): give me the hook, or hang a new key if it is empty.
    users.entry("herbert".to_string())
        .or_insert(User::new("herbert", "secret", LoginRole::User));
    users.entry("admin".to_string())
        .or_insert(User::new("admin", "CHANGED?", LoginRole::User));
    println!("admin password still: {}", users["admin"].password);
    println!("cabinet holds {} keys", users.len());

    // contains_key / remove
    println!("contains bob? {}", users.contains_key("bob"));
    let gone = users.remove("bob");
    println!("removed: {:?}", gone.map(|u| u.username));
    println!("contains bob? {}", users.contains_key("bob"));
}
