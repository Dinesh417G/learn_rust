// 1.3: a tiny async program; the question is what it drags in.
#[tokio::main]
async fn main() {
    tokio::time::sleep(std::time::Duration::from_millis(10)).await;
    println!("one async nap taken");
}
