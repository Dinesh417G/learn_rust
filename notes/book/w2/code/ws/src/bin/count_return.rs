// Slide "(3) return a value", timed.
use std::thread;
use std::time::Instant;

fn main() {
    let start = Instant::now();
    let mut handles = Vec::new();
    for _ in 0..8 {
        handles.push(thread::spawn(|| {
            let mut thread_counter: u32 = 0;
            for _ in 0..1_000_000 {
                thread_counter += 1;
            }
            thread_counter
        }))
    }
    let counter: u32 = handles.into_iter().map(|h| h.join().unwrap()).sum();
    println!("{counter}");
    eprintln!("time: {:?}", start.elapsed());
}
