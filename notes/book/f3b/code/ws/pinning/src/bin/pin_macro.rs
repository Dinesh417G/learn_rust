// 3.12: a future you want to hand around by &mut must stay put: tokio::pin! nails it down.
#[tokio::main]
async fn main() {
    let future = async {
        println!("Hello, world");
    };
    tokio::pin!(future); // without this line: "cannot be unpinned"
    (&mut future).await;
}
