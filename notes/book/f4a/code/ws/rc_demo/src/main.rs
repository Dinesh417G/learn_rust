// 2.4.5: one Droppable, many owners. Rc counts them; the last one out drops it.
use std::rc::Rc;

#[derive(Debug)]
struct Droppable(i32);

impl Droppable {
    fn new(n: i32) -> Self {
        println!("Constructing {n}");
        Self(n)
    }
}

impl Drop for Droppable {
    fn drop(&mut self) {
        println!("Dropping {}", self.0);
    }
}

fn move_me(x: Rc<Droppable>) {
    println!("Moved {} (owners now {})", x.0, Rc::strong_count(&x));
}

fn main() {
    let my_shared = Rc::new(Droppable::new(1));
    println!("owners: {}", Rc::strong_count(&my_shared));
    {
        let _x = my_shared.clone();
        let _y = my_shared.clone();
        let _z = my_shared.clone();
        println!("owners in the scope: {}", Rc::strong_count(&my_shared));
    }
    println!("owners after the scope: {}", Rc::strong_count(&my_shared));
    move_me(my_shared.clone());
    println!("{my_shared:?}");
    println!("Application exit");
}
