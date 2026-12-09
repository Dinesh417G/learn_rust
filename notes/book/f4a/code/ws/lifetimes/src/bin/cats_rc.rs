// 2.4.6: his advice: share the cats with Rc (and RefCell to change them). No lifetimes at all.
use std::cell::RefCell;
use std::rc::Rc;

struct Cat(String);

struct CatFeeder {
    cat: Rc<RefCell<Cat>>,
}

impl CatFeeder {
    fn feed(&self) {
        let mut cat = self.cat.borrow_mut();
        cat.0 = format!("{} (purring)", cat.0);
    }
}

fn main() {
    let mut cats = vec![
        Rc::new(RefCell::new(Cat("Frodo".to_string()))),
        Rc::new(RefCell::new(Cat("Bilbo".to_string()))),
    ];
    let feeders: Vec<CatFeeder> = cats.iter().map(|c| CatFeeder { cat: c.clone() }).collect();

    cats.remove(0); // take Frodo off the list: the feeder still holds him
    for feeder in feeders.iter() {
        feeder.feed();
    }
    for feeder in feeders.iter() {
        println!("{} (owners {})", feeder.cat.borrow().0, Rc::strong_count(&feeder.cat));
    }
    println!("cats left on the list: {}", cats.len());
}
