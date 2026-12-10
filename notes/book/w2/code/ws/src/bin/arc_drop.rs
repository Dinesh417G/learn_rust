// Slide "Arcs - Reference Counting", plus the count printed along the way.
use std::sync::Arc;
use std::thread::JoinHandle;

struct MyDrop(i32);

impl Drop for MyDrop {
    fn drop(&mut self) {
        println!("Dropping: {}", self.0);
    }
}

fn main() {
    let my_shared = Arc::new(MyDrop(1));
    let mut handles: Vec<JoinHandle<()>> = Vec::new();
    for n in 0..10 {
        let my_shared = Arc::clone(&my_shared);
        let handle = std::thread::spawn(move || {
            println!("Thread {n}: {}", my_shared.0);
        });
        handles.push(handle);
    }
    println!("count after 10 clones (threads may already be done): {}", Arc::strong_count(&my_shared));
    handles.into_iter().for_each(|h| h.join().unwrap());
    println!("count after the joins: {}", Arc::strong_count(&my_shared));
    println!("main ends");
}
