use dashmap::DashMap;
use once_cell::sync::Lazy;
use std::time::Instant;

static SHARED_MAP: Lazy<DashMap<u32, u32>> = Lazy::new(DashMap::new);

fn main() {
    let start = Instant::now();
    for n in 0..100 {
        std::thread::spawn(move || {
            loop {
                if let Some(mut v) = SHARED_MAP.get_mut(&n) {
                    *v += 1;
                } else {
                    SHARED_MAP.insert(n, n);
                }
            }
        });
    }
    println!("100 threads spawned after {:.3} s", start.elapsed().as_secs_f64());
    for _ in 0..4 {
        std::thread::sleep(std::time::Duration::from_millis(500));
        let asked = start.elapsed().as_secs_f64();
        let n = SHARED_MAP.len();
        println!("asked at {asked:4.1} s, answer at {:4.1} s: {n} of 100 threads have counted", start.elapsed().as_secs_f64());
    }
}
