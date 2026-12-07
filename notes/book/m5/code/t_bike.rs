trait Horn {
    fn get_sound(&self) -> &str;
}
struct Bike;                 // no Horn wiring
fn horn_test<T: Horn>(v: T) {
    println!("bay hears: {}", v.get_sound());
}
fn main() {
    horn_test(Bike);
}
