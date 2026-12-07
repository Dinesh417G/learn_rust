// ▶ 1.5.3 Traits, the whole video retold as a vehicle depot (2026-12-07, student's request:
// "reframe it in way that i can learn like the car example"). Numbers = the video's order.

// 1. TRAIT = rule book. Says WHAT a vehicle must do, not how.
trait Horn {
    fn get_sound(&self) -> &str;
}

// 8. Parts (fuel) live in the struct. A rule book cannot hold a tank, only ask for a button.
#[derive(Clone, Copy)] // 4. opt in to Copy: allowed because u32 is Copy too
struct Car {
    fuel: u32,
}

impl Horn for Car {
    fn get_sound(&self) -> &str { "beep" }
}

// 2. GENERIC FN = one test bay for every vehicle that keeps the Horn rule.
fn horn_test<T: Horn>(v: T) {
    println!("bay hears: {}", v.get_sound());
}

// 3. Your rule on a type from somewhere else, even a built-in number.
impl Horn for u8 {
    fn get_sound(&self) -> &str { "BYTE!" }
}

// 6. Rule needs rule: no Tow licence without the Drive licence.
trait Drive {
    fn drive(&self) { println!("driving"); }   // 7. default wiring
}
trait Tow: Drive {
    fn tow(&self) { println!("towing"); }      // 7. default wiring
}
trait Tip {
    fn tip(&self) { println!("tipping the load"); }
}

// 5. Composition: each vehicle picks its own set of rules.
struct Pickup;
impl Drive for Pickup {}
impl Tow for Pickup {}           // Pickup: Drive + Tow

struct Tipper;
impl Drive for Tipper {}
impl Tow for Tipper {}
impl Tip for Tipper {
    fn tip(&self) { println!("tipper: hydraulic tip"); } // 7. own wiring beats the default
}

fn main() {
    let swift = Car { fuel: 40 };
    horn_test(swift);          // 4. Car is Copy: the bay gets a photocopy
    horn_test(swift);          //    so swift is still here
    println!("swift fuel {} l", swift.fuel);
    horn_test(5_u8);           // 3. 5_u8 = "5, as a u8"

    Pickup.drive();
    Pickup.tow();
    Tipper.tow();
    Tipper.tip();
}
