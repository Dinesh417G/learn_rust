struct Car { fuel: u32 }          // no Copy
fn inspect(c: Car) {
    println!("inspected, {} l", c.fuel);
}
fn main() {
    let swift = Car { fuel: 40 };
    inspect(swift);    // the car itself drives into the bay
    inspect(swift);    // and again?
}
