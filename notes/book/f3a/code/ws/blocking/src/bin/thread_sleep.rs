// 3.4 the trap: std::thread::sleep puts the whole thread to sleep, the foreman too.
use std::time::Duration;

async fn hello_delay(task: u64, time: u64) {
    println!("Task {task} has started");
    std::thread::sleep(Duration::from_millis(time));
    println!("Task {task} is done");
}

#[tokio::main]
async fn main() {
    tokio::join!(hello_delay(1, 1500), hello_delay(2, 2000), hello_delay(3, 3500));
}
