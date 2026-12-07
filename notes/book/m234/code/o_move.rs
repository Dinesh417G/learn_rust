// One owner. `let s2 = s1;` hands the car over: a move, not a copy.
fn main() {
    let s1 = String::from("TN02 Swift");
    let s2 = s1;
    println!("{s2}");
    println!("{s1}");
}
