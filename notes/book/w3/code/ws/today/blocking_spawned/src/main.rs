// tokio_blocking (the course) still calling std::thread::sleep, but each task gets its own tokio::spawn
use std::time::{Duration, Instant};

async fn hello_delay(task: u64, time: u64, start: Instant) {
    println!("{:>5} ms  Task {task} has started", start.elapsed().as_millis());
    std::thread::sleep(Duration::from_millis(time));
    println!("{:>5} ms  Task {task} is done.", start.elapsed().as_millis());
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    let mut handles = Vec::new();
    for i in 0..5 {
        handles.push(tokio::spawn(hello_delay(i, 500 * i, start)));
    }
    futures::future::join_all(handles).await;
}
