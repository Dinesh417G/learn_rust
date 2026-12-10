// Slide "Using Arc: When Cloning is Too Expensive": clone a 100 MB buffer vs clone an Arc to it.
use std::hint::black_box;
use std::sync::Arc;
use std::time::Instant;

fn main() {
    let big: Vec<u8> = vec![7; 100 * 1024 * 1024];
    let t = Instant::now();
    let copy = black_box(&big).clone();
    println!("Vec clone (100 MB):  {:>12.1} us", t.elapsed().as_nanos() as f64 / 1000.0);
    drop(copy);

    let shared = Arc::new(big);
    const N: u32 = 10_000_000;
    let t = Instant::now();
    for _ in 0..N {
        let c = Arc::clone(black_box(&shared));
        black_box(&c);
    }
    println!("Arc clone + drop:    {:>12.1} ns each", t.elapsed().as_nanos() as f64 / N as f64);
    println!("size of an Arc on the stack: {} bytes", std::mem::size_of::<Arc<Vec<u8>>>());
}
