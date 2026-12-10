// Slide 41 (code from the Tokio examples), with a print in each arm
use tokio::{pin, select};

async fn my_async_fn() {
    // async logic here
}

#[tokio::main]
async fn main() {
    pin! {
        let future1 = my_async_fn();
        let future2 = my_async_fn();
    }

    select! {
        _ = &mut future1 => println!("future1 answered first"),
        _ = &mut future2 => println!("future2 answered first"),
    }
}
