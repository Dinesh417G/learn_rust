// RefCell (single-thread interior mutability) shared with scoped threads.
use std::cell::RefCell;

fn main() {
    let data = RefCell::new(String::from("Hello"));
    std::thread::scope(|s| {
        s.spawn(|| data.borrow_mut().push_str("!"));
    });
}
