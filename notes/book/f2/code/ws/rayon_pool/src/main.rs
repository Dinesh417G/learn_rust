// 2.20 A Rayon pool of exactly 4 threads, a task spawned into it, and a scope inside it.
fn main() {
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(4)
        .build()
        .unwrap();

    pool.spawn(|| println!("Hello from pooled thread"));

    pool.scope(|scope| {
        for n in 0..20 {
            scope.spawn(move |_| {
                println!("Hello from scoped thread {n}");
            });
        }
    });

    println!("Hello from main thread");
}
