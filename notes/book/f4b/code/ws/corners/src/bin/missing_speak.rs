// corner: impl Animal without the speak the trait promises
trait Animal {
    fn speak(&self);
}

struct Cat;

impl Animal for Cat {}

fn main() {}
