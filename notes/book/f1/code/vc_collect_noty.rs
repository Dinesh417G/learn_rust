// collect() can build many kinds of collection. Which one? Nobody said.
fn main() {
    let users = vec!["admin", "bob", "herbert"];
    let long = users.iter().filter(|u| u.len() > 3).collect();
    println!("{:?}", long);
}
