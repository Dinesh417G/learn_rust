// 3.2 the macro with a parameter: one thread only.
async fn hello() {
    println!("Hello Tokio from thread {:?}", std::thread::current().name());
    let job = tokio::spawn(async {
        println!("a spawned job runs on {:?}", std::thread::current().name());
    });
    job.await.unwrap();
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    hello().await;
}
