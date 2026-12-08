// 3.3 join in Tokio: two cards at once, the answers come back as a tuple.
async fn hello() -> u32 {
    println!("Hello Tokio");
    3
}

async fn hello2() -> u32 {
    println!("Hello Tokio 2");
    4
}

#[tokio::main]
async fn main() {
    let result = tokio::join!(hello(), hello2());
    println!("{result:?}");
    let (one, two) = result; // destructure: easier to read than result.0, result.1
    println!("one = {one}, two = {two}");

    let futures = vec![hello(), hello()]; // a Vec needs one type: join_all from the futures crate
    let all = futures::future::join_all(futures).await;
    println!("{all:?}");
}
