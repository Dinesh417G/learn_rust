// 2.4.7: finding out the concrete type again: Any and downcast_ref (a guessing game).
use std::any::Any;

trait DowncastableAnimal {
    fn speak(&self) {
        println!("No idea"); // a default: types may keep it
    }
    fn as_any(&self) -> &dyn Any;
}

struct Cat;
struct Tortoise;

impl DowncastableAnimal for Cat {
    fn speak(&self) {
        println!("Meow");
    }
    fn as_any(&self) -> &dyn Any {
        self
    }
}

impl DowncastableAnimal for Tortoise {
    fn as_any(&self) -> &dyn Any {
        self
    }
}

fn main() {
    let more_animals: Vec<Box<dyn DowncastableAnimal>> = vec![Box::new(Cat), Box::new(Tortoise)];
    for animal in more_animals.iter() {
        animal.speak();
        if let Some(_t) = animal.as_any().downcast_ref::<Tortoise>() {
            println!("I'm a tortoise");
        } else {
            println!("not a tortoise");
        }
    }
}
