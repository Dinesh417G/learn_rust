// 2.4.5: interior mutability: the Mutex moves inside the type. Users see Arc<SharedData> only.
use std::sync::{Arc, Mutex};

struct SharedData {
    data: Mutex<String>,
}

impl SharedData {
    fn new(s: &str) -> Self {
        Self { data: Mutex::new(s.to_string()) }
    }

    fn add(&self, i: i32) {
        // &self, not &mut self: the lock is inside
        let mut lock = self.data.lock().unwrap();
        lock.push_str(&format!(" {i}"));
    }
}

fn main() {
    let my_shared = Arc::new(SharedData::new("Hello"));
    let mut threads = Vec::new();
    for i in 0..10 {
        let my_shared = my_shared.clone();
        threads.push(std::thread::spawn(move || my_shared.add(i)));
    }
    for t in threads {
        t.join().unwrap();
    }
    println!("{}", my_shared.data.lock().unwrap());
}
