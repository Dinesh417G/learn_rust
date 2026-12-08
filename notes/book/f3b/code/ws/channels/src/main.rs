// 3.9 the thread answers back into Tokio: a Tokio channel plus a Handle to the running runtime.
use std::sync::mpsc;
use std::time::Duration;

enum Command {
    Print(String),
}

#[tokio::main]
async fn main() {
    let (tx, rx) = mpsc::channel::<Command>();
    let (tx_reply, mut rx_reply) = tokio::sync::mpsc::channel::<String>(10); // bound: 10 waiting at most
    let handle = tokio::runtime::Handle::current(); // a way back into this runtime

    std::thread::spawn(move || {
        while let Ok(command) = rx.recv() {
            match command {
                Command::Print(s) => {
                    let tx_reply = tx_reply.clone();
                    handle.spawn(async move {
                        // this block runs inside Tokio, so it may await
                        tx_reply.send(s).await.unwrap();
                    });
                }
            }
        }
    });

    tokio::spawn(async move {
        while let Some(reply) = rx_reply.recv().await {
            println!("{reply}");
        }
    });

    let mut counter = 0;
    loop {
        tokio::time::sleep(Duration::from_secs(1)).await;
        tx.send(Command::Print(format!("Hello {counter}"))).unwrap();
        counter += 1;
    }
}
