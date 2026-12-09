// corner: Arc around a RefCell, sent into a thread
use std::cell::RefCell;
use std::sync::Arc;

fn main() {
    let shared = Arc::new(RefCell::new(String::from("Hello")));
    let c = shared.clone();
    std::thread::spawn(move || c.borrow_mut().push_str(" World")).join().unwrap();
}
