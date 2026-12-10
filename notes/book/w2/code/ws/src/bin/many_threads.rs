// Herbert spawned about 30,000 threads on his Linux desktop. Here: 10,000, each with a 64 KiB stack.
use std::sync::{Arc, Barrier};
use std::thread;
use std::time::Instant;

fn main() {
    const N: usize = 10_000;
    let gate = Arc::new(Barrier::new(N + 1));
    let t = Instant::now();
    let mut handles = Vec::with_capacity(N);
    for i in 0..N {
        let gate = Arc::clone(&gate);
        let h = thread::Builder::new()
            .name(format!("worker-{i}"))
            .stack_size(64 * 1024)
            .spawn(move || {
                gate.wait();
            })
            .expect("spawn failed");
        handles.push(h);
    }
    let spawned = t.elapsed();
    println!("{N} threads alive at once, spawned in {} ms ({:.1} us each)", spawned.as_millis(), spawned.as_micros() as f64 / N as f64);
    gate.wait();
    for h in handles {
        h.join().unwrap();
    }
    println!("all joined after {} ms", t.elapsed().as_millis());
}
