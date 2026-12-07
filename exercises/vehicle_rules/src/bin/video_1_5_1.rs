// ▶ 1.5.1 Structs + 1.5.2 Exercise H, retold from the Module 5 Review PDF (2026-12-07).

// 5.1 struct = your own data type: a vehicle and its parts. CapitalCamelCase. No inheritance.
struct Car {
    plate: String,
    fuel: u32,
}

// The impl block holds what a Car can do.
impl Car {
    // Associated function: no self, called on the TYPE with :: (Car::new). Usually the builder.
    fn new(plate: String) -> Self {   // Self = Car (5.2)
        Self { plate, fuel: 0 }       // shorthand: `plate` = `plate: plate`
    }
    // Method with &self: reads the car.
    fn report(&self) {
        println!("{} has {} l", self.plate, self.fuel);
    }
    // Method with &mut self: changes the car.
    fn refuel(&mut self, litres: u32) {
        self.fuel += litres;
    }
}

// 5.2 Exercise H (Polygon) as a truck: default in new, &mut to change, match on own state.
struct Truck {
    name: String,
    axles: u32,
}
impl Truck {
    fn new(name: String) -> Self {
        Self { name, axles: 2 }       // default value: every truck starts with 2 axles
    }
    fn add_axle(&mut self) {
        self.axles += 1;
    }
    fn class(&self) -> &str {
        match self.axles {            // match on the struct's own field
            2 => "light",
            3 => "medium",
            _ => "heavy",
        }
    }
}

fn main() {
    let mut swift = Car::new("TN01".to_string());
    swift.report();
    swift.refuel(30);
    swift.report();

    let mut tata = Truck::new("Tata".to_string());
    println!("{} has {} axles: {}", tata.name, tata.axles, tata.class());
    tata.add_axle();
    println!("{} has {} axles: {}", tata.name, tata.axles, tata.class());
}
