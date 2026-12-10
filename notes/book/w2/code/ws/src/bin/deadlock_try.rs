// The same double lock with try_lock: it answers at once instead of hanging.
use std::sync::Mutex;

fn main() {
    let my_data = Mutex::new(String::from("Hello, World!"));
    let _lock = my_data.lock().unwrap();
    match my_data.try_lock() {
        Ok(_) => println!("got it twice"),
        Err(e) => println!("try_lock: {e:?} ({e})"),
    }
}
