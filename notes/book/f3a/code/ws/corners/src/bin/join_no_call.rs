// 3.1 corner: join! given the functions, not the cards (no brackets).
async fn second_function() {
    println!("Hello again");
}

async fn say_goodbye() {
    println!("Goodbye");
}

fn main() {
    futures::executor::block_on(async {
        futures::join!(second_function, say_goodbye);
    });
}
