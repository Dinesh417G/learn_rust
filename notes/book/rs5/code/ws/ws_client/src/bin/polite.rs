// Not in the course: the client says goodbye properly (a Close message) after the first echo,
// the way a browser does when the page is reloaded.
use futures_util::{SinkExt, StreamExt};
use tokio_tungstenite::tungstenite::Message;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let (mut ws_stream, _) = tokio_tungstenite::connect_async("ws://127.0.0.1:3001/ws").await?;
    ws_stream.send(Message::Text("Hello".into())).await?;
    if let Some(msg) = ws_stream.next().await {
        println!("Received: {}", msg?);
    }
    println!("Saying goodbye (Close)");
    ws_stream.close(None).await?;
    while let Some(msg) = ws_stream.next().await {
        match msg {
            Ok(m) => println!("After goodbye, received: {m:?}"),
            Err(e) => println!("After goodbye, error: {e}"),
        }
    }
    println!("Stream ended");
    Ok(())
}
