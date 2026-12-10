// Slide "Scoped threads", timed.
use std::{sync::atomic::AtomicU32, thread};
use std::time::Instant;

fn main() {
    let start = Instant::now();
    let counter: AtomicU32 = AtomicU32::new(0);
    thread::scope(|scope| {
        for _ in 0..8 {
            scope.spawn(|| {
                for _ in 0..1_000_000 {
                    counter.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                }
            });
        }
    });
    println!("{}", counter.load(std::sync::atomic::Ordering::Relaxed));
    eprintln!("time: {:?}", start.elapsed());
}
