// One way out: the function hands it back. Works, but clumsy.
fn do_stuff(s: String) -> String {
    println!("workshop got {s}");
    s
}

fn main() {
    let mut s1 = String::from("TN02 Swift");
    s1 = do_stuff(s1);
    println!("back home: {s1}");
}
