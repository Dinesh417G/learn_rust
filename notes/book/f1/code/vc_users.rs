// 1.10 A register that grows: vec!, push, then filter / map / collect.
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

pub fn get_users() -> Vec<User> {
    vec![
        User::new("admin", "password", LoginRole::Admin),
        User::new("bob", "password", LoginRole::User),
    ]
}

fn main() {
    let mut users = get_users();
    users.push(User::new("Herbert", "secret", LoginRole::Admin));
    println!("register holds {} users", users.len());

    // iter(): lend each user. The register is still there afterwards.
    let admin_names: Vec<String> = users
        .iter()
        .filter(|u| u.role == LoginRole::Admin)
        .map(|u| u.username.clone())
        .collect();
    println!("admins (iter):      {:?}", admin_names);
    println!("register still holds {} users", users.len());

    // retain(): really remove the ones that do not match.
    users.retain(|u| u.username != "bob");
    println!("after retain:       {:?}", users.iter().map(|u| &u.username).collect::<Vec<_>>());

    // into_iter(): hand the users over. The register is used up.
    let names: Vec<String> = users.into_iter().map(|u| u.username).collect();
    println!("names (into_iter):  {:?}", names);
}
