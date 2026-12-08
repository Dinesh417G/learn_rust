// 3.4 the fix: Tokio's own sleep only parks this job; the yard keeps working.
use std::time::Duration;

async fn hello_delay(task: u64, time: u64) {
    println!("Task {task} has started");
    tokio::time::sleep(Duration::from_millis(time)).await;
    println!("Task {task} is done");
}

#[tokio::main]
async fn main() {
    tokio::join!(hello_delay(1, 1500), hello_delay(2, 2000), hello_delay(3, 3500));
}
