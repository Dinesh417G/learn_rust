// clone: build a second car, heap bytes and all. Now both have one.
fn main() {
    let s1 = String::from("TN02 Swift");
    let s2 = s1.clone();
    println!("s1 = {s1}");
    println!("s2 = {s2}");
}
