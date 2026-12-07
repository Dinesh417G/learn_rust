// A &str cannot be changed.
fn main() {
    let plate = "TN02";
    plate.push_str("-AB");
    println!("{plate}");
}
