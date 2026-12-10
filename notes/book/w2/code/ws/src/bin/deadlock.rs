// Slide "Deadlocks": lock the same Mutex twice on one thread. It builds; it never finishes.
use std::sync::Mutex;

fn main() {
    let my_data = Mutex::new(String::from("Hello, World!"));
    println!("taking the first lock");
    let _lock = my_data.lock().unwrap();
    println!("taking the second lock");
    let _lock2 = my_data.lock().unwrap();
    println!("never printed");
}
