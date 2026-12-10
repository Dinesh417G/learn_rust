// Slide "std::thread and Lifetimes (1)": eight threads add to one plain `mut` counter.
use std::thread;

fn main() {
    let mut counter = 0;
    let mut handles = Vec::new();
    for _ in 0..8 {
        handles.push(thread::spawn(|| {
            for _ in 0..1_000_000 {
                counter += 1;
            }
        }))
    }
    handles.into_iter().for_each(|h| h.join().unwrap());
}
