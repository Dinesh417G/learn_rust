// corner: Animal now demands Debug; Cat has no derive
use std::fmt::Debug;
trait Animal: Debug {
    fn speak(&self);
}

struct Cat;

impl Animal for Cat {
    fn speak(&self) {
        println!("Meow");
    }
}

fn main() {}
