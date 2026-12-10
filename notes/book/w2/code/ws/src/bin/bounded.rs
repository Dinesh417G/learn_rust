// Slide "Channel Safety": a bounded channel blocks the sender when it is full (back pressure).
use std::sync::mpsc::sync_channel;
use std::thread;
use std::time::{Duration, Instant};

fn main() {
    let start = Instant::now();
    let ms = move || start.elapsed().as_millis();
    let (tx, rx) = sync_channel::<u32>(2);
    let producer = thread::spawn(move || {
        for layer in 1..=5 {
            tx.send(layer).unwrap();
            println!("{:>4} ms  sent layer {layer}", ms());
        }
    });
    for _ in 0..5 {
        thread::sleep(Duration::from_millis(100));
        println!("{:>4} ms      took layer {}", ms(), rx.recv().unwrap());
    }
    producer.join().unwrap();
}
