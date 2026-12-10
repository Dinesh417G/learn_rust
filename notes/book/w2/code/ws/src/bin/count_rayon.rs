// Slide "Counting with Rayon", timed.
use rayon::prelude::*;
use std::time::Instant;

fn counter() -> u32 {
    let mut counter: u32 = 0;
    for _ in 0..1_000_000 {
        counter += 1;
    }
    counter
}

fn main() {
    let start = Instant::now();
    let range: Vec<u32> = (0..8).collect();
    let counter: u32 = range.par_iter().map(|_| counter()).sum();
    println!("{counter}");
    eprintln!("time: {:?}", start.elapsed());
}
