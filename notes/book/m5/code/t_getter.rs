// Traits cannot hold fields. The workaround: a getter (and setter) in the rule.
trait Tank {
    fn fuel(&self) -> u32;                 // getter
    fn set_fuel(&mut self, litres: u32);   // setter
}
struct Car { litres: u32 }
impl Tank for Car {
    fn fuel(&self) -> u32 { self.litres }
    fn set_fuel(&mut self, litres: u32) { self.litres = litres; }
}
fn main() {
    let mut swift = Car { litres: 10 };
    swift.set_fuel(45);
    println!("gauge reads {} l", swift.fuel());
}
