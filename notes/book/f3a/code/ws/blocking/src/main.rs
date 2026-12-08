// 3.4 spawn_blocking: a job that must block goes to the back shed (a pool of real threads).
use std::time::Duration;
use tokio::task::spawn_blocking;

async fn hello_delay(task: u64, time: u64) {
    println!("Task {task} has started");
    let _ = spawn_blocking(move || {
        std::thread::sleep(Duration::from_millis(time)); // normal blocking code, as in Module 2
    })
    .await;
    println!("Task {task} is done");
}

#[tokio::main]
async fn main() {
    tokio::join!(hello_delay(1, 1500), hello_delay(2, 2000), hello_delay(3, 3500));
}
