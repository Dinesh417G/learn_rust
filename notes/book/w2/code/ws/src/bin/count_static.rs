// Slide "(3) static", plus a second call to show the count is shared between invocations.
use std::{sync::atomic::AtomicU32, thread};

fn count() -> u32 {
    static COUNTER: AtomicU32 = AtomicU32::new(0);
    let mut handles = Vec::new();
    for _ in 0..8 {
        handles.push(thread::spawn(|| {
            for _ in 0..1_000_000 {
                COUNTER.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            }
        }))
    }
    handles.into_iter().for_each(|h| h.join().unwrap());
    COUNTER.load(std::sync::atomic::Ordering::Relaxed)
}

fn main() {
    println!("first call:  {}", count());
    println!("second call: {}", count());
}
