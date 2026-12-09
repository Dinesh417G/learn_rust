// corner: an Rc sent into a thread
use std::rc::Rc;

fn main() {
    let shared = Rc::new(5);
    let c = shared.clone();
    std::thread::spawn(move || println!("{c}")).join().unwrap();
}
