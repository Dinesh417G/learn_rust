// 3.13: the same three events through a configured format.
#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let subscriber = tracing_subscriber::fmt()
        .compact() // a shorter line
        .with_file(true) // which file sent it
        .with_line_number(true) // which line
        .with_thread_ids(true) // which thread
        .with_target(false) // not the program's name
        .finish();
    tracing::subscriber::set_global_default(subscriber)?;

    tracing::info!("Starting up");
    tracing::warn!("Are you sure this is a good idea?");
    tracing::error!("Something went horribly wrong");
    Ok(())
}
