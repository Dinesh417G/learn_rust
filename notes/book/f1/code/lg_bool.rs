// 1.7 The world's simplest login: one user, true or false.
pub fn login(username: &str, password: &str) -> bool {
    username.to_lowercase() == "admin" && password == "password"
}

fn main() {
    println!("admin / password      -> {}", login("admin", "password"));
    println!("ADMIN / password      -> {}", login("ADMIN", "password"));
    println!("admin-not / password  -> {}", login("admin-not", "password"));
    println!("admin / not-password  -> {}", login("admin", "not-password"));
}
