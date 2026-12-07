// ▶ 1.5.1 Structs, retold as vehicles from the captured video (2026-12-07).
// His order: other languages have classes, Rust has structs -> fields -> verbose
// instantiation -> impl block + associated fn `new` (Self) -> `::` and `.` -> methods
// (some form of self first) -> no struct inheritance: traits instead (next video).

// 1. The struct: keyword, CapitalCamelCase name, fields with their types.
//    Trailing comma after the last field is fine: adding a field later touches one line.
struct Car {
    plate: String,
    fuel: u32,
}

// 3. The impl block lives apart from the struct: the workshop next to the vehicle.
impl Car {
    // Associated function: no self ("class method" elsewhere). `new` = the builder with
    // default values. `Self` = sugar for `Car`, the idiomatic way.
    fn new(plate: String) -> Self {
        Self { plate, fuel: 0 }
    }
    // 5. Methods always take some form of self first.
    fn report(&self) {
        println!("{} has {} l", self.plate, self.fuel);
    }
    fn refuel(&mut self, litres: u32) {
        self.fuel += litres;
    }
}

fn main() {
    // 2. Without the builder: every field, every time (verbose).
    let bus = Car { plate: "TN02".to_string(), fuel: 50 };
    bus.report();

    // 4. `::` reaches into the type (like in `use`), `.` reaches into the value.
    let mut swift = Car::new("TN01".to_string());
    swift.report();
    swift.fuel = 5;          // set a field with dot syntax
    swift.refuel(30);        // call a method with dot syntax
    swift.report();
}
