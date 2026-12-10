// Slide "Mutex Poisoning".
use std::sync::Mutex;

fn main() {
    static MY_DATA: Mutex<i32> = Mutex::new(42);
    let _ = std::thread::spawn(|| {
        let lock = MY_DATA.lock().unwrap();
        panic!();
    })
    .join();
    let lock = MY_DATA.lock();
    println!("{lock:?}");
}
