// 3.13: instrument a function: a span with enter, exit and close (busy and idle time).
use tracing_subscriber::fmt::format::FmtSpan;

#[tracing::instrument]
async fn hello_world() {
    println!("hello, world!");
}

#[tracing::instrument]
async fn sleepy_hello() {
    tokio::time::sleep(std::time::Duration::from_secs(1)).await;
    println!("hello after a nap");
}

#[tracing::instrument(name = "doubler", fields(number = %n))]
async fn double(n: u32) -> u32 {
    n * 2
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let subscriber = tracing_subscriber::fmt()
        .compact()
        .with_target(false)
        .with_span_events(FmtSpan::ENTER | FmtSpan::EXIT | FmtSpan::CLOSE)
        .finish();
    tracing::subscriber::set_global_default(subscriber)?;

    hello_world().await;
    sleepy_hello().await;
    double(4).await;
    Ok(())
}
