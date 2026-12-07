trait Brake {
    fn brake(&self) { println!("brake: stop"); }       // default wiring: a block, not a ;
}
struct Car;
struct Train;
impl Brake for Car {}                                   // takes the default
impl Brake for Train {
    fn brake(&self) { println!("brake: air brakes, 2 km"); } // own wiring overrides
}
fn main() {
    Car.brake();
    Train.brake();
}
