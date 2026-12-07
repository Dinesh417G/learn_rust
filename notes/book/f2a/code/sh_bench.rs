use std::sync::atomic::{AtomicI32, Ordering};
use std::sync::Mutex;
use std::time::Instant;

static ATOMIC: AtomicI32 = AtomicI32::new(0);
static LOCKED: Mutex<i32> = Mutex::new(0);

fn run(name: &str, work: fn()) {
    let start = Instant::now();
    let handles: Vec<_> = (0..1000).map(|_| std::thread::spawn(work)).collect();
    handles.into_iter().for_each(|h| h.join().unwrap());
    println!("{name:7} {:.3} s", start.elapsed().as_secs_f64());
}

fn main() {
    run("atomic", || for _ in 0..1_100 { ATOMIC.fetch_add(1, Ordering::Relaxed); });
    run("mutex", || for _ in 0..1_100 { *LOCKED.lock().unwrap() += 1; });
    println!("atomic = {}, mutex = {}", ATOMIC.load(Ordering::Relaxed), LOCKED.lock().unwrap());
}
