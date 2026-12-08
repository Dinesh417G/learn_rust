// 3.10 corner: a std Mutex guard held across an .await, inside a spawned task.
use std::sync::{Arc, Mutex};
use std::time::Duration;

#[tokio::main]
async fn main() {
    let m = Arc::new(Mutex::new(0));
    let m2 = m.clone();
    tokio::spawn(async move {
        let mut n = m2.lock().unwrap();
        tokio::time::sleep(Duration::from_millis(10)).await; // the guard is still held here
        *n += 1;
    })
    .await
    .unwrap();
}
