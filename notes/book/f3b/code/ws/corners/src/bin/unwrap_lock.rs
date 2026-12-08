// 3.10 corner: the std habit, .unwrap() on a Tokio lock.
use tokio::sync::Mutex;

#[tokio::main]
async fn main() {
    let m = Mutex::new(0);
    let mut n = m.lock().await.unwrap();
    *n += 1;
}
