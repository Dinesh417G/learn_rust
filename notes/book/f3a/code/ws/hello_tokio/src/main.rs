// 3.2 the easy way that people use: the tokio::main macro does the building.
async fn hello() {
    println!("Hello Tokio from thread {:?}", std::thread::current().name());
    let job = tokio::spawn(async {
        println!("a spawned job runs on {:?}", std::thread::current().name());
    });
    job.await.unwrap();
}

#[tokio::main]
async fn main() {
    hello().await;
}
