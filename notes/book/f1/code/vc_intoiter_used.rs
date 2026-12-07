// into_iter() moves every user out. Then try to read the register again.
fn main() {
    let users = vec![String::from("admin"), String::from("bob")];
    let shouted: Vec<String> = users.into_iter().map(|u| u.to_uppercase()).collect();
    println!("{:?}", shouted);
    println!("{} users left", users.len());
}
