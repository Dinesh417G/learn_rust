struct Car {
    plate: String,
    fuel: u32,
}

fn main() {
    let bus = Car { plate: "TN02".to_string() };
    println!("{}", bus.plate);
}
