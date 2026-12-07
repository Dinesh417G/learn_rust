// Lend, don't hand over. `&String` = a reference: the function borrows.
fn do_stuff(s: &String) {
    println!("workshop looks at {s}");
}

fn main() {
    let s1 = String::from("TN02 Swift");
    do_stuff(&s1);
    println!("still mine: {s1}");
}
