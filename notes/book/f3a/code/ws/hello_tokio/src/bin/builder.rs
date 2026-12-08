// 3.2 the long way: build the runtime by hand, then block_on.
use tokio::runtime;

async fn hello() {
    println!("Hello Tokio from thread {:?}", std::thread::current().name());
}

fn main() {
    let rt = runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .unwrap();
    rt.block_on(hello());
}
