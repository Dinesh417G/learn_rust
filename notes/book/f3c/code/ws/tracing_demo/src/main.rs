// 3.13: the two lines that switch logging on, then three events.
#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // an application subscribes to the events; libraries only emit them
    let subscriber = tracing_subscriber::FmtSubscriber::new();
    // make it the default for the whole program
    tracing::subscriber::set_global_default(subscriber)?;

    tracing::info!("Starting up");
    tracing::warn!("Are you sure this is a good idea?");
    tracing::error!("Something went horribly wrong");
    Ok(())
}
