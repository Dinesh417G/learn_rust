// 3.3 two tickers and hello spawned together, no yield: each ticker talks in one block.
async fn hello() {
    println!("Hello Tokio");
}

async fn ticker(id: u32) {
    for i in 0..10 {
        println!("ticker {id}: tick {i}");
    }
}

#[tokio::main]
async fn main() {
    let _ = tokio::join!(
        tokio::spawn(hello()),
        tokio::spawn(ticker(1)),
        tokio::spawn(ticker(2)),
    );
    println!("Finished");
}
