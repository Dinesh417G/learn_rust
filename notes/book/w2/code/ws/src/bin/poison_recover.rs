// std Mutex after a poisoning: the data is still there, into_inner() on the error gets the guard.
use std::sync::Mutex;

fn main() {
    static MY_DATA: Mutex<i32> = Mutex::new(42);
    let _ = std::thread::Builder::new()
        .name("recoater".into())
        .spawn(|| {
            let mut lock = MY_DATA.lock().unwrap();
            *lock += 1;
            panic!("recoater jammed");
        })
        .unwrap()
        .join();
    println!("is_poisoned: {}", MY_DATA.is_poisoned());
    let lock = MY_DATA.lock().unwrap_or_else(|e| e.into_inner());
    println!("value inside: {}", *lock);
}
