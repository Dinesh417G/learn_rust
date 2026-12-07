// Student's questions, 2026-12-07 (video 1.5.3): "why trait he is says we can easily do this
// insted" (plain `impl RedFox`) and "once we have a trait invloved we can start using generic
// function what that means?"
// Without the trait, `fn horn_test(v: Car)` takes Car only: horn_test(Truck) is E0308.
struct Car;
struct Truck;
struct Bike;   // wired to the Horn rule on line 14 (without it: E0277)

trait Horn {                                   // the shared rule
    fn get_sound(&self) -> &str;
}
impl Horn for Car   { fn get_sound(&self) -> &str { "beep" } }
impl Horn for Truck { fn get_sound(&self) -> &str { "HOOONK" } }
impl Horn for Bike  { fn get_sound(&self) -> &str { "ring ring" } }   // Bike wired 12-07

// generic function = ONE test bay for every vehicle type.
// <T: Horn> : T = any vehicle type, ": Horn" = only if it keeps the Horn rule.
fn horn_test<T: Horn>(v: T) {
    println!("bay hears: {}", v.get_sound());
}

fn main() {
    horn_test(Car);
    horn_test(Truck);
    horn_test(Bike);   // before its impl line: E0277 `Bike: Horn` is not satisfied
}
