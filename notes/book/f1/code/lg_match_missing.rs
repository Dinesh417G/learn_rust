// A match must cover every lane. Here Denied and None were forgotten.
#[derive(PartialEq, Debug)]
pub enum LoginRole {
    Admin,
    User,
}

#[derive(PartialEq, Debug)]
pub enum LoginAction {
    Granted(LoginRole),
    Denied,
}

fn main() {
    let result: Option<LoginAction> = Some(LoginAction::Denied);
    match result {
        Some(LoginAction::Granted(role)) => println!("{:?}", role),
    }
}
