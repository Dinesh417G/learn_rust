// Slide "Hiding Complexity with Interior Mutability": the caller never sees the Mutex.
use std::sync::Mutex;

struct MyComplexThing {
    data: Mutex<String>,
}

impl MyComplexThing {
    fn new() -> Self {
        MyComplexThing { data: Mutex::new(String::new()) }
    }

    fn do_something(&self) {
        let mut lock = self.data.lock().unwrap();
        lock.push_str("!");
    }

    fn show(&self) -> String {
        self.data.lock().unwrap().clone()
    }
}

fn main() {
    let thing = MyComplexThing::new(); // not `mut`
    std::thread::scope(|s| {
        for _ in 0..10 {
            s.spawn(|| thing.do_something());
        }
    });
    println!("{:?}", thing.show());
}
