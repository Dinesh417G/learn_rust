// corner: changing data through an Arc with no lock
use std::sync::Arc;

fn main() {
    let shared = Arc::new(String::from("Hello"));
    let c = shared.clone();
    std::thread::spawn(move || c.push_str(" World")).join().unwrap();
}
