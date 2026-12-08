// 3.9 a broadcast channel: one shout, every receiver hears it (here: "time to close").
use tokio::sync::broadcast;

#[tokio::main]
async fn main() {
    let (tx, _) = broadcast::channel::<String>(16); // type and bound

    let mut workers = Vec::new();
    for id in 1..=3 {
        let mut rx = tx.subscribe(); // one receiver per worker
        workers.push(tokio::spawn(async move {
            let msg = rx.recv().await.unwrap();
            println!("worker {id} heard: {msg}, cleaning up");
        }));
    }

    tx.send("closing time".to_string()).unwrap();
    for w in workers {
        w.await.unwrap();
    }
    println!("all workers stopped");
}
