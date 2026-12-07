trait Horn {
    fn get_sound(&self) -> &str;
}
impl Horn for u8 {
    fn get_sound(&self) -> &str { "BYTE!" }
}
fn horn_test<T: Horn>(v: T) {
    println!("bay hears: {}", v.get_sound());
}
fn main() {
    horn_test(5);        // no suffix
}
