// (note:) what "cancel the other future" looks like: the loser starts, never finishes,
// and its data is dropped at once (Drop runs), with no clean-up code from us.
use std::time::Duration;

struct JobCard(&'static str);
impl Drop for JobCard {
    fn drop(&mut self) {
        println!("job card '{}' thrown away", self.0);
    }
}

async fn slow_job() -> &'static str {
    let _card = JobCard("slow job");
    println!("slow job started");
    tokio::time::sleep(Duration::from_secs(5)).await;
    println!("slow job finished"); // never printed
    "slow"
}

async fn quick_job() -> &'static str {
    let _card = JobCard("quick job");
    println!("quick job started");
    tokio::time::sleep(Duration::from_millis(500)).await;
    println!("quick job finished");
    "quick"
}

#[tokio::main]
async fn main() {
    let winner = tokio::select! {
        w = slow_job() => w,
        w = quick_job() => w,
    };
    println!("winner: {winner}");
    tokio::time::sleep(Duration::from_secs(1)).await;
    println!("main ends");
}
