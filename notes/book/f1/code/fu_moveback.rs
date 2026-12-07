// Fix 1: the function hands it back, and shadowing catches it.
fn greet(s: String) -> String {
    println!("Hello {s}");
    s
}

fn main() {
    let name = "Hello".to_string();
    let name = greet(name);
    let _name = greet(name);
}
