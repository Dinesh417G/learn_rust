// 3.11: two sleepers race; select! takes the first one home and cancels the other.
use std::time::{Duration, Instant};

async fn do_work() {
    // pretending to work, really sleeping at the desk
    tokio::time::sleep(Duration::from_secs(2)).await;
}

async fn timeout(seconds: f32) {
    tokio::time::sleep(Duration::from_secs_f32(seconds)).await;
}

#[tokio::main]
async fn main() {
    let start = Instant::now();
    tokio::select! {
        _ = do_work() => println!("do_work finished first"),
        _ = timeout(1.0) => println!("timeout finished first"),
    }
    println!("  (after {:.1} s)", start.elapsed().as_secs_f32());

    // the video's second run: the timeout longer than do_work
    let start = Instant::now();
    tokio::select! {
        _ = do_work() => println!("do_work finished first"),
        _ = timeout(3.0) => println!("timeout finished first"),
    }
    println!("  (after {:.1} s)", start.elapsed().as_secs_f32());
}
