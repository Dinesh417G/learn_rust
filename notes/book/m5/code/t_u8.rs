trait Horn {
    fn get_sound(&self) -> &str;
}
// Our rule on a type we did not write: u8, a single byte.
impl Horn for u8 {
    fn get_sound(&self) -> &str { "BYTE!" }
}
fn horn_test<T: Horn>(v: T) {
    println!("bay hears: {}", v.get_sound());
}
fn main() {
    horn_test(5_u8);     // the suffix says: this 5 is a u8
}
