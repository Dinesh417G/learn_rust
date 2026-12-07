use std::sync::{LazyLock, RwLock};

// Today's std, no crate: LazyLock (Rust 1.80) instead of once_cell::sync::Lazy
static USERS: LazyLock<RwLock<Vec<String>>> = LazyLock::new(|| RwLock::new(build_users()));

fn build_users() -> Vec<String> {
    vec!["Alice".to_string(), "Bob".to_string()]
}

fn main() {
    USERS.write().unwrap().push("Herbert".to_string());
    println!("{:?}", USERS.read().unwrap());
}
