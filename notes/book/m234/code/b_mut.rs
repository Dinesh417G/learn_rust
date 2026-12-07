// &mut = a lend with permission to change. Both sides say mut.
fn do_stuff(s: &mut String) {
    s.insert_str(0, "Washed ");      // the dot reaches through the reference
}

fn main() {
    let mut s1 = String::from("TN02 Swift");
    do_stuff(&mut s1);
    println!("{s1}");
}
