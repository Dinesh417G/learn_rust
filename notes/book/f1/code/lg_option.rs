// 1.8 Data inside the enum, an Option for "no such user", and match to read it all.
#[derive(PartialEq, Debug)]
pub enum LoginRole {
    Admin,
    User,
}

#[derive(PartialEq, Debug)]
pub enum LoginAction {
    Granted(LoginRole),            // a tuple variant: it carries a role
    Denied,
}

pub fn login(username: &str, password: &str) -> Option<LoginAction> {
    let username = username.to_lowercase();
    if username != "admin" && username != "bob" {
        return None;               // not in the register at all
    }
    if username == "admin" && password == "password" {
        Some(LoginAction::Granted(LoginRole::Admin))
    } else if username == "bob" && password == "password" {
        Some(LoginAction::Granted(LoginRole::User))
    } else {
        Some(LoginAction::Denied)
    }
}

fn gate(username: &str, password: &str) {
    print!("{username:<8}");
    match login(username, password) {
        Some(LoginAction::Granted(role)) => match role {
            LoginRole::Admin => println!("granted: Admin"),
            LoginRole::User => println!("granted: User"),
        },
        Some(LoginAction::Denied) => println!("denied"),
        None => println!("no such user: offer a new account"),
    }
}

fn main() {
    gate("admin", "password");
    gate("Bob", "password");
    gate("admin", "wrong");
    gate("herbert", "password");
}
