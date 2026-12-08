// 3.1 corner: calling an async fn from a normal fn only writes the job card.
async fn say_hello() {
    println!("Hello");
}

fn main() {
    say_hello();
    println!("main is done");
}
