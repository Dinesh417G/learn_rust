// 3.2 the knobs: many worker threads, their names, their stack size.
use tokio::runtime;

async fn hello() {
    println!("Hello Tokio from thread {:?}", std::thread::current().name());
    let job = tokio::spawn(async {
        println!("a spawned job runs on {:?}", std::thread::current().name());
    });
    job.await.unwrap();
}

fn main() {
    let rt = runtime::Builder::new_multi_thread()
        .enable_all()
        .worker_threads(4)
        .thread_name("yard-worker")
        .thread_stack_size(3 * 1024 * 1024)
        .build()
        .unwrap();
    rt.block_on(hello());
}
