// A moved-from variable is "uninitialized". If it is mut, give it a new value.
fn main() {
    let mut s1 = String::from("old Swift");
    let s2 = s1;
    s1 = String::from("new Swift");
    println!("s1 = {s1}, s2 = {s2}");
}
