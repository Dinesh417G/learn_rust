// Giving a String to a function MOVES it there.
fn greet(s: String) {
    println!("Hello {s}");
}

fn main() {
    let name = "Hello".to_string();
    greet(name);
    greet(name);
}
