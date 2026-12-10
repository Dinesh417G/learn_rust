// The Go slide's data race, forced into Rust with `unsafe` (safe Rust will not build it).
use std::thread;

const LOOP_COUNTER: usize = 10_000;
const N_THREADS: usize = 100;
static mut COUNTER: usize = 0;

fn adder() {
    for _ in 0..LOOP_COUNTER {
        unsafe { COUNTER += 1 }
    }
}

fn main() {
    let handles: Vec<_> = (0..N_THREADS).map(|_| thread::spawn(adder)).collect();
    for h in handles {
        h.join().unwrap();
    }
    println!("{}", unsafe { *std::ptr::addr_of!(COUNTER) });
}
