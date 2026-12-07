// The function wants to change it, but the caller only lent it read-only.
fn greet_borrow_mut(s: &mut String) {
    *s = format!("Hello {s}");
}

fn main() {
    let mut name = "Hello".to_string();
    greet_borrow_mut(&name);
    println!("{name}");
}
