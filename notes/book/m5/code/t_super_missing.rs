trait Move { fn move_on(&self) { println!("moving"); } }
trait Tow: Move { fn tow(&self) { println!("towing"); } }

struct Pickup;
impl Tow for Pickup {}     // Tow, but no Move

fn main() {
    Pickup.tow();
}
