struct Car { fuel: u32 }
impl Car {
    fn refuel(&mut self, litres: u32) { self.fuel += litres; }
}
fn main() {
    let swift = Car { fuel: 0 };   // no `mut`
    swift.refuel(30);
}
