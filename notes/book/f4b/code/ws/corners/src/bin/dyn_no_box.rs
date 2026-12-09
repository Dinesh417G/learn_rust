// corner: dyn Animal straight in a Vec, no Box
use std::fmt::Debug;
trait Animal: Debug {
    fn speak(&self);
}

#[derive(Debug)]
struct Cat;
impl Animal for Cat { fn speak(&self) { println!("Meow"); } }

fn main() {
    let animals: Vec<dyn Animal> = Vec::new();
}
