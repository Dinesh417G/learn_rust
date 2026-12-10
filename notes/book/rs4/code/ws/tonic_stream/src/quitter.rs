// quitter.rs: not in the course. Asks for 1000 squares, reads 3 of them, then hangs up while the server still sends
use streaming::{streaming_client::StreamingClient, Start};

pub mod streaming {
    tonic::include_proto!("streaming");
}

#[tokio::main]
async fn main() {
    let mut client = StreamingClient::connect("http://[::1]:10000").await.unwrap();
    let request = tonic::Request::new(Start { n: 1000 });
    let mut stream = client.squares(request).await.unwrap().into_inner();
    for _ in 0..3 {
        println!("RESULT={:?}", stream.message().await.unwrap());
    }
    drop(stream);
    println!("hung up after 3 of 1000");
    tokio::time::sleep(std::time::Duration::from_secs(1)).await;
}
