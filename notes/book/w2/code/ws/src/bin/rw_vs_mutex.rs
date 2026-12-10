// Uncontested lock speed: std Mutex, std RwLock read, std RwLock write, parking_lot Mutex.
use std::hint::black_box;
use std::sync::{Mutex, RwLock};
use std::time::Instant;

const N: u32 = 10_000_000;

fn main() {
    let m = Mutex::new(0u64);
    let rw = RwLock::new(0u64);
    let pl = parking_lot::Mutex::new(0u64);
    for round in 1..=2 {
        let t = Instant::now();
        for _ in 0..N {
            *black_box(&m).lock().unwrap() += 1;
        }
        let a = t.elapsed();
        let t = Instant::now();
        let mut s = 0;
        for _ in 0..N {
            s += *black_box(&rw).read().unwrap();
        }
        black_box(s);
        let b = t.elapsed();
        let t = Instant::now();
        for _ in 0..N {
            *black_box(&rw).write().unwrap() += 1;
        }
        let c = t.elapsed();
        let t = Instant::now();
        for _ in 0..N {
            *black_box(&pl).lock() += 1;
        }
        let d = t.elapsed();
        let ns = |x: std::time::Duration| x.as_nanos() as f64 / N as f64;
        println!(
            "round {round}: Mutex lock {:.1} ns | RwLock read {:.1} ns | RwLock write {:.1} ns | parking_lot lock {:.1} ns",
            ns(a), ns(b), ns(c), ns(d)
        );
    }
}
