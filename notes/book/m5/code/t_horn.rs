// The rule book: anything that wants to be a "Horn" must have get_sound.
trait Horn {
    fn get_sound(&self) -> &str;
}

struct Car;
struct Truck;

impl Horn for Car {                      // Car's wiring for the rule
    fn get_sound(&self) -> &str { "beep" }
}
impl Horn for Truck {                    // Truck's own wiring
    fn get_sound(&self) -> &str { "HOOONK" }
}

// One test bay for every vehicle that keeps the Horn rule (a generic function).
fn horn_test<T: Horn>(v: T) {
    println!("bay hears: {}", v.get_sound());
}

fn main() {
    horn_test(Car);
    horn_test(Truck);
}
