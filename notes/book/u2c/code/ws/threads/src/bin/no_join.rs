// Lesson 2.21: "If we don't remember to join child threads, they'll be terminated when the main
// thread exits."
use std::{thread, time::Duration};

fn main() {
    let _handle = thread::spawn(|| {
        for tick in 1..=5 {
            println!("child: tick {tick}");
            thread::sleep(Duration::from_millis(100));
        }
        println!("child: finished all 5 ticks");
    });
    thread::sleep(Duration::from_millis(250));
    println!("main: leaving without join");
}
