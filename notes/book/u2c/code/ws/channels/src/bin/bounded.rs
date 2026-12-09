// Lesson 2.22: a bounded channel applies back pressure. Capacity 2, a fast cook, a slow waiter.
use crossbeam::channel;
use std::{thread, time::{Duration, Instant}};

fn main() {
    let start = Instant::now();
    let ms = move || start.elapsed().as_millis();
    let (tx, rx) = channel::bounded(2);
    let cook = thread::spawn(move || {
        for plate in 1..=5 {
            println!("{:>4} ms  cook: plate {plate} ready, putting it on the pass", ms());
            tx.send(plate).unwrap(); // blocks while the pass holds 2 plates
        }
        println!("{:>4} ms  cook: done", ms());
    });
    for plate in rx {
        thread::sleep(Duration::from_millis(300)); // the waiter is slow
        println!("{:>4} ms  waiter: served plate {plate}", ms());
    }
    cook.join().unwrap();
}
