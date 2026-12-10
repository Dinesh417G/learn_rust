// Rc (not Arc) sent into a thread.
use std::rc::Rc;

fn main() {
    let shared = Rc::new(5);
    let copy = Rc::clone(&shared);
    std::thread::spawn(move || println!("{copy}")).join().unwrap();
}
