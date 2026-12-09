// Lesson 2.22: the standard library's channel still exists. Since Rust 1.67 it runs on code from
// crossbeam-channel, with the same API as before: one receiver only (mpsc = multi-producer,
// single-consumer).
use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();
    let tx2 = tx.clone();
    let a = thread::spawn(move || tx.send("from A").unwrap());
    let b = thread::spawn(move || tx2.send("from B").unwrap());
    a.join().unwrap();
    b.join().unwrap();
    let mut got: Vec<&str> = rx.iter().collect();
    got.sort();
    println!("{got:?}");
}
