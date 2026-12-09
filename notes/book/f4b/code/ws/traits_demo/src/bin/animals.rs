// 2.4.7: a trait is a promise: every Animal can speak (and, by the rule after the colon, be debug-printed).
use std::fmt::Debug;

trait Animal: Debug {
    fn speak(&self);
}

#[derive(Debug)]
struct Cat;

#[derive(Debug)]
struct Dog;

impl Animal for Cat {
    fn speak(&self) {
        println!("Meow");
    }
}

impl Animal for Dog {
    fn speak(&self) {
        println!("Woof");
    }
}

// a parameter: anything that keeps the Animal promise
fn speak_twice(animal: &impl Animal) {
    animal.speak();
    animal.speak();
    println!("{animal:?}");
}

// a return type: some Animal, the caller does not learn which
fn make_animal() -> impl Animal {
    Cat
}

fn main() {
    let cat = Cat;
    cat.speak();
    let dog = Dog;
    dog.speak();
    speak_twice(&cat);
    let animal = make_animal();
    animal.speak();

    // cats and dogs in one Vec: each in its own Box, called through dyn
    let animals: Vec<Box<dyn Animal>> = vec![Box::new(Cat), Box::new(Dog)];
    animals.iter().for_each(|animal| animal.speak());
}
