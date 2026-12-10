// Not in the course: the JSON page's job done by a Rust client. It asks ws_json for the next point
// 200,000 times over one connection, exactly like json.html, and times it.
use futures_util::{SinkExt, StreamExt};
use std::time::Instant;
use tokio_tungstenite::tungstenite::Message;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let (mut ws, _) = tokio_tungstenite::connect_async("ws://127.0.0.1:3001/ws").await?;
    let ask = r#"{"NextPoint":null}"#;
    let start = Instant::now();
    let mut bytes = 0usize;
    for i in 0..200_000 {
        ws.send(Message::Text(ask.into())).await?;
        let Some(reply) = ws.next().await else { break };
        let reply = reply?;
        let text = reply.to_text()?;
        bytes += text.len();
        if i < 3 || i == 199_999 {
            println!("reply {:>6}: {text}", i + 1);
        }
    }
    let ms = start.elapsed().as_secs_f64() * 1000.0;
    println!("200000 points in {ms:.0} ms = {:.2} points/ms", 200_000.0 / ms);
    println!("sent {} bytes of questions, received {bytes} bytes of points", ask.len() * 200_000);
    ws.send(Message::Text(r#"{"Quit":null}"#.into())).await?;
    match ws.next().await {
        Some(m) => println!("after Quit: {m:?}"),
        None => println!("after Quit: the stream ended"),
    }
    Ok(())
}
