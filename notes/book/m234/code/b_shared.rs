// Many read-only lends at the same time: fine.
fn main() {
    let car = String::from("TN02 Swift");
    let a = &car;
    let b = &car;
    let c = &car;
    println!("{a} | {b} | {c}");
}
