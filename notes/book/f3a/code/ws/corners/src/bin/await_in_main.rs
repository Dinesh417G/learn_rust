// 3.1 corner: .await outside an async fn.
async fn say_hello() {
    println!("Hello");
}

fn main() {
    say_hello().await;
}
