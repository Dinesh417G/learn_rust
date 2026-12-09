// 2.0: the slow prime finder from Foundations, three ways.
use rayon::prelude::*;
use std::time::Instant;

const MAX: u32 = 200_000;

fn is_prime(n: u32) -> bool {
    (2..=n / 2).all(|i| n % i != 0)
}

fn main() {
    let now = Instant::now();
    let mut count = 0;
    for n in 2..MAX {
        if is_prime(n) {
            count += 1;
        }
    }
    println!("imperative: {count} primes in {:.2} s", now.elapsed().as_secs_f64());

    let now = Instant::now();
    let count = (2..MAX).filter(|n| is_prime(*n)).count();
    println!("iterator:   {count} primes in {:.2} s", now.elapsed().as_secs_f64());

    let now = Instant::now();
    let count = (2..MAX).into_par_iter().filter(|n| is_prime(*n)).count();
    println!("rayon:      {count} primes in {:.2} s ({} threads)", now.elapsed().as_secs_f64(),
        rayon::current_num_threads());
}
