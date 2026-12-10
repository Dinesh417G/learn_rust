// Slide 42's fib without the async_recursion crate: the recursive calls boxed and pinned
use std::time::Instant;

async fn fib(n : u32) -> u32 {
    match n {
        0 | 1 => 1,
        _ => Box::pin(fib(n-1)).await + Box::pin(fib(n-2)).await
    }
}

#[tokio::main]
async fn main() {
    let t = Instant::now();
    println!("fib(20) = {}  ({:.1} ms)", fib(20).await, t.elapsed().as_secs_f64() * 1000.0);
}
