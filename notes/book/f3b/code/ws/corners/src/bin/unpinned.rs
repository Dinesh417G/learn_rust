// 3.12 corner: take a &mut to a future and await it, with no pin.
#[tokio::main]
async fn main() {
    let mut future = async {
        println!("Hello, world");
    };
    (&mut future).await;
}
