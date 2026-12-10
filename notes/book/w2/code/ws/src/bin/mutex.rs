// Slide "Mutexes".
use std::sync::Mutex;

fn main() {
    let my_data: Mutex<String> = Mutex::new(String::from("Hello, World!"));
    std::thread::scope(|s| {
        for _ in 0..10 {
            s.spawn(|| {
                let mut lock = my_data.lock().unwrap();
                lock.push_str("!");
                println!("{}", lock);
            });
        }
    });
}
