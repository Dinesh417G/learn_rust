// The poisoning program with parking_lot's Mutex: no poisoning, lock() gives the guard directly.
use parking_lot::Mutex;

fn main() {
    static MY_DATA: Mutex<i32> = Mutex::new(42);
    let _ = std::thread::spawn(|| {
        let _lock = MY_DATA.lock();
        panic!();
    })
    .join();
    let lock = MY_DATA.lock();
    println!("{}", *lock);
}
