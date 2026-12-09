// Lesson 2.22: two bounded channels in a circle. Each worker sends 3 messages to the other before
// it reads anything; capacity 1 each. A watchdog on the main thread reports whether they finish.
use crossbeam::channel::{self, RecvTimeoutError};
use std::{thread, time::Duration};

fn worker(name: &'static str, to_other: channel::Sender<u32>, from_other: channel::Receiver<u32>,
          done: channel::Sender<&'static str>) {
    for n in 1..=3 {
        println!("{name}: sending {n}");
        to_other.send(n).unwrap();
    }
    for n in from_other.iter().take(3) {
        println!("{name}: received {n}");
    }
    done.send(name).unwrap();
}

fn main() {
    let (a_tx, a_rx) = channel::bounded(1); // to Alice
    let (z_tx, z_rx) = channel::bounded(1); // to Zack
    let (done_tx, done_rx) = channel::unbounded();
    let d2 = done_tx.clone();
    thread::spawn(move || worker("alice", z_tx, a_rx, done_tx));
    thread::spawn(move || worker("zack", a_tx, z_rx, d2));
    for _ in 0..2 {
        match done_rx.recv_timeout(Duration::from_secs(2)) {
            Ok(name) => println!("main: {name} finished"),
            Err(RecvTimeoutError::Timeout) => {
                println!("main: nobody finished in 2 s - deadlock; both are blocked in send()");
                return;
            }
            Err(e) => println!("main: {e}"),
        }
    }
}
