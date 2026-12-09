// corner: impl Animal as the type of a variable
use std::fmt::Debug;
trait Animal: Debug {
    fn speak(&self);
}

#[derive(Debug)]
struct Cat;
#[derive(Debug)]
struct Dog;
impl Animal for Cat { fn speak(&self) { println!("Meow"); } }
impl Animal for Dog { fn speak(&self) { println!("Woof"); } }

fn main() {
    let animals: Vec<impl Animal> = vec![Cat, Dog];
}
