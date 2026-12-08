// 3.3 the same yield, one thread only: it still looks like two at once.
async fn hello() {
    println!("Hello Tokio");
}

async fn ticker(id: u32) {
    for i in 0..10 {
        println!("ticker {id}: tick {i}");
        tokio::task::yield_now().await;
    }
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let _ = tokio::join!(
        tokio::spawn(hello()),
        tokio::spawn(ticker(1)),
        tokio::spawn(ticker(2)),
    );
    println!("Finished");
}
