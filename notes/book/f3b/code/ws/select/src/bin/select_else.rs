// 3.11 fix (note:): an else arm for the moment both channels are closed.
use std::time::Duration;
use tokio::sync::{broadcast, mpsc};

async fn receiver(mut rx: mpsc::Receiver<u32>, mut broadcast_rx: broadcast::Receiver<u32>) {
    loop {
        tokio::select! {
            Some(n) = rx.recv() => println!("Received message {n} on the mpsc channel"),
            Ok(n) = broadcast_rx.recv() => println!("Received message {n} on the broadcast channel"),
            else => {
                println!("both channels closed, receiver stops");
                break;
            }
        }
    }
}

#[tokio::main]
async fn main() {
    let (tx, rx) = mpsc::channel::<u32>(1);
    let (broadcast_tx, broadcast_rx) = broadcast::channel::<u32>(1);

    let job = tokio::spawn(receiver(rx, broadcast_rx));

    for count in 0..4 {
        if count % 2 == 0 {
            tx.send(count).await.unwrap();
        } else {
            broadcast_tx.send(count).unwrap();
        }
        tokio::time::sleep(Duration::from_secs(1)).await;
    }
    drop(tx);
    drop(broadcast_tx);
    job.await.unwrap();
    println!("main ends");
}
