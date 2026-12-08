// 3.12: the "hard way" from the futures crate: return a BoxFuture (a boxed, pinned future).
// (note:) the video stops half way; this is the finished version.
use futures::future::{BoxFuture, FutureExt};

fn fibonacci(n: u32) -> BoxFuture<'static, u32> {
    async move {
        match n {
            0 => 0,
            1 => 1,
            _ => fibonacci(n - 1).await + fibonacci(n - 2).await,
        }
    }
    .boxed()
}

#[tokio::main]
async fn main() {
    println!("fibonacci(10) = {}", fibonacci(10).await);
}
