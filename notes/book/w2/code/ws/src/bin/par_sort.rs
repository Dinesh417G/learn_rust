// Herbert's warning: par_sort of a million u64 was slower than the plain sort. Today, on this PC:
use rayon::prelude::*;
use std::time::Instant;

fn data(n: usize) -> Vec<u64> {
    let mut x: u64 = 0x2545F4914F6CDD1D;
    (0..n)
        .map(|_| {
            x ^= x << 13;
            x ^= x >> 7;
            x ^= x << 17;
            x
        })
        .collect()
}

fn main() {
    println!("threads in Rayon's pool: {}", rayon::current_num_threads());
    for n in [10_000usize, 1_000_000, 10_000_000] {
        for round in 1..=2 {
            let mut a = data(n);
            let mut b = a.clone();
            let t = Instant::now();
            a.sort();
            let plain = t.elapsed();
            let t = Instant::now();
            b.par_sort();
            let par = t.elapsed();
            assert_eq!(a, b);
            println!("{n:>10} u64, round {round}: sort {:>9.2} ms | par_sort {:>9.2} ms", plain.as_secs_f64() * 1e3, par.as_secs_f64() * 1e3);
        }
    }
}
