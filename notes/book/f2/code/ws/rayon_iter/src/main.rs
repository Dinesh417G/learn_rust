// 2.19 Rayon: par_iter instead of iter, and the work is spread over every core.
use rayon::prelude::*;
use std::time::Instant;

// "The world's least efficient prime number detector"
fn is_prime(n: u32) -> bool {
    (2..=n / 2).into_par_iter().all(|i| n % i != 0)
}

fn main() {
    let numbers: Vec<u64> = (0..1_000_000).collect();
    let sum = numbers.par_iter().sum::<u64>();
    println!("sum of 0..1_000_000 = {sum}");

    for limit in [1_000u32, 100_000] {
        let now = Instant::now();
        let numbers: Vec<u32> = (0..limit).collect();
        let mut primes: Vec<&u32> = numbers.par_iter().filter(|n| is_prime(**n)).collect();
        primes.par_sort_unstable();
        let elapsed = now.elapsed().as_secs_f32();
        println!("below {limit}: found {} primes in {elapsed:.4} seconds, first five {:?}", primes.len(), &primes[..5]);
    }
    println!("threads in the global pool: {}", rayon::current_num_threads());
}
