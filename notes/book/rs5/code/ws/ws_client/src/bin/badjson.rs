// Not in the course: send ws_json something that is not one of its requests.
use futures_util::{SinkExt, StreamExt};
use tokio_tungstenite::tungstenite::Message;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let (mut ws, _) = tokio_tungstenite::connect_async("ws://127.0.0.1:3001/ws").await?;
    for ask in [r#""NextPoint""#, "NextPoint"] {
        println!("sending {ask}");
        ws.send(Message::Text(ask.into())).await?;
        match ws.next().await {
            Some(Ok(m)) => println!("  reply: {m:?}"),
            Some(Err(e)) => println!("  error: {e}"),
            None => println!("  the stream ended"),
        }
    }
    Ok(())
}
