// 3.1 Hello Async/Await: one job card, run by a small foreman (the futures crate).
use futures::executor::block_on;
use futures::future::join_all;

fn do_something_sync() {
    println!("Not async!"); // a normal job: async code may call it any time
}

async fn say_hello() {
    println!("Hello");
    second_function().await; // run this card, come back when it is done
    futures::join!(say_goodbye(), second_function()); // two cards at once, wait for both
    let n = double(4).await; // a card that brings back a value
    println!("{n}");
    let futures = vec![double(1), double(2), double(3)]; // a stack of cards
    let results = join_all(futures).await;
    println!("{results:?}");
    do_something_sync();
}

async fn second_function() {
    println!("Hello again");
}

async fn say_goodbye() {
    println!("Goodbye");
}

async fn double(n: u32) -> u32 {
    n * 2
}

fn main() {
    block_on(say_hello()); // hand the yard to the foreman until say_hello is done
}
