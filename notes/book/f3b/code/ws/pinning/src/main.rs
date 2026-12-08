// 3.12: Box::pin by hand: pick one of two futures at run time and hand it back.
use std::future::Future;
use std::pin::Pin;

async fn one() {
    println!("One");
}

async fn two() {
    println!("Two");
}

fn call_one_of_them(n: u32) -> Pin<Box<dyn Future<Output = ()>>> {
    match n {
        1 => Box::pin(one()),
        2 => Box::pin(two()),
        _ => panic!("invalid choice"),
    }
}

#[tokio::main]
async fn main() {
    call_one_of_them(1).await;
    call_one_of_them(2).await;
    call_one_of_them(3).await;
}
