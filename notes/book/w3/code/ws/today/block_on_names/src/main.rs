// tokio_block_on (the course) with one question added: on which thread does each part run?
use std::sync::atomic::{AtomicUsize, Ordering};
use tokio::runtime;

fn here() -> String {
    std::thread::current().name().unwrap_or("(no name)").to_string()
}

async fn hello() {
    println!("hello() runs on thread: {}", here());
    let spawned = tokio::spawn(async { here() }).await.unwrap();
    println!("a spawned task runs on:  {spawned}");
}

fn thread_namer() -> String {
    static ATOMIC_ID: AtomicUsize = AtomicUsize::new(0);
    let id = ATOMIC_ID.fetch_add(1, Ordering::SeqCst);
    format!("my-pool-{id}")
}

fn main() {
    let rt = runtime::Builder::new_multi_thread()
        .worker_threads(4)
        .thread_name_fn(thread_namer)
        .enable_all()
        .build()
        .unwrap();
    rt.block_on(hello());
    println!("workers in this runtime: {}", rt.metrics().num_workers());

    let default_rt = runtime::Builder::new_multi_thread().enable_all().build().unwrap();
    println!("workers when you set nothing: {} (cores: {})",
             default_rt.metrics().num_workers(),
             std::thread::available_parallelism().unwrap());
}
