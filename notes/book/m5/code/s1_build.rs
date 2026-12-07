struct Car {
    plate: String,
    fuel: u32,      // a comma after the last field is allowed
}

fn main() {
    // Building by hand: every field, every value.
    let bus = Car { plate: "TN02".to_string(), fuel: 50 };
    println!("{} has {} l", bus.plate, bus.fuel);
}
