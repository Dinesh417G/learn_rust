// Traits, 2026-12-07. Student's words: "traits are rules like every vehicle should have
// a horn, brake ... traits are default wiring".
struct Car   { name: String }          // struct = the vehicle itself: its own parts
struct Truck { name: String }

trait Rules {                          // trait = the rule book
    fn horn(&self);                    // rule: must have a horn (no wiring here)
    fn brake(&self) {                  // rule WITH default wiring: comes factory-fitted
        println!("brake: stop");
    }
}

impl Rules for Car {                   // impl = the workshop wiring for Car
    fn horn(&self) { println!("{}: beep", self.name); }
}                                      // brake not wired here -> Car gets the default

impl Rules for Truck {
    fn horn(&self)  { println!("{}: HOOONK", self.name); }
    fn brake(&self) { println!("{}: air brake hiss", self.name); } // own wiring
}

fn main() {
    let swift = Car   { name: "Swift".to_string() };
    let tata  = Truck { name: "Tata".to_string() };
    swift.horn();
    swift.brake();
    tata.horn();
    tata.brake();
}
