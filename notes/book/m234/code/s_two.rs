// Two string types. "TN02" is a borrowed string slice (&str): read-only.
// String is the owned one you can change.
use std::mem::size_of;

fn main() {
    let plate: &str = "TN02";                 // string literal = &str
    let mut owner = String::from("Arun");     // String from a &str
    let model = "Swift".to_string();          // or .to_string()

    owner.push_str(" Kumar");                 // a String can grow
    println!("plate {plate}, owner {owner}, model {model}");

    // What sits on the stack for each:
    println!("&str   = {} bytes (pointer + length)", size_of::<&str>());
    println!("String = {} bytes (pointer + length + capacity)", size_of::<String>());
    println!("owner: length {}, capacity {}", owner.len(), owner.capacity());
}
