trait Move { fn move_on(&self) { println!("moving"); } }
trait Tow: Move { fn tow(&self) { println!("towing"); } }   // Tow needs Move first

struct Pickup;
impl Move for Pickup {}
impl Tow for Pickup {}

fn main() {
    Pickup.move_on();
    Pickup.tow();
}
