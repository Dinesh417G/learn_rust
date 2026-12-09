// corner: through &impl Animal only the Animal functions are visible
use std::fmt::Debug;
trait Animal: Debug {
    fn speak(&self);
}

#[derive(Debug)]
struct Cat;
impl Cat {
    fn purr(&self) { println!("purr"); }
}
impl Animal for Cat { fn speak(&self) { println!("Meow"); } }

fn speak_twice(animal: &impl Animal) {
    animal.speak();
    animal.purr();
}

fn main() {
    speak_twice(&Cat);
}
