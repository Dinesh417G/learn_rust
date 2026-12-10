// Slide 41 with the pin! block taken away
use tokio::select;

async fn my_async_fn() {
    // async logic here
}

#[tokio::main]
async fn main() {
    let mut future1 = my_async_fn();
    let mut future2 = my_async_fn();

    select! {
        _ = &mut future1 => println!("future1 answered first"),
        _ = &mut future2 => println!("future2 answered first"),
    }
}
