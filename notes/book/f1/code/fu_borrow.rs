// Fix 3: borrow. & = "use it, but it stays mine". &mut = "you may change it".
fn greet_borrow(s: &String) {
    println!("Hello {s}");
}

fn greet_borrow_mut(s: &mut String) {
    *s = format!("Hello {s}");    // * = reach through the borrow to the value
}

fn main() {
    let mut name = "Hello".to_string();
    greet_borrow(&name);
    greet_borrow(&name);
    greet_borrow_mut(&mut name);
    println!("{name}");
}
