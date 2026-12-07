// Fix 2: clone = a complete deep copy goes in; the original stays.
fn greet(s: String) {
    println!("Hello {s}");
}

fn main() {
    let name = "Hello".to_string();
    greet(name.clone());
    greet(name.clone());
    println!("still mine: {name}");
}
