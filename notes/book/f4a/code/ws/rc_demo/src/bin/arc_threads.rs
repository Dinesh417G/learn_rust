// 2.4.5: the same across threads needs Arc (the count is an atomic).
use std::sync::Arc;

#[derive(Debug)]
struct Droppable(i32);

impl Drop for Droppable {
    fn drop(&mut self) {
        println!("Dropping {}", self.0);
    }
}

fn main() {
    let my_shared = Arc::new(Droppable(1));
    let mut threads = Vec::new();
    for _ in 0..10 {
        let my_clone = my_shared.clone();
        threads.push(std::thread::spawn(move || {
            println!("{my_clone:?}");
        }));
    }
    for t in threads {
        t.join().unwrap();
    }
    println!("owners left: {}", Arc::strong_count(&my_shared));
    println!("Application exit");
}
