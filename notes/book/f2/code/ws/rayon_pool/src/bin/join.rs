// 2.20 join: exactly two jobs, run side by side; returns when both are done.
fn test() {
    println!("test");
}

fn main() {
    let pool = rayon::ThreadPoolBuilder::new().num_threads(4).build().unwrap();
    pool.join(test, test);
    println!("both finished");
}
