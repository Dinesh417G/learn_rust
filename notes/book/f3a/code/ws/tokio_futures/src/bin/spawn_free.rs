// 3.3 spawn without waiting: the ticker is sent off, main carries on.
async fn hello() {
    println!("Hello Tokio");
}

async fn ticker() {
    for i in 0..10 {
        println!("tick {i}");
    }
}

#[tokio::main]
async fn main() {
    tokio::spawn(ticker()); // nobody waits for this card
    hello().await;
}
