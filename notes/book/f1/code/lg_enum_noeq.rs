// 1.8 An enum instead of bool... and a test that compares two of them.
pub enum LoginAction {
    Admin,
    User,
    Denied,
}

pub fn login(username: &str, password: &str) -> LoginAction {
    let username = username.to_lowercase();
    if username == "admin" && password == "password" {
        LoginAction::Admin
    } else if username == "bob" && password == "password" {
        LoginAction::User
    } else {
        LoginAction::Denied
    }
}

fn main() {
    assert_eq!(login("admin", "password"), LoginAction::Admin);
}
