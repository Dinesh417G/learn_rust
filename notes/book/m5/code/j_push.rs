fn main() {
    let car = "swift".to_string();
    let truck = "tata".to_string();
    let mut depot = Vec::new();      // the type Vec<String> is worked out by the compiler
    depot.push(car);
    depot.push(truck);
    println!("{:?}", depot);
}
