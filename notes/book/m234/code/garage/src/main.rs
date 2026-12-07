// main.rs: the garage PROGRAM (binary). It uses the library like any other package.
use garage::brakes;
use garage::engine;                 // for functions: bring the MODULE in, call through it
use garage::lights::{self, indicator};
use std::collections::HashMap;      // std = the standard library (say "standard")

fn main() {
    println!("{}", garage::welcome());          // absolute path: package name :: item
    println!("{}", engine::start());
    println!("{}", engine::check());
    println!("{}", brakes::test());
    println!("{}", lights::on());
    println!("{}", indicator::blink());

    let mut bays: HashMap<&str, u32> = HashMap::new();
    bays.insert("TN01", 1);
    println!("bays {:?}", bays);

    let dice: u8 = rand::random();              // from the rand package (crates.io)
    println!("random byte from rand: {dice}");
}
