struct Car {
    plate: String,
    fuel: u32,
}

impl Car {
    // Associated function: no self. The factory gate that builds a new car.
    fn new(plate: String) -> Self {
        Self { plate, fuel: 0 }     // Self = Car; `plate` = `plate: plate`
    }
    // Methods: switches on a car that already exists.
    fn report(&self) {                       // &self: only looks
        println!("{} has {} l", self.plate, self.fuel);
    }
    fn refuel(&mut self, litres: u32) {      // &mut self: changes the car
        self.fuel += litres;
    }
}

fn main() {
    let mut swift = Car::new("TN01".to_string()); // :: into the type
    swift.report();                                // .  into the car
    swift.fuel = 5;
    swift.refuel(30);
    swift.report();
}
