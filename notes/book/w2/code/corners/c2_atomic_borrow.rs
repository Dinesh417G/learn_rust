// Slide "(2)": an AtomicU32 on main's stack, borrowed by spawned threads.
use std::{sync::atomic::AtomicU32, thread};

fn main() {
    let counter = AtomicU32::new(0);
    let mut handles = Vec::new();
    for _ in 0..8 {
        handles.push(thread::spawn(|| {
            for _ in 0..1_000_000 {
                counter.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            }
        }))
    }
    handles.into_iter().for_each(|h| h.join().unwrap());
}
