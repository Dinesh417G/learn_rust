// 3.3 the same send-off, but each tick takes a moment: main does not wait for it.
use std::time::Duration;

async fn hello() {
    println!("Hello Tokio");
}

async fn ticker() {
    for i in 0..10 {
        println!("tick {i}");
        tokio::time::sleep(Duration::from_millis(100)).await;
    }
}

#[tokio::main]
async fn main() {
    tokio::spawn(ticker()); // nobody waits for this card
    hello().await;
    tokio::time::sleep(Duration::from_millis(250)).await; // main works a little longer, then ends
    println!("main is done");
}
