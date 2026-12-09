// Lesson 2.21: "if you split your program into two threads running on two CPU cores, theoretically,
// it can run twice as fast". A CPU-bound job done once on one thread, then split over two.
use std::hint::black_box;
use std::thread;
use std::time::Instant;

fn busy(from: u64, to: u64) -> u64 {
    (from..to).map(|n| black_box(n % 7)).sum()
}

fn main() {
    const N: u64 = 400_000_000;
    println!("logical CPUs here: {}", thread::available_parallelism().unwrap());

    let t = Instant::now();
    let one = busy(0, N);
    println!("one thread : sum {one} in {:.2} s", t.elapsed().as_secs_f64());

    let t = Instant::now();
    let a = thread::spawn(|| busy(0, N / 2));
    let b = thread::spawn(|| busy(N / 2, N));
    let two = a.join().unwrap() + b.join().unwrap();
    println!("two threads: sum {two} in {:.2} s", t.elapsed().as_secs_f64());
}
