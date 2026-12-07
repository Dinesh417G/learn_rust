#[derive(Clone, Copy)]            // opt in: allowed, u32 is Copy too
struct Car { fuel: u32 }
fn inspect(c: Car) {
    println!("inspected, {} l", c.fuel);
}
fn main() {
    let swift = Car { fuel: 40 };
    inspect(swift);    // the bay gets a photocopy
    inspect(swift);    // swift is still here
    let n = 7;         // numbers, floats, bools are Copy already
    let m = n;
    println!("n {n}, m {m}");
}
