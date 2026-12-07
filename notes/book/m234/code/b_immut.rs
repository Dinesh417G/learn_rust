// A plain & is read-only, even when the variable itself is mut.
fn do_stuff(s: &String) {
    s.insert_str(0, "Washed ");
}

fn main() {
    let mut s1 = String::from("TN02 Swift");
    do_stuff(&s1);
    println!("{s1}");
}
