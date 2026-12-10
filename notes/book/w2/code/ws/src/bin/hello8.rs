// The C++ slide's program, written in Rust: 8 threads each print one line.
use std::thread;

fn main() {
    let mut handles = Vec::new();
    for i in 0..8 {
        handles.push(thread::spawn(move || println!("Hello World{i}")));
    }
    for h in handles {
        h.join().unwrap();
    }
}
