// Passing a String to a function moves it into the function.
fn do_stuff(s: String) {
    println!("workshop got {s}");
}

fn main() {
    let s1 = String::from("TN02 Swift");
    do_stuff(s1);
    println!("{s1}");
}
