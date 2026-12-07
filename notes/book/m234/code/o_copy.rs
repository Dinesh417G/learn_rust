// Stack-only values (numbers, bool, char) are copied, not moved.
fn main() {
    let km1 = 120;
    let km2 = km1;
    println!("km1 = {km1}, km2 = {km2}");
}
