// 3.6 the anyhow crate: the same box, ready-made, plus bail!
use serde::Deserialize;
use std::path::Path;

#[derive(Deserialize, Debug)]
struct User {
    name: String,
}

fn load_users(file: &str) -> anyhow::Result<Vec<User>> {
    let my_path = Path::new(file);
    let raw_text = std::fs::read_to_string(my_path)?;
    let users: Vec<User> = serde_json::from_str(&raw_text)?;
    if users.is_empty() {
        anyhow::bail!("Oh no! We can't go on");
    }
    Ok(users)
}

fn main() -> anyhow::Result<()> {
    println!("{:?}", load_users("good_users.json")?);
    println!("{:?}", load_users("empty_users.json")?); // bail! ends main here
    println!("never printed");
    Ok(())
}
