// 2.5.4: the collection server Mk 1: one async service for now; a web service joins it later.
mod collector;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let handle = tokio::spawn(collector::data_collector());
    handle.await??; // the join error, then the service's own error
    Ok(())
}
