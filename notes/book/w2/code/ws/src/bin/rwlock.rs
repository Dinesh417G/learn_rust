// Many readers at once, or one writer. Each reader holds its read lock 300 ms.
use std::sync::RwLock;
use std::thread;
use std::time::{Duration, Instant};

fn main() {
    let start = Instant::now();
    let ms = || start.elapsed().as_millis();
    let layer = RwLock::new(1u32);
    thread::scope(|s| {
        for r in 1..=3 {
            let (layer, ms) = (&layer, &ms);
            s.spawn(move || {
                let g = layer.read().unwrap();
                println!("{:>4} ms  reader {r} reads layer {}", ms(), *g);
                thread::sleep(Duration::from_millis(300));
                println!("{:>4} ms  reader {r} lets go", ms());
            });
        }
        thread::sleep(Duration::from_millis(50));
        println!("{:>4} ms  writer asks for the write lock", ms());
        let mut w = layer.write().unwrap();
        *w += 1;
        println!("{:>4} ms  writer sets layer {}", ms(), *w);
    });
}
